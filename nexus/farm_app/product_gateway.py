"""Additive local product gateway over verified protected services; never internet-bind."""
import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from nexus.farm_app import authenticated_workspace, local_accounts, product_pages, protected_resources, request_inputs
from nexus.farm_app import scoped_access as access, workspace_access, protected_livestock as livestock
from nexus.farm_app.product_registry import registry

ASSETS=Path(__file__).with_name('product_assets')
RELEASE='nexus-livestock-intelligence-v1'
FILES={'livestock-intelligence.js':'text/javascript; charset=utf-8','livestock.js':'text/javascript; charset=utf-8','feature-records.webp':'image/webp','feature-resources.webp':'image/webp','feature-animals.webp':'image/webp','feature-market.webp':'image/webp','feature-twin.webp':'image/webp','feature-offline.webp':'image/webp','roadmap-records.webp':'image/webp','roadmap-pilot.webp':'image/webp','roadmap-livestock.webp':'image/webp','roadmap-services.webp':'image/webp','home-mixed.webp':'image/webp','workspace-interface.js':'text/javascript; charset=utf-8','cattle-pasture.webp':'image/webp','poultry-house.webp':'image/webp','fonts/manrope-regular.woff2':'font/woff2','fonts/manrope-bold.woff2':'font/woff2','fonts/OFL-Manrope.txt':'text/plain; charset=utf-8','record-guidance.js':'text/javascript; charset=utf-8','design.css':'text/css; charset=utf-8','product.js':'text/javascript; charset=utf-8','resources.js':'text/javascript; charset=utf-8',
       'crop-fields.webp':'image/webp','crop-fields-small.webp':'image/webp','goat-paddock.webp':'image/webp','goat-paddock-small.webp':'image/webp','farm-hero.webp':'image/webp','farm-hero-small.webp':'image/webp','favicon.svg':'image/svg+xml'}

FILES['reference.css']='text/css; charset=utf-8'
# Explicit reviewed static assets; never serve arbitrary filesystem paths.
FILES['brand/nexus-app-icon.svg']='image/svg+xml'
FILES['brand/nexus-horizontal-dark.png']='image/png'
FILES['brand/nexus-horizontal-dark.svg']='image/svg+xml'
FILES['brand/nexus-horizontal-transparent.png']='image/png'
FILES['brand/nexus-horizontal-transparent.svg']='image/svg+xml'
FILES['brand/nexus-horizontal-white.png']='image/png'
FILES['brand/nexus-horizontal-white.svg']='image/svg+xml'
FILES['brand/nexus-icon-192.png']='image/png'
FILES['brand/nexus-icon-512.png']='image/png'
FILES['brand/nexus-stacked.png']='image/png'
FILES['brand/nexus-stacked.svg']='image/svg+xml'
FILES['brand/nexus-symbol.png']='image/png'
FILES['brand/nexus-symbol.svg']='image/svg+xml'
FILES['fonts/OFL-inter.txt']='text/plain; charset=utf-8'
FILES['fonts/OFL-montserrat.txt']='text/plain; charset=utf-8'
FILES['fonts/inter-400.woff2']='font/woff2'
FILES['fonts/inter-500.woff2']='font/woff2'
FILES['fonts/inter-600.woff2']='font/woff2'
FILES['fonts/inter-700.woff2']='font/woff2'
FILES['fonts/montserrat-600.woff2']='font/woff2'
FILES['fonts/montserrat-700.woff2']='font/woff2'
FILES['fonts/reference-fonts.css']='text/css; charset=utf-8'
FILES['home-crops.webp']='image/webp'
FILES['home-evidence.webp']='image/webp'
FILES['home-intelligence.webp']='image/webp'
FILES['home-livestock.webp']='image/webp'
FILES['home-market.webp']='image/webp'
FILES['home-mixed.webp']='image/webp'
FILES['home-offline.webp']='image/webp'
FILES['home-operations.webp']='image/webp'
FILES['home-resources.webp']='image/webp'
FILES['manifest.webmanifest']='application/manifest+json'
FILES['reference-hero-small.webp']='image/webp'
FILES['reference-hero.webp']='image/webp'

CSP="default-src 'none'; manifest-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self'; font-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'; object-src 'none'"


