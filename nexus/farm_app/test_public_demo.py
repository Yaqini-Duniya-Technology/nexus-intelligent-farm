"""Public release gates: two-client isolation, permissions, CSRF, expiry and quotas."""
import json
import sqlite3
import tempfile
import threading
import unittest
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
try:
    from nexus.farm_app.public_demo import create_app,COOKIE,public_registry
    from nexus.farm_app.public_demo_store import DemoManager,DemoLimit
except ModuleNotFoundError as error:
    if error.name not in ('flask','werkzeug'):raise
    create_app=None
from nexus.farm_app import scoped_access

ORIGIN='https://demo.example.test'

@unittest.skipIf(create_app is None,'Public demo dependencies are installed separately via requirements-demo.txt')
class PublicDemoTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.manager=DemoManager(root=Path(self.temp.name)/'sessions')
        self.addCleanup(self.manager.close)
        self.app=create_app(origin=ORIGIN,manager=self.manager,testing=True);self.client=self.app.test_client()

    def get(self,path,client=None,**kwargs):return (client or self.client).get(path,base_url=ORIGIN,**kwargs)
    def post(self,path,payload,csrf=None,client=None,origin=ORIGIN,**kwargs):
        headers={'Origin':origin}
        if csrf:headers['X-Nexus-CSRF']=csrf
        return (client or self.client).post(path,base_url=ORIGIN,json=payload,headers=headers,**kwargs)

    def start(self,role='owner',client=None):
        response=self.post('/api/demo/start',dict(role=role,fictional_only=True),client=client)
        self.assertEqual(response.status_code,200,response.json)
        self.assertIn('Secure',response.headers['Set-Cookie']);self.assertIn('HttpOnly',response.headers['Set-Cookie']);self.assertIn('SameSite=Strict',response.headers['Set-Cookie'])
        return response.json['csrf']

    def observation(self,csrf,note='DEMO visitor observation',client=None,**changes):
        payload=dict(operation='observation',farm_id=1,field_id=1,note=note)|changes
        return self.post('/api/workspace',payload,csrf,client)

    def test_public_pages_security_headers_and_restricted_registry(self):
        for path in ['/','/demo','/signin','/features','/features/account-administration','/roadmap','/help','/privacy','/terms','/farming/livestock','/healthz']:
            response=self.get(path);self.assertEqual(response.status_code,200,path)
            self.assertIn('frame-ancestors',response.headers['Content-Security-Policy']);self.assertIn('no-store',response.headers['Cache-Control'])
            self.assertIn('noindex',response.headers['X-Robots-Tag'])
        self.assertEqual(self.get('/product-assets/design.css?v=20261231-solutions-2').status_code,200)
        self.assertIn(b'FICTIONAL DEMONSTRATION',self.get('/').data)
        self.assertNotIn(b'Open demo workflow',self.get('/features/account-administration').data)
        self.assertEqual(next(f for f in public_registry()['features'] if f['id']=='account-administration')['status'],'Restricted')
        self.assertEqual(self.get('/app').status_code,303)

    def test_discovery_guides_filters_and_invalid_navigation(self):
        self.assertEqual(self.get('/help?topic=observation').status_code,200)
        self.assertIn(b'What to enter',self.get('/help?topic=observation').data)
        self.assertIn(b'Next guides',self.get('/help').data)
        self.assertIn(b'Previous guides',self.get('/help?offset=12').data)
        self.assertIn(b'No guides matched',self.get('/help?q=zzzznotaguide').data)
        self.assertEqual(self.get('/help?topic=unknown-guide').status_code,400)
        self.assertEqual(self.get('/help?offset=-1').status_code,400)
        self.assertIn(b'No capabilities matched',self.get('/features?q=zzzznotafeature').data)
        self.assertIn(b'Restricted',self.get('/features?status=Restricted').data)
        self.assertEqual(self.get('/features?offset=-1').status_code,400)

    def test_guided_entry_keeps_role_and_session_boundaries(self):
        self.assertEqual(self.get('/getting-started').status_code,200)
        self.assertIn(b'Explore as read-only reviewer',self.get('/evaluator').data)
        self.assertIn(b'<option value="viewer" selected>',self.get('/demo?role=viewer').data)
        self.assertEqual(len(self.manager.instances),0,'Reading a guide must not create a session')
        self.assertEqual(self.get('/demo?role=admin').status_code,400)
        self.assertEqual(self.get('/demo?role=viewer&unexpected=1').status_code,400)
        csrf=self.start('viewer')
        page=self.get('/app').data
        self.assertIn(b'data-mode="viewer"',page)
        self.assertIn(b'Your reviewer role cannot save or correct records',page)
        self.assertEqual(self.observation(csrf).status_code,403)

    def test_mobile_overview_assets_keep_same_origin_and_scope(self):
        self.start()
        page=self.get('/app')
        self.assertIn(b'Mobile farm navigation',page.data)
        self.assertIn(b'farm-identity-fields',page.data)
        self.assertIn(b'font-src \'self\'',page.headers['Content-Security-Policy'].encode())
        for path in ['/product-assets/fonts/manrope-regular.woff2','/product-assets/fonts/manrope-bold.woff2','/product-assets/fonts/OFL-Manrope.txt','/product-assets/workspace-interface.js','/product-assets/cattle-pasture.webp','/product-assets/poultry-house.webp']:
            self.assertEqual(self.get(path).status_code,200,path)
        self.assertEqual(self.get('/product-assets/fonts/unknown.woff2').status_code,404)

    def test_two_visitors_have_distinct_databases_and_persistent_scoped_records(self):
        first_csrf=self.start();other=self.app.test_client();second_csrf=self.start(client=other)
        self.assertEqual(len(self.manager.instances),2)
        self.assertEqual(self.observation(first_csrf,note='DEMO ONLY VISITOR A').status_code,200)
        own=self.get('/api/workspace?farm_id=1').json;separate=self.get('/api/workspace?farm_id=1',other).json
        self.assertIn('DEMO ONLY VISITOR A',json.dumps(own));self.assertNotIn('DEMO ONLY VISITOR A',json.dumps(separate))
        self.assertEqual(len(own['observations']),2);self.assertEqual(len(separate['observations']),1)
        self.assertEqual(self.observation(first_csrf,client=other).status_code,403)
        self.assertNotEqual(first_csrf,second_csrf)
        self.assertEqual(self.get('/api/workspace?farm_id=2').status_code,403)
        self.assertEqual(self.observation(first_csrf,farm_id=2,field_id=3).status_code,403)
        self.assertEqual(self.observation(first_csrf,field_id=3).status_code,403)

    def test_viewer_cannot_write_or_escalate_or_use_platform_admin(self):
        csrf=self.start('viewer');state=self.get('/api/workspace?farm_id=1').json
        self.assertFalse(state['can_write']);self.assertFalse(state['can_create_farm'])
        self.assertEqual(self.observation(csrf).status_code,403)
        self.assertEqual(self.post('/api/workspace',dict(operation='farm',name='DEMO forbidden',location='DEMO'),csrf).status_code,403)
        self.assertEqual(self.post('/api/demo/start',dict(role='admin',fictional_only=True),csrf).status_code,400)
        for path in ['/admin','/api/admin','/api/reset','/api/login','/api/photos','/api/voice-drafts','/api/studio/measurements','/api/resources/state','/workbench']:
            self.assertEqual(self.get(path).status_code,404,path)
            self.assertEqual(self.post(path,{},csrf).status_code,404,path)

    def test_origin_host_csrf_and_bad_input_are_rejected(self):
        self.assertEqual(self.post('/api/demo/start',dict(role='owner',fictional_only=True),origin='https://other.example').status_code,403)
        self.assertEqual(self.client.get('/',base_url='https://bad.example').status_code,403)
        self.assertEqual(self.post('/api/demo/start',dict(role='owner',fictional_only=False)).status_code,400)
        csrf=self.start()
        self.assertEqual(self.observation('wrong-token').status_code,403)
        self.assertEqual(self.observation(None).status_code,403)
        raw='{"operation":"field","operation":"farm","farm_id":1}'
        self.assertEqual(self.client.post('/api/workspace',base_url=ORIGIN,data=raw,content_type='application/json',headers={'Origin':ORIGIN,'X-Nexus-CSRF':csrf}).status_code,400)
        for path in ['/api/workspace?farm_id=1&farm_id=2','/api/protected-resources?farm_id=1&history=maybe','/api/protected-resources?farm_id=1&role=owner']:
            self.assertEqual(self.get(path).status_code,400,path)
        self.assertEqual(self.get('/product-assets/../local_accounts.py').status_code,404)

    def test_new_demo_requires_csrf_when_replacing_active_session_and_rotates_cookie(self):
        csrf=self.start();old_cookie=self.client.get_cookie(COOKIE,domain='demo.example.test').value
        self.assertEqual(self.post('/api/demo/start',dict(role='owner',fictional_only=True)).status_code,403)
        response=self.post('/api/demo/start',dict(role='owner',fictional_only=True),csrf)
        self.assertEqual(response.status_code,200)
        self.assertNotEqual(old_cookie,self.client.get_cookie(COOKIE,domain='demo.example.test').value)
        self.assertEqual(len(self.manager.instances),1)
        with self.assertRaises(scoped_access.AccessError):
            with self.manager.session(old_cookie):pass

    def test_logout_revokes_and_cleans_namespace(self):
        csrf=self.start();folder=next(iter(self.manager.instances.values())).directory
        self.assertEqual(self.post('/api/logout',{},csrf).status_code,200)
        self.assertEqual(self.get('/api/workspace').status_code,401)
        self.assertFalse(folder.exists());self.assertEqual(len(self.manager.instances),0)

    def test_resource_service_and_test_source_remain_isolated(self):
        csrf=self.start();before=self.get('/api/protected-resources?farm_id=1').json
        self.assertEqual(before['balances'][0]['balance'],'20')
        payload=dict(farm_id=1,field_id=1,kind='supply',source='test',reason='DEMO test source',values=dict(name='DEMO test-only item',unit='kg',minimum=None,storage='DEMO store',notes='Fictional sample'))
        self.assertEqual(self.post('/api/protected-resources',payload,csrf).status_code,200)
        self.assertNotIn('DEMO test-only item',json.dumps(self.get('/api/protected-resources?farm_id=1').json))
        self.assertIn('DEMO test-only item',json.dumps(self.get('/api/protected-resources?farm_id=1&source=test').json))

    def test_expiry_and_quota_fail_closed(self):
        self.start();instance=next(iter(self.manager.instances.values()));instance.created-=3601
        self.assertEqual(self.get('/api/workspace').status_code,401);self.assertFalse(instance.directory.exists())
        csrf=self.start();instance=next(iter(self.manager.instances.values()))
        instance.calls.extend([self.manager.clock()]*90)
        self.assertEqual(self.get('/api/workspace').status_code,429)
        self.assertEqual(self.post('/api/logout',{},csrf).status_code,200,'Rate limits must not prevent session revocation')

    def test_capacity_creation_and_storage_limits(self):
        self.manager.capacity=1;csrf=self.start();other=self.app.test_client()
        self.assertEqual(self.post('/api/demo/start',dict(role='owner',fictional_only=True),client=other).status_code,429)
        instance=next(iter(self.manager.instances.values()))
        with instance.database.open('ab') as file:file.write(b'0'*(4*1024*1024))
        self.assertEqual(self.observation(csrf).status_code,429)

    def test_cleanup_waits_for_active_request_lease(self):
        self.start();cookie=self.client.get_cookie(COOKIE,domain='demo.example.test').value
        with self.manager.session(cookie) as instance:
            self.manager.retire(cookie);self.assertTrue(instance.directory.exists())
        self.assertFalse(instance.directory.exists())

    def test_oversized_binary_and_forwarded_origin_requests_fail_closed(self):
        csrf=self.start()
        self.assertEqual(self.client.post('/api/workspace',base_url=ORIGIN,data=b'x'*65537,content_type='application/json',headers={'Origin':ORIGIN,'X-Nexus-CSRF':csrf}).status_code,413)
        self.assertEqual(self.client.post('/api/workspace',base_url=ORIGIN,data=b'file bytes',content_type='application/octet-stream',headers={'Origin':ORIGIN,'X-Nexus-CSRF':csrf}).status_code,415)
        self.assertEqual(self.client.post('/api/workspace',base_url=ORIGIN,json={},headers={'Origin':'https://attacker.example','X-Forwarded-Host':'attacker.example','X-Forwarded-Proto':'https','X-Nexus-CSRF':csrf}).status_code,403)

    def test_production_origin_configuration_rejects_wildcards_and_non_https(self):
        for origin in ['http://demo.example','https://*','https://user:secret@demo.example','https://demo.example/path','https://demo.example/?query=yes']:
            with self.assertRaises(ValueError):create_app(origin=origin,manager=self.manager)

if __name__=='__main__':unittest.main()
