"""Production WSGI adapter for bounded, isolated fictional NEXUS demonstrations.

The local development gateway and its Host/Origin/cookie rules are unchanged.
Only explicitly listed, farm-authorised services are exposed here.
"""
import atexit
import copy
import hmac
import os
import secrets
import sqlite3
from contextlib import closing
from html import escape
from pathlib import Path
from urllib.parse import urlparse,urlencode
from flask import Flask,Response,g,jsonify,redirect,request
from werkzeug.exceptions import HTTPException
from nexus.farm_app import product_pages as pages,product_gateway as local_gateway
from nexus.farm_app import workspace_access as workflows,protected_resources as resources,protected_livestock as livestock
from nexus.farm_app import scoped_access as access,local_accounts,request_inputs
from nexus.farm_app.field_inspections import InspectionConflict
from nexus.farm_app.product_registry import registry
from nexus.farm_app.public_demo_store import DemoManager,DemoLimit

RELEASE='nexus-public-demo-livestock-intelligence-v1'
COOKIE='__Host-nexus_demo'
ROOT=Path(__file__).parent
PRIVATE_PAGES={'/workspace':'authenticated_workspace.html','/field-inspections':'authenticated_inspections.html','/protected-seasons':'authenticated_seasons.html'}
SCRIPTS={'/workspace.js':'authenticated_workspace.js','/inspections.js':'authenticated_inspections.js','/protected-seasons.js':'authenticated_seasons.js'}
RESTRICTED={'register-farm','account-administration','account-recovery'}


def public_registry():
    data=copy.deepcopy(registry())
    data['scope']='Isolated fictional-data public demonstration; operator-only features are restricted. Not a genuine farmer pilot.'
    for feature in data['features']:
        if feature['id'] in RESTRICTED or feature.get('route') in ('/admin','/signin'):
            feature.update(status='Restricted',route=None,readiness='Restricted',frontend='Operator-only capability; unavailable in the public demonstration')
    return data


def demo_html(raw):
    html=raw.decode() if isinstance(raw,bytes) else raw
    html=html.replace('Local development preview · Verified workflows have defined pilot limits.','Public demonstration · Fictional records · Temporary, isolated sessions.')
    html=html.replace('Protected crop workflows are available for a local pilot;','Verified crop and resource workflows are available in this isolated demo;')
    html=html.replace('Demonstration access →','Try Live Demo →')
    html=html.replace('Yaqini &amp; Duniya Technology','Yaqini &amp; Duniya Tech Limited')
    html=html.replace('No cloud deployment or complete product transformation is claimed.','Cloud access is limited to this isolated fictional-data demonstration; the complete product remains under development.')
    banner='<div class="demo-banner" role="note"><strong>FICTIONAL DEMONSTRATION DATA.</strong> Each visitor has a separate temporary farm. Do not enter real personal or farm information. “Actual” labels refer only to this fictional scenario. <a href="/demo">Start a fresh demo</a></div>'
    if '<body>' in html:html=html.replace('<body>','<body>'+banner,1)
    else:
        nav='<nav class="legacy-shell" aria-label="Demo workspace"><a href="/app">Farm overview</a><a href="/workspace">Farm records</a><a href="/protected-seasons">Seasons</a><a href="/field-inspections">Inspections</a><a href="/protected-resources">Farm resources</a><a href="/help">Help</a><a href="/demo">Fresh demo</a></nav>'
        html=html.replace('<h1',banner+nav+'<h1',1)
        html=html.replace('<style>','<link rel="stylesheet" href="/product-assets/design.css?v=20261231-ten-1"><style>',1)
    style='<style>.demo-banner{padding:12px 24px;background:#fff3ce;border-bottom:1px solid #d4b56c;color:#463718;font:13px/1.6 system-ui}.demo-banner a{color:#294f35;font-weight:700;margin-left:12px}</style>'
    html=html.replace('</head>',style+'</head>',1) if '</head>' in html else html.replace('<style>',style+'<style>',1)
    return Response(html,content_type='text/html; charset=utf-8')