def make_handler(database):
    parent=authenticated_workspace.make_handler(database)
    class Handler(parent):
        def respond(self,status,body,cookie=None):
            raw=body if isinstance(body,bytes) else json.dumps(body,ensure_ascii=False).encode()
            path=urlparse(self.path).path
            if isinstance(body,bytes) and status==200 and path in ('/workspace','/field-inspections','/protected-seasons') and b'<html' in body[:100].lower():
                raw=product_pages.legacy_workspace(body,path)
            elif isinstance(body,bytes) and b'<html' in body[:100].lower() and not b'class="site-header"' in body:
                # Add navigation only; preserve each working legacy form and script ID.
                nav=b'<nav class="legacy-shell" aria-label="NEXUS workspace"><a href="/app">NEXUS workspace</a><a href="/workspace">Farm operations</a><a href="/protected-seasons">Crop seasons</a><a href="/field-inspections">Inspections</a><a href="/protected-resources">Farm resources</a><a href="/features">All features</a><a href="/help">Help</a><a href="/account">Account and recovery</a></nav>'
                raw=raw.replace(b'href="/">Account and notes',b'href="/account">Account and notes')
                raw=raw.replace(b'<h1',nav+b'<h1',1)
                raw=raw.replace(b'<style>',b'<link rel="stylesheet" href="/product-assets/design.css"><meta name="robots" content="noindex,nofollow"><style>',1)
            self.send_response(status)
            self.send_header('Content-Type','text/html; charset=utf-8' if isinstance(body,bytes) else 'application/json; charset=utf-8')
            self.send_header('Content-Length',str(len(raw)))
            self.send_header('Cache-Control','no-store')
            self.send_header('Content-Security-Policy',CSP)
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Referrer-Policy','no-referrer')
            self.send_header('Permissions-Policy','camera=(), microphone=(), geolocation=()')
            if cookie:self.send_header('Set-Cookie',cookie)
            self.end_headers();self.wfile.write(raw)

        def do_GET(self):
            if not self.valid_host():return self.respond(403,{'error':'Use the local host and port'})
            parsed=urlparse(self.path)
            try:
                q=parse_qs(parsed.query,keep_blank_values=True)
                if any(len(v)!=1 for v in q.values()):raise ValueError('Use one value per filter')
                query={k:v[0] for k,v in q.items()}
                if parsed.path.startswith('/product-assets/'):
                    name=parsed.path.removeprefix('/product-assets/')
                    if name not in FILES:return self.respond(404,{'error':'Asset unavailable'})
                    try:raw=(ASSETS/name).read_bytes()
                    except FileNotFoundError:return self.respond(404,{'error':'Asset unavailable'})
                    self.send_response(200)
                    self.send_header('Content-Type',FILES[name]);self.send_header('Content-Length',str(len(raw)))
                    self.send_header('Cache-Control','public, max-age=300');self.send_header('X-Content-Type-Options','nosniff')
                    self.send_header('Content-Security-Policy',CSP);self.end_headers();self.wfile.write(raw);return
                if parsed.path=='/healthz':return self.respond(200,{'status':'ok','mode':'local-development','release':RELEASE})
                if parsed.path=='/robots.txt':
                    raw=b'User-agent: *\nDisallow: /\n';self.send_response(200);self.send_header('Content-Type','text/plain');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw);return
                if parsed.path=='/api/features':return self.respond(200,registry())
                if parsed.path=='/api/livestock-intelligence':
                    if set(query)-{'farm_id','source','offset','animal_id','snapshots'}:raise ValueError('Unknown intelligence filter')
                    if query.get('snapshots','false') not in ('true','false'):raise ValueError('Invalid snapshot mode')
                    def intel_number(key,default=None):
                        value=query.get(key)
                        if value is None:return default
                        if not value.isascii() or not value.isdigit() or len(value)>9:raise ValueError('Invalid intelligence identifier')
                        return int(value)
                    return self.respond(200,livestock.read(database,self.token(),intel_number('farm_id'),source=query.get('source','actual'),offset=intel_number('offset',0),include_intelligence=True,animal_id=intel_number('animal_id'),include_snapshots=query.get('snapshots','false')=='true'))
                if parsed.path=='/livestock-intelligence':
                    workspace_access.read(database,self.token())
                    return self.respond(200,product_pages.livestock_intelligence_workspace())
                if parsed.path=='/api/livestock':
                    if set(query)-{'farm_id','source','offset'}:raise ValueError('Unknown livestock filter')
                    def livestock_number(key,default=None):
                        value=query.get(key)
                        if value is None:return default
                        if not value.isascii() or not value.isdigit() or len(value)>9:raise ValueError('Invalid livestock identifier')
                        return int(value)
                    return self.respond(200,livestock.read(database,self.token(),livestock_number('farm_id'),source=query.get('source','actual'),offset=livestock_number('offset',0)))
                if parsed.path=='/livestock':
                    workspace_access.read(database,self.token())
                    return self.respond(200,product_pages.livestock_workspace())
                if parsed.path=='/api/protected-resources':
                    if set(query)-{'farm_id','field_id','source','kind','history','offset'}:raise ValueError('Unknown resource filter')
                    def number(key,default=None):
                        value=query.get(key)
                        if value is None:return default
                        if not value.isascii() or not value.isdigit() or len(value)>9:raise ValueError('Invalid resource identifier')
                        return int(value)
                    if query.get('history','false') not in ('true','false'):raise ValueError('Invalid history filter')
                    return self.respond(200,protected_resources.read(database,self.token(),number('farm_id'),
                        field_id=number('field_id'),source=query.get('source','actual'),kind=query.get('kind',''),
                        history=query.get('history','false')=='true',offset=number('offset',0)))
                if parsed.path=='/protected-resources':
                    workspace_access.read(database,self.token())
                    return self.respond(200,product_pages.resource_workspace())
                if parsed.path=='/':return self.respond(200,product_pages.home())
                if parsed.path=='/signin':return self.respond(200,product_pages.signin())
                if parsed.path=='/features':
                    if set(query)-{'q','category','status','offset'}:raise ValueError('Unknown filter')
                    if len(query.get('offset','0'))>8:raise ValueError('Offset too large')
                    return self.respond(200,product_pages.directory(query))
                if parsed.path.startswith('/features/'):
                    raw=product_pages.detail(parsed.path.removeprefix('/features/'))
                    return self.respond(200,raw) if raw else self.respond(404,{'error':'Capability not found'})
                if parsed.path.startswith('/farming/'):
                    raw=product_pages.farming(parsed.path.removeprefix('/farming/'))
                    return self.respond(200,raw) if raw else self.respond(404,{'error':'Environment not found'})
                if parsed.path in ('/help','/help-centre'):
                    if set(query)-{'q','category','topic','offset'}:raise ValueError('Unknown help filter')
                    return self.respond(200,product_pages.help_page(query))
                if parsed.path=='/app':
                    workspace_access.read(database,self.token())
                    return self.respond(200,product_pages.app())
                if parsed.path=='/account':
                    previous=self.path
                    try:self.path='/';return super().do_GET()
                    finally:self.path=previous
                raw=product_pages.article(parsed.path.removeprefix('/'))
                if raw:return self.respond(200,raw)
                return super().do_GET()
            except access.AccessError as error:
                if parsed.path in ('/app','/protected-resources','/livestock','/livestock-intelligence') and error.status==401:
                    self.send_response(303);self.send_header('Location','/signin');self.send_header('Cache-Control','no-store');self.send_header('Content-Length','0');self.end_headers();return
                return self.respond(error.status,{'error':str(error)})
            except (ValueError,TypeError,OverflowError):return self.respond(400,{'error':'Check the selected filters and try again'})
            except sqlite3.Error:return self.respond(503,{'error':'Records temporarily unavailable. Retry or contact your operator.'})

        def do_POST(self):
            parsed=urlparse(self.path)
            if parsed.path not in ('/api/protected-resources','/api/livestock'):return super().do_POST()
            if not self.valid_host() or self.headers.get_all('Origin',[])!=['http://'+self.headers.get('Host','')]:
                return self.respond(403,{'error':'Matching local Origin required'})
            try:
                if parsed.query:raise ValueError('Do not use query parameters when saving')
                if len(self.headers.get_all('X-Nexus-CSRF',[]))>1:raise access.AccessError('Refresh before saving')
                data=request_inputs.parse_object(request_inputs.read_request(self))
                return self.respond(200,(livestock.save if parsed.path=='/api/livestock' else protected_resources.save)(database,self.token(),self.headers.get('X-Nexus-CSRF'),data))
            except access.AccessError as error:return self.respond(error.status,{'error':str(error)})
            except (protected_resources.ResourceConflict,livestock.LivestockConflict) as error:return self.respond(409,{'error':str(error)})
            except request_inputs.RequestError as error:
                self.close_connection=True
                return self.respond(error.status,{'error':str(error)})
            except (ValueError,TypeError,OverflowError) as error:return self.respond(400,{'error':str(error)})
            except sqlite3.Error:return self.respond(503,{'error':'Could not save. Check stored records before retrying.'})
    return Handler


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--version',action='version',version=RELEASE)
    parser.add_argument('--database',required=True)
    parser.add_argument('--port',type=int,default=8080)
    args=parser.parse_args()
    if not 1<=args.port<=65535:parser.error('Choose a port from 1 to 65535')
    path=Path(args.database).expanduser().resolve()
    try:
        with closing(local_accounts.connect(path)):pass
        registry()
        server=authenticated_workspace.AuthenticatedServer(('127.0.0.1',args.port),make_handler(path))
    except (ValueError,OSError,sqlite3.Error) as error:parser.exit(1,f'Gateway cannot start: {error}\n')
    print(f'NEXUS local product gateway: http://127.0.0.1:{args.port}\nLocal development only; selected database: {path}',flush=True)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()

if __name__=='__main__':main()

