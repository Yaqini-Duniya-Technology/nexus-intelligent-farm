"""Permission, ledger integrity, transactional rollback and real-HTTP integration."""
import json
import sqlite3
import unittest
from contextlib import closing
from concurrent.futures import ThreadPoolExecutor
from nexus.farm_app import protected_resources as R, farm_resources as legacy
from nexus.farm_app import scoped_access, local_accounts, account_admin
from nexus.farm_app import test_workspace_access as fixtures
from nexus.farm_app import test_product_gateway as http_fixtures
from nexus.farm_app import test_farm_resources as resource_fixtures

class ProtectedResourceTests(unittest.TestCase):
    setUp=fixtures.WorkspacePermissionTests.setUp

    def payload(self,kind='supply',**changes):
        return dict(dict(farm_id=1,field_id=1,kind=kind,source='actual',reason='DEMO resource fixture',values=dict(resource_fixtures.FIXTURES[kind])),**changes)

    def save(self,who='owner',data=None,**changes):
        token,csrf=self.sessions[who]
        return R.save(self.path,token,csrf,data or self.payload(**changes))

    def state(self,who='owner',farm=1,**filters):return R.read(self.path,self.sessions[who][0],farm,**filters)

    def test_read_does_not_create_table_and_lists_only_assigned_farms(self):
        self.assertEqual(self.state()['entries'],[])
        self.assertEqual(R.read(self.path,self.sessions['viewer'][0])['farms'][0]['name'],'Visible fixture')
        with self.store.connect() as db:self.assertFalse(R.tables_exist(db))
        with self.assertRaises(scoped_access.AccessError):self.state(farm=2)
        with self.assertRaises(scoped_access.AccessError):self.state(field_id=2)

    def test_five_workflows_reopen_with_correct_balances(self):
        supply=self.save();self.save(data=self.payload('movement',values=dict(resource_fixtures.FIXTURES['movement'],supply_id=supply['record_id'])))
        self.save(data=self.payload('reservation',values=dict(resource_fixtures.FIXTURES['reservation'],supply_id=supply['record_id'])))
        equipment=self.save(data=self.payload('equipment'))
        self.save(data=self.payload('maintenance',values=dict(resource_fixtures.FIXTURES['maintenance'],equipment_id=equipment['record_id'])))
        result=self.state('viewer');self.assertEqual(len(result['entries']),5)
        self.assertEqual((result['balances'][0]['balance'],result['balances'][0]['available']),('10','7'))
        self.assertFalse(result['can_write']);self.assertEqual(result['entries'][0]['payload']['reporter'],'owner')

    def test_all_twelve_workflows_and_reference_types(self):
        ids={}
        for kind in R.KINDS:
            values=dict(resource_fixtures.FIXTURES[kind])
            for field in legacy.SPECS[kind]['fields']:
                if field['type']=='reference':values[field['key']]=ids[field['ref']]
            result=self.save('editor',self.payload(kind,values=values));ids[kind]=result['record_id']
        state=self.state('viewer');self.assertEqual(len(state['entries']),12)
        self.assertEqual({r['kind'] for r in state['references']},R.REFERENCE_KINDS)
        self.assertEqual({r['payload']['reporter'] for r in state['entries']},{'editor'})

    def test_contact_permission_and_reported_completion_enforced(self):
        with self.assertRaises(ValueError):self.save(data=self.payload('contact',values=dict(resource_fixtures.FIXTURES['contact'],contact='person@example.invalid')))
        contact=self.save(data=self.payload('contact'))
        with self.assertRaises(ValueError):self.save(data=self.payload('visit',values=dict(resource_fixtures.FIXTURES['visit'],contact_id=contact['record_id'],status='completed')))
        self.assertEqual(len(self.state()['entries']),1)

    def test_wrong_field_budget_and_contact_references_denied(self):
        self.store.create('fields',dict(farm_id=1,name='DEMO second assigned field',crop='cassava'))
        for kind,ref,key in [('budget_line','budget','budget_id'),('visit','contact','contact_id')]:
            parent=self.save(data=self.payload(ref))
            with self.assertRaises(scoped_access.AccessError):self.save(data=self.payload(kind,field_id=3,values=dict(resource_fixtures.FIXTURES[kind],**{key:parent['record_id']})))

    def test_viewer_forged_identity_and_cross_farm_field_denied(self):
        for who,payload in [('viewer',self.payload()),('other',self.payload()),('owner',self.payload(field_id=2))]:
            with self.assertRaises(scoped_access.AccessError):self.save(who,payload)
        with self.assertRaises(ValueError):self.save(data=self.payload()|{'reporter':'admin'})
        with self.store.connect() as db:self.assertFalse(R.tables_exist(db))

    def test_platform_admin_without_membership_has_no_farm_access(self):
        with self.store.connect() as db:db.execute('INSERT INTO nexus_platform_admins VALUES (?)',(self.ids['owner'],))
        with self.assertRaises(scoped_access.AccessError):self.state(farm=2)
        with self.assertRaises(scoped_access.AccessError):self.save(data=self.payload(farm_id=2,field_id=2))

    def test_foreign_and_wrong_source_references_and_roots_denied(self):
        foreign=self.save('other',self.payload(farm_id=2,field_id=2))
        for payload in [self.payload('movement',values=dict(resource_fixtures.FIXTURES['movement'],supply_id=foreign['record_id'])),self.payload(record_id=foreign['record_id'],base_id=foreign['id'])]:
            with self.assertRaises(scoped_access.AccessError):self.save(data=payload)
        test=self.save(data=self.payload(source='test'))
        with self.assertRaises(scoped_access.AccessError):self.save(data=self.payload('movement',values=dict(resource_fixtures.FIXTURES['movement'],supply_id=test['record_id'])))
        self.assertEqual(self.state()['entries'],[])

    def test_csrf_revocation_disabled_expired_and_last_owner_independent(self):
        token,csrf=self.sessions['owner']
        with self.assertRaises(scoped_access.AccessError):R.save(self.path,token,'wrong',self.payload())
        with self.store.connect() as db:db.execute('DELETE FROM nexus_farm_memberships WHERE account_id=?',(self.ids['editor'],))
        with self.assertRaises(scoped_access.AccessError):self.save('editor')
        with self.store.connect() as db:db.execute('UPDATE nexus_accounts SET disabled=1 WHERE id=?',(self.ids['viewer'],))
        with self.assertRaises(scoped_access.AccessError):self.state('viewer')
        with self.store.connect() as db:db.execute('UPDATE nexus_sessions SET expires_at=0 WHERE account_id=?',(self.ids['owner'],))
        with self.assertRaises(scoped_access.AccessError):self.save()
        with self.assertRaises(scoped_access.AccessError):R.read(self.path,'missing-session')

    def test_corrections_preserve_bytes_and_retry_and_stale_conflicts(self):
        original=self.save();self.assertTrue(self.save()['reused'])
        with self.store.connect() as db:raw=db.execute('SELECT payload FROM resource_entries WHERE id=?',(original['id'],)).fetchone()[0]
        change=self.payload(record_id=original['record_id'],base_id=original['id'],values=dict(resource_fixtures.FIXTURES['supply'],storage='DEMO moved store'),reason='DEMO correction')
        result=self.save('editor',change);self.assertTrue(self.save('editor',change)['reused'])
        stale=self.payload(record_id=original['record_id'],base_id=original['id'],values=dict(resource_fixtures.FIXTURES['supply'],storage='DEMO conflicting edit'),reason='DEMO different correction')
        with self.assertRaises(R.ResourceConflict):self.save(data=stale)
        state=self.state(history=True);self.assertEqual(len(state['entries']),2);self.assertEqual([e['is_current'] for e in state['entries']],[True,False])
        with self.store.connect() as db:self.assertEqual(raw,db.execute('SELECT payload FROM resource_entries WHERE id=?',(original['id'],)).fetchone()[0])
        self.assertEqual(result['record_id'],original['id'])

    def test_audit_failure_rolls_back_entry_and_schema(self):
        with self.store.connect() as db:db.execute("CREATE TRIGGER fixture_resource_failure BEFORE INSERT ON nexus_security_events WHEN NEW.category LIKE 'workspace_resource_%' BEGIN SELECT RAISE(ABORT,'fixture'); END")
        with self.assertRaises(sqlite3.IntegrityError):self.save()
        with self.store.connect() as db:self.assertFalse(R.tables_exist(db))

    def test_invalid_quantities_and_overreservation_rollback(self):
        self.save();self.save(data=self.payload('movement'))
        for kind,values in [('movement',dict(direction='issue',quantity='11')),('reservation',dict(quantity='11')),('movement',dict(quantity='nan')),('movement',dict(quantity='0'))]:
            with self.assertRaises(ValueError):self.save(data=self.payload(kind,values=dict(resource_fixtures.FIXTURES[kind],**values)))
        self.assertEqual(len(self.state()['entries']),2)
        self.assertEqual(self.state()['balances'][0]['available'],'10')

    def test_unit_freeze_and_source_correction_guard(self):
        item=self.save();self.save(data=self.payload('movement'))
        with self.assertRaises(ValueError):self.save(data=self.payload(record_id=item['record_id'],base_id=item['id'],values=dict(resource_fixtures.FIXTURES['supply'],unit='bag')))
        with self.assertRaises(ValueError):self.save(data=self.payload(record_id=item['record_id'],base_id=item['id'],source='test'))
        self.assertEqual(self.state()['balances'][0]['unit'],'piece')

    def test_legacy_data_unchanged_and_other_farm_corruption_not_loaded(self):
        legacy.initialize(self.store)
        foreign=legacy.save(self.store,dict(kind='supply',field_id=2,source='actual',reporter='DEMO other farmer',reason='DEMO legacy source',values=resource_fixtures.FIXTURES['supply']))
        own=legacy.save(self.store,dict(kind='supply',field_id=1,source='actual',reporter='DEMO original report',reason='DEMO preserved record',values=resource_fixtures.FIXTURES['supply']))
        with self.store.connect() as db:
            before=dict(db.execute('SELECT * FROM resource_entries WHERE id=?',(own['id'],)).fetchone())
            db.execute('UPDATE resource_entries SET payload=? WHERE id=?',('broken private payload',foreign['id']))
        state=self.state();self.assertEqual([x['id'] for x in state['entries']],[own['id']])
        self.save(data=self.payload('equipment'))
        with self.store.connect() as db:self.assertEqual(dict(db.execute('SELECT * FROM resource_entries WHERE id=?',(own['id'],)).fetchone()),before)
        self.assertNotIn('broken private payload',json.dumps(self.state()))

    def test_tests_excluded_and_current_history_filters_pagination(self):
        self.save(data=self.payload(source='test'))
        self.assertEqual(self.state()['entries'],[])
        self.assertEqual(len(self.state(source='test')['entries']),1)
        self.assertEqual(self.state(kind='equipment')['entries'],[])
        self.assertEqual(self.state(source='test',offset=100)['entries'],[])
        for filters in [{'offset':True},{'offset':-1},{'source':'both'},{'history':'true'},{'kind':'purchase'}]:
            with self.assertRaises(ValueError):self.state(**filters)

    def test_concurrent_identical_saves_insert_once(self):
        with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(lambda _:self.save(),[1,2]))
        self.assertEqual(results[0]['id'],results[1]['id']);self.assertEqual(sorted(r['reused'] for r in results),[False,True])
        self.assertEqual(len(self.state()['entries']),1)
        with self.store.connect() as db:self.assertEqual(db.execute("SELECT count(*) FROM nexus_security_events WHERE category='workspace_resource_supply'").fetchone()[0],1)

    def test_pagination_keeps_all_records_and_orders_newest_first(self):
        for index in range(103):
            self.save(data=self.payload(values=dict(resource_fixtures.FIXTURES['supply'],name=f'DEMO supply {index}')))
        first=self.state();second=self.state(offset=100)
        self.assertEqual((len(first['entries']),len(second['entries'])),(100,3))
        self.assertEqual(first['page']['total'],103);self.assertTrue(first['page']['has_next']);self.assertFalse(second['page']['has_next'])
        first_ids={r['id'] for r in first['entries']};second_ids={r['id'] for r in second['entries']}
        self.assertFalse(first_ids&second_ids);self.assertEqual(len(first_ids|second_ids),103)
        self.assertGreater(min(first_ids),max(second_ids))

    def test_corrupt_owned_ledger_is_rejected_instead_of_showing_bad_balances(self):
        saved=self.save()
        with self.store.connect() as db:db.execute('UPDATE resource_entries SET payload=? WHERE id=?',('{"changed":true}',saved['id']))
        with self.assertRaises(ValueError):self.state()

    def test_unenabled_workflows_and_unknown_values_rejected(self):
        for payload in [self.payload()|{'kind':'purchase'},self.payload(values=resource_fixtures.FIXTURES['supply']|{'account_id':123})]:
            with self.assertRaises(ValueError):self.save(data=payload)