def demo_entry(role='owner',workspace='crop'):
    if role not in ('owner','viewer') or workspace not in ('crop','livestock','intelligence'):raise ValueError('Choose a supported demo role and workspace')
    body='''<section class="demo-welcome"><aside class="demo-scene"><img src="/product-assets/farm-hero.webp" width="1680" height="946" alt="Illustrative Nigerian farmers reviewing records beside crops"><div><p class="eyebrow">EXPLORE BEFORE YOU COMMIT</p><h1>A farm to explore.<br>A future to imagine.</h1><p>Try working crop, livestock-record and resource tools. Discover the wider NEXUS vision at your own pace.</p><small>Original illustration. Not a NEXUS customer farm.</small></div></aside><div class="demo-panel"><p class="eyebrow">YOUR GUIDED FIRST STEP</p><h2>Welcome to your<br>NEXUS demo.</h2><p class="muted">A fictional maize, cassava and goat farm is ready for you. Choose how you would like to explore.</p><form id="public-demo-start"><label>Choose your demo role<select id="demo-role"><option value="owner">Farmer — crop and livestock records</option><option value="viewer">Reviewer — read-only sample farm</option></select></label><div class="role-explainer"><strong>Farmer</strong><p>Record observations, explore inspections and seasons, manage fictional resources and keep basic livestock records.</p><strong>Reviewer</strong><p>Explore the same workflows with read-only permissions.</p></div><label class="consent-row"><input type="checkbox" id="demo-fictional" required><span>I will use fictional information only. I understand that these entries are temporary.</span></label><button type="submit">Start Live Demo →</button><p id="demo-message" role="status" aria-live="polite"></p></form><p class="demo-assurance">No email or password required · Separate session for each visitor</p><details class="demo-boundaries"><summary>What to expect and what is still coming</summary><p>Working workflows include fields, observations, human-review tasks, follow-ups, seasons, inspections, twelve resource workflows, and animal/group registration with care observations.</p><p>Entries expire after 20 minutes of inactivity, one hour, or a service restart. Free hosting can take longer to wake up. Use fictional information only.</p><p>Advanced livestock care, mixed-farm summaries, commerce and finance remain previews. No real payments, uploads, external notifications or verified AI diagnoses are enabled. Genuine farmer pilots require a separate environment.</p></details><a class="section-link" href="/evaluator">Reviewing NEXUS for a programme? Start here →</a></div></section>'''
    body=body.replace('<form id="public-demo-start">','<form id="public-demo-start" data-workspace="'+workspace+'">')
    if role=='viewer':body=body.replace('<option value="viewer">','<option value="viewer" selected>')
    body=body.replace('<p class="demo-assurance">','<p class="demo-guide-link"><a href="/getting-started">First visit? Follow the guided path →</a></p><p class="demo-assurance">')
    return demo_html(pages.page('Try Live Demo',body,'/demo',private=True,script='demo.js?v=20270101-intelligence-1'))


def feature_directory(args):
    allowed={'q','category','status','offset'}
    if set(args)-allowed:raise ValueError('Unknown feature filter')
    q=args.get('q','');category=args.get('category','');status=args.get('status','')
    if any(len(s)>200 for s in (q,category,status)):raise ValueError('Filter too long')
    return demo_html(pages.directory(args,features=public_registry()['features'],public=True))


def feature_detail(fid):
    feature=next((f for f in public_registry()['features'] if f['id']==fid),None)
    if feature is None:return jsonify(error='Capability not found'),404
    body=pages.heading(feature['category'],feature['name'],feature['purpose'])+'<section class="container reading">'+pages.badge(feature['status'])
    if feature['route']:body+='<div class="actions"><a class="button" href="'+escape(feature['route'],quote=True)+'">Open demo workflow →</a></div>'
    elif feature['status']=='Restricted':body+='<p class="notice">This operator-only capability is not offered to public demo visitors.</p>'
    else:body+='<p class="notice">This capability is a preview. It does not execute transactions, equipment actions or AI diagnoses.</p>'
    for title,key in [('Current implementation','implementation'),('Access and limitations','frontend'),('Dependencies','dependencies'),('Verification evidence','tests')]:body+='<h2>'+title+'</h2><p>'+escape(feature[key])+'</p>'
    body+='<p>Public-demo data is temporary and fictional. General education and reported observations are not a personalised agricultural diagnosis.</p><a href="/features">Back to feature directory →</a></section>'
    return demo_html(pages.page(feature['name'],body,'/features'))


