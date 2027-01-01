"""Append-only correction and same-farm group assignment invariants."""
import sqlite3
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from nexus.farm_app import protected_livestock as L, scoped_access as access
from nexus.farm_app import test_protected_livestock as base

class LivestockHistoryTests(unittest.TestCase):
    setUp=base.LivestockTests.setUp
    payload=base.LivestockTests.payload
    save=base.LivestockTests.save
    state=base.LivestockTests.state

    def animal(self):
        return self.save(data=self.payload('animal'))['id']

    def history(self,animal=1,revision=0,kind='correction',**values):
        defaults=dict(animal_id=animal,expected_revision=revision,reason='Fixture: verified transcription error')
        defaults.update(dict(changes={'breed':'Fixture breed'}) if kind=='correction' else dict(group_id=None))
        return self.payload()|dict(kind=kind,values=defaults|values)

    def test_projection_preserves_original_and_audits_reason(self):
        aid=self.animal();saved=self.save('editor',self.history(aid,changes={'name':'Corrected fixture','breed':'Local','sex':'female','born_on':'2020-01-01'}))
        result=self.state('viewer');animal=result['animals'][0]
        self.assertEqual((animal['revision'],animal['name'],animal['breed']),(1,'Corrected fixture','Local'))
        self.assertEqual(result['history'][0]['reason'],'Fixture: verified transcription error')
        self.assertNotIn('actor_id',result['history'][0])
        with self.store.connect() as db:
            original=db.execute('SELECT * FROM nexus_livestock_animals WHERE id=?',(aid,)).fetchone()
            self.assertEqual((original['name'],original['breed']),('Fixture goat',''))
            for sql in ['UPDATE nexus_livestock_history SET reason=reason','DELETE FROM nexus_livestock_history']:
                with self.assertRaises(sqlite3.IntegrityError):db.execute(sql)
            self.assertTrue(db.execute("SELECT 1 FROM nexus_security_events WHERE category='livestock_correction_create'").fetchone())
        self.assertEqual(saved['kind'],'correction')

    def test_retry_and_stale_revision(self):
        self.animal();data=self.history();first=self.save(data=data)
        self.assertTrue(self.save(data=data)['reused'])
        with self.assertRaises(L.LivestockConflict):self.save(data=self.history(changes={'name':'Stale'}))
        second=self.save(data=self.history(revision=1,changes={'breed':''}))
        self.assertNotEqual(first['id'],second['id']);self.assertEqual(self.state()['animals'][0]['breed'],'')
        with self.store.connect() as db:db.execute('DELETE FROM nexus_farm_memberships WHERE account_id=?',(self.ids['owner'],))
        with self.assertRaises(access.AccessError):self.save(data=data)

    def test_competing_writers_only_one_revision(self):
        self.animal()
        def attempt(name):
            try:return self.save(data=self.history(changes={'name':name}))
            except L.LivestockConflict:return None
        with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(attempt,['First','Second']))
        self.assertEqual(sum(r is not None for r in results),1)
        self.assertEqual(self.state()['totals']['history'],1)

    def test_same_farm_reassignment_and_unassignment(self):
        aid=self.animal();gid=self.save()['id']
        self.save(data=self.history(aid,kind='movement',group_id=gid))
        self.assertEqual(self.state()['animals'][0]['group_id'],gid)
        self.save(data=self.history(aid,1,'movement'))
        current=self.state()['animals'][0]
        self.assertIsNone(current['group_id']);self.assertEqual(current['revision'],2)
        with self.store.connect() as db:self.assertIsNone(db.execute('SELECT group_id FROM nexus_livestock_animals WHERE id=?',(aid,)).fetchone()[0])

    def test_permission_source_and_species_boundaries(self):
        self.animal()
        for who in ['viewer','other']:
            with self.assertRaises(access.AccessError):self.save(who,self.history())
        with self.assertRaises(access.AccessError):self.save(data=self.history()|{'source':'test'})
        foreign=self.save('other',self.payload(farm_id=2))['id']
        testgroup=self.save(data=self.payload(source='test'))['id']
        sheep=self.save(data=self.payload(values=dict(name='Sheep fixture',species='sheep',group_type='herd')))['id']
        for gid in [foreign,testgroup]:
            with self.assertRaises(access.AccessError):self.save(data=self.history(kind='movement',group_id=gid))
        with self.assertRaises(ValueError):self.save(data=self.history(kind='movement',group_id=sheep))
        self.assertEqual(self.state()['totals']['history'],0)

    def test_validation_rejects_identity_rewrite_and_noops(self):
        self.animal()
        for changes in [{},{'identifier':'replacement'},{'species':'sheep'},{'group_id':None},{'sex':'invalid'},{'born_on':'2999-01-01'},{'born_on':False},{'name':'Fixture goat'},{'breed':123}]:
            with self.assertRaises(ValueError):self.save(data=self.history(changes=changes))
        for extra in [dict(reason=' '),dict(expected_revision=True),dict(expected_revision=-1),dict(role='owner')]:
            with self.assertRaises(ValueError):self.save(data=self.history(**extra))
        with self.assertRaises(ValueError):self.save(data=self.history(kind='movement'))
        self.assertEqual(self.state()['totals']['history'],0)

    def test_failed_audit_rolls_back_and_backup_preserves_projection(self):
        self.animal()
        with patch.object(L,'event',side_effect=RuntimeError('Fixture audit unavailable')):
            with self.assertRaises(RuntimeError):self.save(data=self.history())
        self.assertEqual(self.state()['animals'][0]['revision'],0)
        self.save(data=self.history())
        from nexus.farm_app.backup import backup_database
        from pathlib import Path
        backup,_=backup_database(self.path,Path(self.temp.name)/'history-backup')
        copied=L.read(backup,self.sessions['owner'][0],1)
        self.assertEqual(copied['animals'],self.state()['animals']);self.assertEqual(copied['history'],self.state()['history'])

    def test_legacy_database_read_before_additive_history(self):
        # Restore the preceding schema shape without changing original rows.
        self.animal()
        with self.store.connect() as db:
            db.execute('DROP TABLE nexus_livestock_history')
        before=self.state();self.assertEqual(before['animals'][0]['revision'],0);self.assertEqual(before['history'],[])
        self.save(data=self.history());self.assertEqual(self.state()['animals'][0]['revision'],1)

if __name__=='__main__':unittest.main()
