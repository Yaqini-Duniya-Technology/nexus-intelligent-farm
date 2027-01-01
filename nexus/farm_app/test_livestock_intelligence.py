"""Evidence-engine correctness, uncertainty, write integrity and access boundaries."""
import json
import sqlite3
import unittest
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timedelta,timezone
from unittest.mock import patch
from nexus.farm_app import livestock_intelligence as I, protected_livestock as L, scoped_access as access
from nexus.farm_app import test_protected_livestock as fixtures

class IntelligenceTests(unittest.TestCase):
    setUp=fixtures.LivestockTests.setUp
    payload=fixtures.LivestockTests.payload
    save=fixtures.LivestockTests.save

    def register(self,species='goat'):
        return self.save(data=self.payload('animal',values=self.payload('animal')['values']|{'species':species}))['id']

    def data(self,kind='weight',animal=1,**values):
        at=datetime(2020,1,1,tzinfo=timezone.utc).isoformat()
        defaults={
          'weight':dict(animal_id=animal,kg=20,method='scale',observed_at=at,note='Fixture scale'),
          'care_plan':dict(animal_id=animal,title='Fixture water check',due_on='2020-01-01',note='Fixture plan'),
          'care_complete':dict(animal_id=animal,plan_id=1,note='Fixture: reported water check complete'),
          'production':dict(animal_id=animal,product='milk',quantity=2.5,unit='litres',observed_on='2020-01-01',note='Fixture daily total'),
          'intelligence_review':dict(animal_id=animal,decision='follow_up',snapshot_id='',note='Fixture human review')
        }[kind]
        return dict(farm_id=1,source='actual',kind=kind,request_id=str(uuid.uuid4()),values=defaults|values)

    def read(self,who='owner',farm=1,animal=1,source='actual',offset=0):
        return L.read(self.path,self.sessions[who][0],farm,include_intelligence=True,animal_id=animal,source=source,offset=offset,include_snapshots=True)['intelligence']

    def test_weights_trend_and_estimate_exclusion(self):
        self.register();self.save(data=self.data());self.save(data=self.data(kg=24,observed_at='2020-01-03T00:00:00+00:00'))
        self.save(data=self.data(kg=200,method='estimate',observed_at='2020-01-04T00:00:00+00:00'))
        trend=self.read('viewer')['profile']['trend']
        self.assertEqual((trend['kg_per_day'],trend['span_days'],trend['sample_count'],trend['estimated_count']),(2,2,2,1))
        self.assertEqual([p['kg'] for p in trend['points']],[20,24]);self.assertEqual(len(trend['evidence']),2)
        self.assertNotIn('confidence',trend);self.assertIn('No breed/age benchmark',trend['limitations'])

    def test_short_span_cannot_imply_daily_growth_and_lower_weight_signal(self):
        self.register();self.save(data=self.data());self.save(data=self.data(kg=19,observed_at='2020-01-01T12:00:00+00:00'))
        profile=self.read()['profile'];self.assertIsNone(profile['trend']['kg_per_day'])
        signal=next(s for s in profile['signals'] if s['rule_id']=='recorded-weight-decrease-v1')
        self.assertEqual(len(signal['evidence']),2);self.assertIn('cause is unknown',signal['explanation'])

    def test_missing_evidence_quality_is_not_a_health_assurance(self):
        self.register();profile=self.read()['profile']
        self.assertEqual(profile['trend']['sample_count'],0);self.assertTrue(profile['quality'])
        self.assertEqual(profile['signals'][0]['rule_id'],'scale-evidence-gap-v1')
        self.assertIn('no validated predictive model',profile['limitations'])

    def test_care_plan_completion_is_append_only_and_idempotent(self):
        self.register();plan=self.save(data=self.data('care_plan'))
        profile=self.read()['profile'];self.assertIn('care-overdue-v1',[s['rule_id'] for s in profile['signals']])
        data=self.data('care_complete',plan_id=plan['id']);self.save('editor',data)
        self.assertTrue(self.save('editor',data)['reused'])
        self.assertTrue(self.read()['profile']['plans'][0]['completed'])
        self.assertNotIn('care-overdue-v1',[s['rule_id'] for s in self.read()['profile']['signals']])
        with self.assertRaises(L.LivestockConflict):self.save(data=self.data('care_complete',plan_id=plan['id']))
        with self.store.connect() as db:
            for op in ['UPDATE nexus_livestock_entries SET kind=kind','DELETE FROM nexus_livestock_entries']:
                with self.assertRaises(sqlite3.IntegrityError):db.execute(op)
            self.assertEqual(db.execute("SELECT count(*) FROM nexus_livestock_entries WHERE kind='care_plan'").fetchone()[0],1)

    def test_concurrent_completions_only_one_wins(self):
        self.register();plan=self.save(data=self.data('care_plan'))
        def complete(_):
            try:return self.save(data=self.data('care_complete',plan_id=plan['id']))
            except L.LivestockConflict:return None
        with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(complete,range(2)))
        self.assertEqual(sum(v is not None for v in results),1)

    def test_duplicate_weight_and_production_daily_total_denied(self):
        self.register();data=self.data();self.save(data=data);self.assertTrue(self.save(data=data)['reused'])
        with self.assertRaises(L.LivestockConflict):self.save(data=self.data(kg=25))
        self.save(data=self.data('production'))
        with self.assertRaises(L.LivestockConflict):self.save(data=self.data('production',quantity=3))
        self.save(data=self.data('production',observed_on='2020-01-02'))
        total=self.read()['summary']['production']['milk'];self.assertEqual((total['quantity'],total['unit'],total['records']),(5,'litres',2))
        self.assertEqual(self.read()['summary']['production']['eggs']['records'],0)

    def test_units_species_integer_and_finite_quantities(self):
        self.register()
        for values in [dict(unit='kg'),dict(product='eggs',unit='count'),dict(quantity=True),dict(quantity=0),dict(quantity=-1),dict(quantity=float('nan')),dict(quantity=float('inf')),dict(quantity=1000001),dict(observed_on='2999-01-01')]:
            with self.assertRaises(ValueError):self.save(data=self.data('production',**values))
        for values in [dict(kg=True),dict(kg=0),dict(kg=float('inf')),dict(kg=10001),dict(method='live_sensor'),dict(observed_at='2020-01-01T00:00:00'),dict(observed_at='2999-01-01T00:00:00Z')]:
            with self.assertRaises(ValueError):self.save(data=self.data(**values))
        poultry=self.save(data=self.payload('animal',values=self.payload('animal')['values']|{'identifier':'FIX-HEN-1','species':'poultry'}))['id']
        with self.assertRaises(ValueError):self.save(data=self.data('production',animal=poultry,product='eggs',unit='count',quantity=1.5))
        self.save(data=self.data('production',animal=poultry,product='eggs',unit='count',quantity=3))
        self.assertEqual(self.read(animal=poultry)['summary']['production']['eggs']['quantity'],3)

    def test_review_snapshot_freezes_engine_state_and_rejects_stale_evidence(self):
        self.register();profile=self.read()['profile'];data=self.data('intelligence_review',snapshot_id=profile['snapshot_id']);self.save(data=data)
        saved=self.read()['entries'][0]['values'];self.assertEqual(saved['snapshot'],profile)
        self.assertEqual(saved['snapshot']['engine_version'],I.VERSION)
        self.assertTrue(self.save(data=data)['reused'])
        # A review does not change the underlying evidence fingerprint or clear signals.
        self.assertEqual(self.read()['profile']['snapshot_id'],profile['snapshot_id'])
        self.save(data=self.data())
        with self.assertRaises(L.LivestockConflict):self.save(data=self.data('intelligence_review',snapshot_id=profile['snapshot_id']))
        self.assertEqual(self.read()['entries'][-1]['values']['snapshot'],profile)

    def test_animal_farm_source_and_viewer_boundaries(self):
        self.register();foreign=self.save('other',self.payload('animal',farm_id=2))['id']
        for kind in I.KINDS:
            data=self.data(kind)
            for who in ['viewer','other']:
                with self.assertRaises(access.AccessError):self.save(who,data)
            with self.assertRaises(access.AccessError):self.save(data=data|{'source':'test'})
            with self.assertRaises(access.AccessError):self.save(data=self.data(kind,animal=foreign))
        with self.assertRaises(access.AccessError):self.read(farm=2,animal=foreign)
        with self.assertRaises(access.AccessError):self.read(source='test')
        for invalid in [True,0,-1,'1']:
            with self.assertRaises(ValueError):self.read(animal=invalid)
        self.assertEqual(self.read('viewer',animal=None)['summary']['registered_animals'],1)

    def test_cross_animal_plan_and_forged_fields_denied(self):
        self.register();plan=self.save(data=self.data('care_plan'))['id']
        other=self.save(data=self.payload('animal',values=self.payload('animal')['values']|{'identifier':'FIX-GOAT-2'}))['id']
        with self.assertRaises(access.AccessError):self.save(data=self.data('care_complete',animal=other,plan_id=plan))
        for kind in I.KINDS:
            with self.assertRaises(ValueError):self.save(data=self.data(kind,role='owner'))
        with self.assertRaises(ValueError):self.save(data=self.data('care_plan',due_on='invalid'))
        with self.assertRaises(ValueError):self.save(data=self.data('care_complete',plan_id=True))

    def test_summary_uses_current_group_assignments_and_separate_sources(self):
        group=self.save()['id'];self.register()
        self.save(data=dict(farm_id=1,source='actual',kind='movement',request_id=str(uuid.uuid4()),values=dict(animal_id=1,expected_revision=0,reason='Fixture assignment',group_id=group)))
        summary=self.read()['summary'];self.assertEqual(summary['groups'][0]['registered_members'],1)
        self.assertEqual(summary['by_species']['goat'],1)
        self.save(data=self.payload('animal',source='test'))
        self.assertEqual(self.read(animal=None,source='test')['summary']['registered_animals'],1)
        self.assertEqual(self.read(animal=None,source='test')['summary']['registered_groups'],0)

    def test_pagination_does_not_change_snapshot_and_excludes_other_animal(self):
        self.register()
        for i in range(102):
            at=(datetime(2020,1,1,tzinfo=timezone.utc)+timedelta(days=i)).isoformat();self.save(data=self.data(kg=20+i,observed_at=at))
        first=self.read();second=self.read(offset=100)
        self.assertEqual(first['profile']['snapshot_id'],second['profile']['snapshot_id'])
        self.assertEqual((len(first['timeline']),len(second['timeline'])),(100,3))
        self.assertTrue(first['has_next']);self.assertFalse(second['has_next'])
        ids=[(e['kind'],e['id']) for e in first['timeline']+second['timeline']];self.assertEqual(len(ids),len(set(ids)))
        self.assertEqual(first['profile']['trend']['sample_count'],102)

    def test_audit_rollback_disabled_accounts_and_backup(self):
        self.register()
        with patch.object(L,'event',side_effect=RuntimeError('Fixture audit failure')):
            with self.assertRaises(RuntimeError):self.save(data=self.data())
        self.assertEqual(self.read()['entries_total'],0)
        self.save(data=self.data())
        from nexus.farm_app.backup import backup_database
        from pathlib import Path
        backup,_=backup_database(self.path,Path(self.temp.name)/'intel-backup')
        restored=L.read(backup,self.sessions['owner'][0],1,include_intelligence=True,animal_id=1)['intelligence']
        self.assertEqual(restored['profile'],self.read()['profile'])
        with self.store.connect() as db:db.execute('UPDATE nexus_accounts SET disabled=1 WHERE id=?',(self.ids['owner'],))
        with self.assertRaises(access.AccessError):self.read()
        with self.assertRaises(access.AccessError):self.save(data=self.data())

    def test_rule_clock_and_fingerprint_change_on_due_day(self):
        self.register();self.save(data=self.data('care_plan',due_on='2020-01-01'))
        with self.store.connect() as db:
            before=I.analyse(db,1,'actual',1,now=datetime(2019,12,31,tzinfo=timezone.utc))
            due=I.analyse(db,1,'actual',1,now=datetime(2020,1,1,tzinfo=timezone.utc))
        self.assertNotIn('care-due-today-v1',[s['rule_id'] for s in before['profile']['signals']])
        self.assertIn('care-due-today-v1',[s['rule_id'] for s in due['profile']['signals']])
        self.assertNotEqual(before['profile']['snapshot_id'],due['profile']['snapshot_id'])

if __name__=='__main__':unittest.main()