def create_app(*,origin=None,manager=None,testing=False):
    if origin is None:
        host=os.environ.get('RENDER_EXTERNAL_HOSTNAME','')
        origin=os.environ.get('NEXUS_PUBLIC_ORIGIN','') or ('https://'+host if host else '')
    parsed=urlparse(origin)
    if parsed.scheme not in (('https','http') if testing else ('https',)) or not parsed.netloc or '*' in parsed.netloc or parsed.path not in ('','/') or parsed.query or parsed.fragment or parsed.username or parsed.password:
        raise ValueError('Configure one HTTPS public origin; no wildcard host or database path is accepted')
    origin=parsed.scheme+'://'+parsed.netloc.lower();allowed_host=parsed.netloc.lower()
    app=Flask(__name__,static_folder=None);app.config.update(TESTING=testing,MAX_CONTENT_LENGTH=65536)
    demo=manager or DemoManager();app.extensions['nexus_demo']=demo
    if manager is None:atexit.register(demo.close)

    def token():
        values=request.cookies.getlist(COOKIE)
        return values[0] if len(values)==1 else ''

    def query(allowed):
        data={}
        for key,values in request.args.lists():
            if key not in allowed or len(values)!=1 or len(values[0])>200:raise ValueError('Invalid or duplicate query filter')
            data[key]=values[0]
        return data

    def number(args,key,default=None):
        if key not in args:return default
        value=args[key]
        if not value.isascii() or not value.isdigit() or len(value)>9:raise ValueError('Invalid identifier')
        return int(value)

    def data():
        if request.content_encoding not in (None,'identity'):raise request_inputs.RequestError('Compressed requests are not supported',415)
        if request.mimetype!='application/json':raise request_inputs.RequestError('Use application/json',415)
        if request.content_length is None or not 1<=request.content_length<=65536:raise request_inputs.RequestError('Use a bounded JSON request',413)
        if request.query_string:raise ValueError('Do not use query parameters for writes')
        return request_inputs.parse_object(request.get_data(cache=False))

    def csrf_for(database):
        values=request.headers.getlist('X-Nexus-CSRF')
        if len(values)!=1:raise access.AccessError('Refresh this demo before saving')
        with closing(local_accounts.connect(database)) as db,db:
            user=access.identity(db,token())
            if not hmac.compare_digest(values[0].encode(),user['csrf'].encode()):raise access.AccessError('Refresh this demo before saving')
        return values[0]

    @app.before_request
    def boundary():
        g.trace=secrets.token_hex(8)
        if request.path=='/healthz' and request.method=='GET':return None
        if request.host.lower()!=allowed_host:return jsonify(error='Unrecognised application host'),403
        if request.method not in ('GET','POST'):return jsonify(error='Method unavailable'),405
        if request.method=='POST' and request.headers.getlist('Origin')!=[origin]:return jsonify(error='Matching HTTPS Origin required'),403
        if request.method=='POST' and (request.content_length is None or not 1<=request.content_length<=65536):return jsonify(error='Use a bounded JSON request'),413
        if not (request.method=='POST' and request.path=='/api/logout'):demo.budget()

    @app.after_request
    def headers(response):
        response.headers['Content-Security-Policy']=local_gateway.CSP
        response.headers['X-Content-Type-Options']='nosniff';response.headers['Referrer-Policy']='no-referrer'
        response.headers['Permissions-Policy']='camera=(), microphone=(), geolocation=()'
        response.headers['Strict-Transport-Security']='max-age=31536000'
        response.headers['X-Robots-Tag']='noindex, nofollow';response.headers['X-NEXUS-Release']=RELEASE
        response.headers['X-NEXUS-Request-ID']=getattr(g,'trace','')
        if not request.path.startswith('/product-assets/'):response.headers['Cache-Control']='no-store'
        if response.status_code in (408,413):response.headers['Connection']='close'
        return response

    @app.errorhandler(Exception)
    def errors(error):
        if isinstance(error,access.AccessError):
            if error.status==401 and not request.path.startswith('/api/'):return redirect('/demo?workspace=intelligence' if request.path=='/livestock-intelligence' else '/demo',code=303)
            return jsonify(error=str(error)),error.status
        if isinstance(error,DemoLimit):
            response=jsonify(error=str(error));response.status_code=429;response.headers['Retry-After']='60';return response
        if isinstance(error,(InspectionConflict,resources.ResourceConflict,livestock.LivestockConflict)):return jsonify(error=str(error)),409
        if isinstance(error,request_inputs.RequestError):return jsonify(error=str(error)),error.status
        if isinstance(error,(ValueError,TypeError,OverflowError)):return jsonify(error='Check the selected fields and try again.'),400
        if isinstance(error,HTTPException):return jsonify(error='Request unavailable'),error.code
        # Do not log payloads, credentials, notes or exception text.
        app.logger.error('Demo request failed; request_id=%s',getattr(g,'trace','unknown'))
        return jsonify(error='Demo temporarily unavailable. Retry or start a fresh demonstration.'),503

    @app.route('/',defaults={'path':''},methods=['GET','POST'])
    @app.route('/<path:path>',methods=['GET','POST'])
    def route(path):
        path='/'+path
        if path=='/healthz':return jsonify(status='ok',release=RELEASE,mode='isolated-fictional-demo')
        if request.method=='GET':
            if path.startswith('/product-assets/'):
                name=path.removeprefix('/product-assets/')
                files=dict(local_gateway.FILES,**{'demo.js':'text/javascript; charset=utf-8'})
                if name not in files:return jsonify(error='Asset not found'),404
                response=Response((local_gateway.ASSETS/name).read_bytes(),content_type=files[name]);response.headers['Cache-Control']='public, max-age=300';return response
            if path in SCRIPTS:return Response((ROOT/SCRIPTS[path]).read_bytes(),content_type='text/javascript; charset=utf-8')
            if path=='/robots.txt':return Response('User-agent: *\nDisallow: /\n',content_type='text/plain')
            if path=='/':return demo_html(pages.home())
            if path in ('/demo','/signin'):
                args=query({'role','workspace'});return demo_entry(args.get('role','owner'),args.get('workspace','crop'))
            if path=='/features':return feature_directory(query({'q','category','status','offset'}))
            if path.startswith('/features/'):return feature_detail(path.removeprefix('/features/'))
            if path=='/api/features':return jsonify(public_registry())
            if path in ('/help','/help-centre'):return demo_html(pages.help_page(query({'q','category','topic','offset'})))
            if path.startswith('/farming/'):
                raw=pages.farming(path.removeprefix('/farming/'))
                return demo_html(raw) if raw else (jsonify(error='Page not found'),404)
            if path=='/account':return redirect('/app',code=303)
            public=pages.article(path.removeprefix('/'),public=True)
            if public:return demo_html(public)
        if request.method=='POST' and path=='/api/demo/start':
            payload=data()
            if set(payload)-{'role','fictional_only','workspace'} or not {'role','fictional_only'}<=set(payload) or payload.get('workspace','crop') not in ('crop','livestock','intelligence') or payload.get('fictional_only') is not True:raise ValueError('Confirm fictional-only demonstration use')
            old=token()
            if old:
                try:
                    with demo.session(old) as instance:csrf_for(instance.database)
                except access.AccessError as error:
                    if error.status!=401:raise
                    old=''
            session_token,csrf=demo.start(payload['role'],old)
            response=jsonify(started=True,csrf=csrf,next='/livestock-intelligence' if payload.get('workspace')=='intelligence' else '/livestock' if payload.get('workspace')=='livestock' else '/app',fictional=True)
            response.set_cookie(COOKIE,session_token,secure=True,httponly=True,samesite='Strict',path='/',max_age=3600)
            return response
        # This allowlist is deliberately independent of every legacy HTTP route.
        reads={'/livestock-intelligence','/api/livestock-intelligence','/livestock','/api/livestock','/app','/workspace','/field-inspections','/protected-seasons','/protected-resources','/api/session','/api/workspace','/api/field-inspections','/api/protected-seasons','/api/protected-resources'}
        writes={'/api/livestock','/api/workspace','/api/field-inspections','/api/protected-seasons','/api/protected-resources','/api/logout'}
        if (request.method=='GET' and path not in reads) or (request.method=='POST' and path not in writes):return jsonify(error='Unavailable in the public demonstration'),404
        with demo.session(token(),rate=path!='/api/logout') as instance:
            database=instance.database
            if request.method=='GET':
                if path in PRIVATE_PAGES:
                    workflows.read(database,token());return demo_html(pages.legacy_workspace((ROOT/PRIVATE_PAGES[path]).read_bytes(),path))
                if path in ('/app','/protected-resources','/livestock','/livestock-intelligence'):
                    workflows.read(database,token())
                    return demo_html(pages.app(demo_role=instance.role) if path=='/app' else pages.livestock_workspace() if path=='/livestock' else pages.livestock_intelligence_workspace() if path=='/livestock-intelligence' else pages.resource_workspace())
                if path=='/api/livestock-intelligence':
                    args=query({'farm_id','source','offset','animal_id','snapshots'})
                    if args.get('snapshots','false') not in ('true','false'):raise ValueError('Invalid snapshot mode')
                    return jsonify(livestock.read(database,token(),number(args,'farm_id'),source=args.get('source','actual'),offset=number(args,'offset',0),include_intelligence=True,animal_id=number(args,'animal_id'),include_snapshots=args.get('snapshots','false')=='true'))
                if path=='/api/livestock':
                    args=query({'farm_id','source','offset'})
                    return jsonify(livestock.read(database,token(),number(args,'farm_id'),source=args.get('source','actual'),offset=number(args,'offset',0)))
                if path=='/api/protected-resources':
                    args=query({'farm_id','field_id','source','kind','history','offset'})
                    if args.get('history','false') not in ('true','false'):raise ValueError('Invalid history')
                    return jsonify(resources.read(database,token(),number(args,'farm_id'),field_id=number(args,'field_id'),source=args.get('source','actual'),kind=args.get('kind',''),history=args.get('history','false')=='true',offset=number(args,'offset',0)))
                args=query({'farm_id','observation_id'} if path=='/api/field-inspections' else {'farm_id'});farm=number(args,'farm_id')
                if path=='/api/field-inspections':return jsonify(workflows.read_inspections(database,token(),farm,number(args,'observation_id')))
                if path=='/api/protected-seasons':return jsonify(workflows.read_seasons(database,token(),farm))
                return jsonify((access.read if path=='/api/session' else workflows.read)(database,token(),farm))
            payload=data();csrf=csrf_for(database)
            if path=='/api/logout':
                access.logout(database,token(),csrf);demo.retire(token())
                response=jsonify(signed_out=True);response.delete_cookie(COOKIE,path='/',secure=True,httponly=True,samesite='Strict');return response
            demo.check_write_quota(instance)
            if path=='/api/livestock':return jsonify(livestock.save(database,token(),csrf,payload))
            if path=='/api/protected-resources':return jsonify(resources.save(database,token(),csrf,payload))
            if path=='/api/field-inspections':
                if payload.get('operation','inspection')!='inspection':raise ValueError('Inspection operation required')
                payload['operation']='inspection'
            if path=='/api/protected-seasons' and payload.get('operation') not in ('season','season_context'):raise ValueError('Season operation required')
            return jsonify(workflows.change(database,token(),csrf,payload))
    return app

