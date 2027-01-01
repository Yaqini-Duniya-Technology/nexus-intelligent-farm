"""Public livestock demo isolation and request-boundary acceptance."""
import unittest
import uuid
try:
    from nexus.farm_app import test_public_demo as public_tests
    create_app=public_tests.create_app
except ModuleNotFoundError:
    create_app=None

@unittest.skipIf(create_app is None,'Requires public-demo dependencies')
class LivestockDemoTests(unittest.TestCase):
    setUp=public_tests.PublicDemoTests.setUp
    get=public_tests.PublicDemoTests.get
    post=public_tests.PublicDemoTests.post
    start=public_tests.PublicDemoTests.start

    def payload(self,**changes):return dict(farm_id=1,source='actual',kind='group',request_id=str(uuid.uuid4()),values=dict(name='DEMO only visitor A herd',species='goat',group_type='herd'))|changes

    def test_livestock_entry_is_opt_in_and_has_real_isolated_records(self):
        page=self.get('/demo?workspace=livestock')
        self.assertEqual(page.status_code,200);self.assertIn(b'data-workspace="livestock"',page.data);self.assertEqual(len(self.manager.instances),0)
        response=self.post('/api/demo/start',dict(role='owner',fictional_only=True,workspace='livestock'))
        self.assertEqual(response.json['next'],'/livestock');csrf=response.json['csrf']
        self.assertIn(b'livestock-workspace',self.get('/livestock').data)
        state=self.get('/api/livestock?farm_id=1').json
        self.assertEqual(state['totals'],dict(groups=1,animals=1,care=1,history=0));self.assertTrue(state['can_write'])
        data=self.payload();saved=self.post('/api/livestock',data,csrf);self.assertEqual(saved.status_code,200)
        self.assertTrue(self.post('/api/livestock',data,csrf).json['reused'])
        other=self.app.test_client();self.start(client=other)
        self.assertNotIn('DEMO only visitor A herd',str(self.get('/api/livestock?farm_id=1',other).json))
        self.assertEqual(self.get('/api/livestock?farm_id=2').status_code,403)
        self.assertEqual(self.post('/api/livestock',self.payload(farm_id=2),csrf).status_code,403)

    def test_history_http_is_scoped_and_reviewer_cannot_correct(self):
        csrf=self.start('owner')
        data=self.payload(kind='correction',values=dict(animal_id=1,expected_revision=0,changes={'breed':'DEMO corrected breed'},reason='DEMO verified transcription'))
        saved=self.post('/api/livestock',data,csrf);self.assertEqual(saved.status_code,200)
        self.assertTrue(self.post('/api/livestock',data,csrf).json['reused'])
        state=self.get('/api/livestock?farm_id=1').json
        self.assertEqual(state['animals'][0]['breed'],'DEMO corrected breed')
        self.assertEqual(state['history'][0]['previous'],{'breed':'Not verified'})
        self.assertEqual(self.post('/api/livestock',data|{'request_id':str(uuid.uuid4())},csrf).status_code,409)
        other=self.app.test_client();viewer_csrf=self.start('viewer',client=other)
        self.assertEqual(self.get('/api/livestock?farm_id=1',other).json['history'],[])
        self.assertEqual(self.post('/api/livestock',data,viewer_csrf,client=other).status_code,403)

    def test_viewer_csrf_and_source_and_query_guards(self):
        csrf=self.start('viewer');state=self.get('/api/livestock?farm_id=1').json
        self.assertFalse(state['can_write']);self.assertEqual(self.post('/api/livestock',self.payload(),csrf).status_code,403)
        self.assertEqual(self.post('/api/livestock',self.payload()).status_code,403)
        self.assertEqual(self.get('/api/livestock?farm_id=1&source=test').json['groups'],[])
        for path in ['/api/livestock?farm_id=1&farm_id=2','/api/livestock?role=owner','/api/livestock?source=both','/api/livestock?offset=-1','/demo?workspace=admin']:
            self.assertEqual(self.get(path).status_code,400,path)
        self.assertEqual(self.post('/api/demo/start',dict(role='owner',fictional_only=True,workspace='admin'),csrf).status_code,400)
        self.assertEqual(self.post('/api/livestock',self.payload(),csrf,origin='https://foreign.example').status_code,403)

    def test_livestock_rows_count_towards_public_quota(self):
        csrf=self.start()
        instance=next(iter(self.manager.instances.values()))
        from nexus.farm_app import local_accounts,protected_livestock
        from contextlib import closing
        with closing(local_accounts.connect(instance.database)) as db,db:
            for i in range(120):
                db.execute("INSERT INTO nexus_livestock_groups(farm_id,source,name,species,group_type,created_at,actor_id) VALUES (1,'test',?,'goat','herd','2026-01-01',1)",(f'DEMO quota herd {i}',))
        self.assertEqual(self.post('/api/livestock',self.payload(),csrf).status_code,429)
