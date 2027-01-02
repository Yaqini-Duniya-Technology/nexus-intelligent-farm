"""Real HTTP acceptance for the additive gateway and preserved access boundary."""
import json
import threading
import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
from http.server import ThreadingHTTPServer
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from nexus.farm_app import product_gateway, product_registry
from nexus.farm_app import test_workspace_access as fixtures

class ProductGatewayTests(unittest.TestCase):
    setUp=fixtures.WorkspacePermissionTests.setUp

    def start(self):
        server=ThreadingHTTPServer(('127.0.0.1',0),product_gateway.make_handler(self.path))
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        self.addCleanup(server.server_close);self.addCleanup(server.shutdown)
        base=f'http://127.0.0.1:{server.server_port}'
        def call(path,who=None,data=None,origin=True,csrf=True,host=None):
            headers={}
            if host:headers['Host']=host
            if who:headers['Cookie']='nexus_session='+self.sessions[who][0]
            if data is not None:
                headers['Content-Type']='application/json'
                if origin:headers['Origin']=base
                if who and csrf:headers['X-Nexus-CSRF']=self.sessions[who][1]
            req=Request(base+path,json.dumps(data).encode() if data is not None else None,headers)
            try:return urlopen(req)
            except HTTPError as error:return error
        return call

    def test_public_pages_and_filter_escaping(self):
        call=self.start()
        for path in ['/','/signin','/register','/recovery','/features','/roadmap','/help','/pilot','/evaluator','/trust','/privacy','/terms','/about','/accessibility','/releases','/demo','/farming/crops','/farming/livestock','/farming/mixed']:
            with call(path) as response:
                self.assertEqual(response.status,200,path)
                body=response.read().decode();self.assertIn('Yaqini &amp; Duniya Tech Limited',body)
                self.assertIn('frame-ancestors',response.headers['Content-Security-Policy'])
                self.assertNotIn('Private other farm',body)
        with call('/features?q=%3Cscript%3E') as response:
            body=response.read().decode();self.assertIn('&lt;script&gt;',body);self.assertNotIn('<script>',body)
        for path in ['/features?offset=no','/features?offset=999999999999','/features?q=x&q=y','/help?q=x&q=y','/features?unknown=1']:
            with call(path) as response:self.assertEqual(response.status,400,path)

    def test_all_capabilities_have_valid_preview_and_honest_launch(self):
        call=self.start()
        for f in product_registry.registry()['features']:
            with call('/features/'+f['id']) as response:
                self.assertEqual(response.status,200)
                body=response.read().decode()
                self.assertIn(f['status'],body)
                if not f['route']:self.assertNotIn('Open protected workflow',body)
        with call('/features/unknown') as response:self.assertEqual(response.status,404)

    def test_assets_and_legacy_allowlist(self):
        call=self.start()
        for name in product_gateway.FILES:
            with call('/product-assets/'+name) as response:
                self.assertEqual(response.status,200);self.assertEqual(response.headers['Content-Type'],product_gateway.FILES[name])
        for path in ['/product-assets/../local_accounts.py','/product-assets/feature_registry.json','/api/state','/api/studio/state','/api/market/state','/workbench','/resources','/market']:
            with call(path,'owner') as response:self.assertEqual(response.status,404,path)
        with call('/account','owner') as response:self.assertIn('reset-token',response.read().decode())

    def test_missing_packaged_asset_returns_safe_not_found(self):
        call=self.start()
        with TemporaryDirectory() as directory, patch.object(product_gateway,'ASSETS',Path(directory)):
            with call('/product-assets/reference.css') as response:
                self.assertEqual(response.status,404)
                self.assertEqual(json.load(response),{'error':'Asset unavailable'})

    def test_protected_core_still_enforces_tenant_role_csrf_and_session(self):
        call=self.start()
        payload=dict(operation='observation',farm_id=1,field_id=1,note='DEMO gateway HTTP observation')
        with call('/api/workspace', 'owner',payload) as response:
            self.assertEqual(response.status,200);saved=json.load(response);self.assertIn('observation_id',saved)
        with call('/api/workspace?farm_id=1','viewer') as response:
            self.assertEqual(response.status,200);self.assertEqual(len(json.load(response)['observations']),1)
        for who,data,origin,csrf in [('viewer',payload,True,True),('other',payload,True,True),('owner',payload,False,True),('owner',payload,True,False)]:
            with call('/api/workspace',who,data,origin,csrf) as response:self.assertEqual(response.status,403)
        with call('/api/workspace?farm_id=2','owner') as response:self.assertEqual(response.status,403)
        with call('/api/workspace') as response:self.assertEqual(response.status,401)
        with call('/app') as response:self.assertIn('Good to see you',response.read().decode())
        for path in ['/app','/workspace','/field-inspections','/protected-seasons']:
            with call(path,'owner') as response:
                self.assertEqual(response.status,200);self.assertIn('noindex',response.read().decode())

    def test_wrong_host_denied_and_logout_revokes(self):
        call=self.start()
        with call('/',host='untrusted.example') as response:self.assertEqual(response.status,403)
        with call('/api/logout','owner',{}) as response:self.assertEqual(response.status,200)
        with call('/api/workspace','owner') as response:self.assertEqual(response.status,401)

if __name__=='__main__':unittest.main()
