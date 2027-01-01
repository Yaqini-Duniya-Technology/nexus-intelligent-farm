"""Local gateway and public-demo isolation for the evidence workbench."""
import json
import unittest
import uuid
from nexus.farm_app import test_workspace_access as fixtures,test_product_gateway as gateway
from nexus.farm_app import test_protected_livestock as livestock_tests
try:
    from nexus.farm_app import test_public_demo as demo
    create_app=demo.create_app
except ModuleNotFoundError:
    create_app=None

class IntelligenceLocalHTTPTests(unittest.TestCase):
    setUp=fixtures.WorkspacePermissionTests.setUp
    start=gateway.ProductGatewayTests.start

    def test_gateway_auth_scope_and_asset(self):
        call=self.start()
        with call('/api/livestock-intelligence',None) as r:self.assertEqual(r.status,401)
        payload=livestock_tests.LivestockTests.payload(self,'animal')
        with call('/api/livestock','owner',payload) as r:self.assertEqual(r.status,200)
        with call('/api/livestock-intelligence?farm_id=1&animal_id=1','viewer') as r:
            result=json.load(r);self.assertFalse(result['can_write']);self.assertEqual(result['intelligence']['profile']['animal']['identifier'],'FIX-GOAT-1')
        for path in ['/api/livestock-intelligence?farm_id=2','/api/livestock-intelligence?farm_id=1&animal_id=2','/api/livestock-intelligence?farm_id=1&farm_id=2','/api/livestock-intelligence?role=owner','/api/livestock-intelligence?animal_id=true','/api/livestock-intelligence?offset=-1']:
            with call(path,'owner') as r:self.assertIn(r.status,(400,403))
        with call('/livestock-intelligence','viewer') as r:self.assertEqual(r.status,200);self.assertIn(b'livestock-intelligence',r.read())
        with call('/product-assets/livestock-intelligence.js?v=1',None) as r:self.assertEqual(r.status,200)

@unittest.skipIf(create_app is None,'Requires public-demo dependencies')
class IntelligenceDemoHTTPTests(unittest.TestCase):
    setUp=demo.PublicDemoTests.setUp
    get=demo.PublicDemoTests.get
    post=demo.PublicDemoTests.post
    start=demo.PublicDemoTests.start

    def payload(self):return dict(farm_id=1,source='actual',kind='weight',request_id=str(uuid.uuid4()),values=dict(animal_id=1,kg=25,method='scale',observed_at='2020-01-01T00:00:00Z',note='DEMO HTTP private weight marker'))

    def test_dedicated_entry_and_compact_snapshot_reads(self):
        entry=self.get('/livestock-intelligence');self.assertEqual(entry.status_code,303);self.assertTrue(entry.headers['Location'].endswith('/demo?workspace=intelligence'))
        self.assertEqual(self.get('/demo?workspace=intelligence').status_code,200)
        started=self.post('/api/demo/start',dict(role='owner',fictional_only=True,workspace='intelligence'))
        self.assertEqual(started.json['next'],'/livestock-intelligence');csrf=started.json['csrf']
        state=self.get('/api/livestock-intelligence?farm_id=1&animal_id=1').json
        payload=dict(farm_id=1,source='actual',kind='intelligence_review',request_id=str(uuid.uuid4()),values=dict(animal_id=1,note='DEMO review snapshot',decision='acknowledged',snapshot_id=state['intelligence']['profile']['snapshot_id']))
        self.assertEqual(self.post('/api/livestock',payload,csrf).status_code,200)
        compact=self.get('/api/livestock-intelligence?farm_id=1&animal_id=1').json
        self.assertNotIn('snapshot',compact['intelligence']['entries'][0]['values'])
        exported=self.get('/api/livestock-intelligence?farm_id=1&animal_id=1&snapshots=true').json
        self.assertIn('snapshot',exported['intelligence']['entries'][0]['values'])
        self.assertEqual(self.get('/api/livestock-intelligence?snapshots=all').status_code,400)

    def test_seeded_demonstration_and_independent_visitors(self):
        self.assertEqual(self.get('/api/livestock-intelligence').status_code,401)
        csrf=self.start();state=self.get('/api/livestock-intelligence?farm_id=1&animal_id=1').json
        profile=state['intelligence']['profile'];self.assertEqual(profile['trend']['sample_count'],3);self.assertEqual(profile['trend']['estimated_count'],1)
        self.assertIn('recorded-weight-decrease-v1',[s['rule_id'] for s in profile['signals']])
        self.assertEqual(state['intelligence']['summary']['production']['milk']['quantity'],2)
        self.assertEqual(self.post('/api/livestock',self.payload(),csrf).status_code,200)
        other=self.app.test_client();self.start(client=other)
        self.assertNotIn('DEMO HTTP private weight marker',str(self.get('/api/livestock-intelligence?farm_id=1&animal_id=1',other).json))
        self.assertIn('DEMO HTTP private weight marker',str(self.get('/api/livestock-intelligence?farm_id=1&animal_id=1').json))
        for path in ['/api/livestock-intelligence?farm_id=2','/api/livestock-intelligence?farm_id=1&animal_id=2','/api/livestock-intelligence?farm_id=1&source=test&animal_id=1']:
            self.assertEqual(self.get(path).status_code,403)
        self.assertEqual(self.get('/api/livestock-intelligence?farm_id=1&animal_id=1&animal_id=2').status_code,400)
        self.assertEqual(self.get('/api/livestock-intelligence?farm_id=1&admin=true').status_code,400)

    def test_viewer_origin_csrf_and_unknown_fields(self):
        csrf=self.start('viewer');self.assertEqual(self.get('/livestock-intelligence').status_code,200)
        self.assertEqual(self.post('/api/livestock',self.payload(),csrf).status_code,403)
        owner=self.app.test_client();csrf=self.start(client=owner)
        for origin,token in [('https://other.example.test',csrf),(demo.ORIGIN,'wrong')]:
            self.assertEqual(self.post('/api/livestock',self.payload(),token,owner,origin).status_code,403)
        bad=self.payload();bad['values']['role']='owner';self.assertEqual(self.post('/api/livestock',bad,csrf,owner).status_code,400)
        self.assertEqual(self.post('/api/livestock-intelligence',{},csrf,owner).status_code,404)

    def test_evidence_rows_count_toward_demo_quota(self):
        token=self.start()
        instance=next(iter(self.manager.instances.values()))
        from nexus.farm_app import local_accounts
        from contextlib import closing
        with closing(local_accounts.connect(instance.database)) as db,db:
            for i in range(120):db.execute("INSERT INTO nexus_livestock_entries(farm_id,source,animal_id,kind,values_json,occurred_at,created_at,actor_id) VALUES (1,'actual',1,'weight','{}','2020-01-01','2020-01-01',1)")
        self.assertEqual(self.post('/api/livestock',self.payload(),token).status_code,429)

if __name__=='__main__':unittest.main()
