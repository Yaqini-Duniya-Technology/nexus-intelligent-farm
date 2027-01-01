"""Permission, source, reference, retry and immutable-history release gates."""
import json
import sqlite3
import unittest
import uuid
from concurrent.futures import ThreadPoolExecutor
from nexus.farm_app import protected_livestock as L, scoped_access as access
from nexus.farm_app import test_workspace_access as fixtures
from nexus.farm_app import test_product_gateway as http_fixtures

class LivestockTests(unittest.TestCase):
    setUp=fixtures.WorkspacePermissionTests.setUp

    def payload(self,kind='group',**changes):
        values={'group':dict(name='Fixture goat herd',species='goat',group_type='herd'),
                'animal':dict(identifier='FIX-GOAT-1',name='Fixture goat',species='goat',breed='',sex='unknown',born_on=None,group_id=None),
                'care':dict(target_kind='animal',target_id=1,category='general',observed_at=None,note='Fixture observation; no diagnosis.')}[kind]
        return dict(farm_id=1,source='actual',kind=kind,request_id=str(uuid.uuid4()),values=values)|changes

    def save(self,who='owner',data=None):
        token,csrf=self.sessions[who];return L.save(self.path,token,csrf,data or self.payload())

    def state(self,who='owner',farm=1,**filters):return L.read(self.path,self.sessions[who][0],farm,**filters)

    def test_group_animal_and_care_history_are_real_and_append_only(self):
        group=self.save();animal=self.save(data=self.payload('animal',values=self.payload('animal')['values']|{'group_id':group['id']}))
        self.save('editor',self.payload('care',values=self.payload('care')['values']|{'target_id':animal['id'],'note':'<b>literal report</b>'}))
        state=self.state('viewer');self.assertEqual(state['totals'],dict(groups=1,animals=1,care=1,history=0));self.assertFalse(state['can_write']);self.assertEqual(state['care'][0]['note'],'<b>literal report</b>')
        self.assertNotIn('actor_id',state['care'][0])
        with self.store.connect() as db:
            for table in ('groups','animals','care','receipts'):
                with self.assertRaises(sqlite3.IntegrityError):db.execute('DELETE FROM nexus_livestock_'+table)
                column='record_id' if table=='receipts' else 'id'
                with self.assertRaises(sqlite3.IntegrityError):db.execute('UPDATE nexus_livestock_'+table+' SET '+column+'='+column)

    def test_denied_writes_do_not_create_schema(self):
        for who in ('viewer','other'):
            with self.assertRaises(access.AccessError):self.save(who)
        token,_=self.sessions['owner']
        with self.assertRaises(access.AccessError):L.save(self.path,token,'wrong',self.payload())
        with self.store.connect() as db:self.assertFalse(L.exists(db))

    def test_farm_source_and_reference_isolation(self):
        foreign=self.save('other',self.payload(farm_id=2))
        for farm in (2,True):
            with self.assertRaises((access.AccessError,ValueError)):self.state(farm=farm)
        for changes in [{'group_id':foreign['id']},{'group_id':True}]:
            with self.assertRaises((access.AccessError,ValueError)):self.save(data=self.payload('animal',values=self.payload('animal')['values']|changes))
        group=self.save(data=self.payload(source='test'))
        with self.assertRaises(access.AccessError):self.save(data=self.payload('animal',values=self.payload('animal')['values']|{'group_id':group['id']}))
        with self.assertRaises(access.AccessError):self.save(data=self.payload('care',values=dict(target_kind='group',target_id=foreign['id'],category='general',observed_at=None,note='No access')))
        self.assertEqual(self.state()['groups'],[]);self.assertEqual(len(self.state(source='test')['groups']),1)

    def test_retry_and_changed_retry_and_duplicates(self):
        data=self.payload();first=self.save(data=data);self.assertTrue(self.save('owner',data)['reused'])
        with self.assertRaises(L.LivestockConflict):self.save(data=data|{'values':data['values']|{'name':'Different content'}})
        with self.assertRaises(L.LivestockConflict):self.save(data=self.payload())
        self.assertEqual(len(self.state()['groups']),1)

    def test_concurrent_retry_inserts_once(self):
        data=self.payload()
        with ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(lambda _:self.save(data=data),range(2)))
        self.assertEqual(rows[0]['id'],rows[1]['id']);self.assertEqual(sorted(r['reused'] for r in rows),[False,True])

    def test_species_dates_unknown_fields_and_type_validation(self):
        invalid=[self.payload()|{'role':'owner'},self.payload(values={'name':'x','species':'poultry','group_type':'herd'}),self.payload('animal',values=self.payload('animal')['values']|{'sex':'both'}),self.payload('animal',values=self.payload('animal')['values']|{'born_on':'2999-01-01'}),self.payload('animal',values=self.payload('animal')['values']|{'species':'unreviewed'}),self.payload('animal',values=self.payload('animal')['values']|{'identifier':' '})]
        for data in invalid:
            with self.assertRaises(ValueError):self.save(data=data)
        self.save(data=self.payload('animal'))
        for value in ['2999-01-01T00:00:00Z','2020-01-01T00:00:00','bad']:
            with self.assertRaises(ValueError):self.save(data=self.payload('care',values=self.payload('care')['values']|{'observed_at':value}))
        with self.assertRaises(ValueError):self.save(data=self.payload('care',values=self.payload('care')['values']|{'note':''}))

    def test_revoked_disabled_expired_and_admin_no_membership(self):
        self.save()
        with self.store.connect() as db:
            db.execute('INSERT INTO nexus_platform_admins VALUES (?)',(self.ids['owner'],))
            db.execute('DELETE FROM nexus_farm_memberships WHERE account_id=?',(self.ids['editor'],))
            db.execute('UPDATE nexus_accounts SET disabled=1 WHERE id=?',(self.ids['viewer'],))
        with self.assertRaises(access.AccessError):self.state(farm=2)
        with self.assertRaises(access.AccessError):self.save('editor')
        with self.assertRaises(access.AccessError):self.state('viewer')
        with self.store.connect() as db:db.execute('UPDATE nexus_sessions SET expires_at=0 WHERE account_id=?',(self.ids['owner'],))
        with self.assertRaises(access.AccessError):self.state()

    def test_audit_failure_rolls_back_module_schema(self):
        with self.store.connect() as db:db.execute("CREATE TRIGGER livestock_fixture_failure BEFORE INSERT ON nexus_security_events WHEN NEW.category LIKE 'livestock_%' BEGIN SELECT RAISE(ABORT,'fixture'); END")
        with self.assertRaises(sqlite3.IntegrityError):self.save()
        with self.store.connect() as db:self.assertFalse(L.exists(db))

    def test_backup_contains_livestock_and_does_not_change_source(self):
        from nexus.farm_app.backup import backup_database
        from pathlib import Path
        self.save();self.save(data=self.payload('animal'));self.save(data=self.payload('care'))
        before=self.state()
        backup,_=backup_database(self.path,Path(self.temp.name)/'livestock-backups')
        copied=L.read(backup,self.sessions['owner'][0],1)
        self.assertEqual(copied['groups'],before['groups']);self.assertEqual(copied['animals'],before['animals']);self.assertEqual(copied['care'],before['care'])
        self.assertEqual(self.state()['animals'],before['animals'])

    def test_pagination_and_species_reference(self):
        group=self.save()
        with self.assertRaises(ValueError):self.save(data=self.payload('animal',values=self.payload('animal')['values']|{'species':'sheep','group_id':group['id']}))
        for i in range(102):self.save(data=self.payload('animal',values=self.payload('animal')['values']|{'identifier':f'FIX-{i}'}))
        first=self.state();second=self.state(offset=100)
        self.assertEqual((len(first['animals']),len(second['animals'])),(100,2));self.assertTrue(first['has_next']);self.assertFalse(second['has_next'])
        self.assertFalse({a['id'] for a in first['animals']}&{a['id'] for a in second['animals']})
        for filters in [{'offset':True},{'offset':-1},{'source':'both'}]:
            with self.assertRaises(ValueError):self.state(**filters)

class LivestockHTTPTests(unittest.TestCase):
    setUp=fixtures.WorkspacePermissionTests.setUp
    start=http_fixtures.ProductGatewayTests.start

    def test_route_permissions_origin_csrf_and_filters(self):
        call=self.start();payload=LivestockTests.payload(self)
        for who,status in [(None,401),('viewer',403),('other',403),('owner',200)]:
            with call('/api/livestock',who,payload) as r:self.assertEqual(r.status,status)
        with call('/livestock','viewer') as r:self.assertEqual(r.status,200);self.assertIn(b'livestock-workspace',r.read())
        with call('/api/livestock?farm_id=1','viewer') as r:self.assertEqual(len(json.load(r)['groups']),1)
        for path in ['/api/livestock?farm_id=2','/api/livestock?farm_id=1&farm_id=2','/api/livestock?source=both','/api/livestock?offset=-1','/api/livestock?role=owner']:
            with call(path,'owner') as r:self.assertIn(r.status,(400,403))
        for origin,csrf in [(False,True),(True,False)]:
            with call('/api/livestock','owner',payload,origin,csrf) as r:self.assertEqual(r.status,403)