class ResourceHTTPTests(unittest.TestCase):
    setUp=fixtures.WorkspacePermissionTests.setUp
    start=http_fixtures.ProductGatewayTests.start

    def test_api_auth_permissions_and_safe_navigation(self):
        call=self.start();payload=ProtectedResourceTests.payload(self)
        for who,status in [(None,401),('viewer',403),('other',403),('owner',200)]:
            with call('/api/protected-resources',who,payload) as response:self.assertEqual(response.status,status)
        with call('/api/protected-resources?farm_id=1','viewer') as response:self.assertEqual(len(json.load(response)['entries']),1)
        with call('/api/protected-resources?farm_id=2','owner') as response:self.assertEqual(response.status,403)
        with call('/protected-resources','viewer') as response:
            self.assertEqual(response.status,200);self.assertIn('resource-workspace',response.read().decode());self.assertIn('no-store',response.headers['Cache-Control'])
        for origin,csrf in [(False,True),(True,False)]:
            with call('/api/protected-resources','owner',payload,origin,csrf) as response:self.assertEqual(response.status,403)
        for path in ['/api/protected-resources?farm_id=1&farm_id=2','/api/protected-resources?farm_id=one','/api/protected-resources?history=both','/api/protected-resources?role=owner','/api/protected-resources?farm_id=1&offset=-1']:
            with call(path,'owner') as response:self.assertEqual(response.status,400,path)
        for path in ['/api/resource-state','/api/resources','/resources']:
            with call(path,'owner') as response:self.assertEqual(response.status,404)

if __name__=='__main__':unittest.main()
