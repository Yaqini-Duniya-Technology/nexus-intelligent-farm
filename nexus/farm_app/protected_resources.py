"""Farm-authorised integration of twelve existing resource workflows.

No legacy route delegation, external messages, payment or equipment actions.
Reads are scoped in SQL. Permissions, mutations and audit share a transaction.
"""
import hmac
from contextlib import closing
from nexus.farm_app import local_accounts, scoped_access as access
from nexus.farm_app import farm_resources as resources
from nexus.farm_app.account_admin import event
from nexus.farm_app.operations_common import positive
from nexus.farm_app.workspace_access import BoundStore

KINDS=('supply','movement','reservation','equipment','maintenance','labor',
       'budget','budget_line','contact','visit','risk','milestone')
REFERENCE_KINDS={f['ref'] for k in KINDS for f in resources.SPECS[k]['fields'] if f['type']=='reference'}
LIMIT=100


class ResourceConflict(ValueError):
    pass


def tables_exist(db):
    return bool(db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='resource_entries'").fetchone())


def read(database,token,farm_id=None,*,field_id=None,source='actual',kind='',history=False,offset=0):
    if source not in ('actual','test') or (kind and kind not in KINDS):
        raise ValueError('Choose a supported source and resource type')
    if type(history) is not bool or type(offset) is not int or not 0<=offset<=1_000_000:
        raise ValueError('Invalid resource history or page selection')
    if field_id is not None:positive(field_id,'field ID')
    with closing(local_accounts.connect(database)) as db,db:
        db.execute('BEGIN')
        user=access.identity(db,token)
        farms=[dict(r) for r in db.execute('SELECT f.id,f.name,m.role FROM farms f JOIN nexus_farm_memberships m ON m.farm_id=f.id WHERE m.account_id=? ORDER BY f.id',(user['account_id'],))]
        result={'username':user['username'],'csrf':user['csrf'],'farms':farms,'fields':[],
                'can_write':False,'entries':[],'references':[],'balances':[],
                'specs':{k:resources.SPECS[k] for k in KINDS},'farm_id':farm_id,
                'source':source,'kind':kind,'field_id':field_id,'history':history,
                'page':{'total':0,'offset':offset,'limit':LIMIT,'has_next':False},
                'limits':['Twelve core resource workflows are enabled; logistics and market integrations remain separate.',
                          'Balances describe saved records, not independently verified physical stock.',
                          'A reservation does not issue stock. No purchase, payment, message or equipment action is executed.',
                          'Actual and test records are kept separate. Other existing resource modules remain preserved.']}
        if farm_id is None:
            if field_id is not None:raise ValueError('Choose a farm before a field')
            return result
        positive(farm_id,'farm ID')
        role=access.require_farm(db,user['account_id'],farm_id)
        result['can_write']=role in ('owner','editor')
        result['fields']=[dict(r) for r in db.execute('SELECT id,name,crop FROM fields WHERE farm_id=? ORDER BY id',(farm_id,))]
        if field_id is not None and field_id not in {f['id'] for f in result['fields']}:
            raise access.AccessError()
        entries,current=resources.load(db,farm_id=farm_id) if tables_exist(db) else ([],{})
        # Validate all ledger dependencies in this farm before computing stock.
        totals=resources.validate_links(current)
        visible=lambda r:r['kind'] in KINDS and r['payload']['source']==source and (field_id is None or r['field_id']==field_id)
        rows=[r for r in (entries if history else current.values()) if visible(r) and (not kind or r['kind']==kind)]
        rows.sort(key=lambda r:r['id'],reverse=True)
        # Every reference includes its field and source, checked again on writes.
        result['references']=[r for r in current.values() if visible(r) and r['kind'] in REFERENCE_KINDS]
        result['balances']=[r for r in totals['supplies'] if r['source']==source and (field_id is None or r['field_id']==field_id)]
        result['entries']=[dict(r,is_current=current[r['record_id']]['id']==r['id']) for r in rows[offset:offset+LIMIT]]
        result['page'].update(total=len(rows),has_next=offset+LIMIT<len(rows))
        return result


def save(database,token,csrf,data):
    if not isinstance(data,dict):raise ValueError('Expected a resource object')
    allowed={'farm_id','field_id','kind','source','reason','values','record_id','base_id'}
    if set(data)-allowed:raise ValueError('Unknown resource fields')
    if data.get('kind') not in KINDS:raise ValueError('This resource workflow is not enabled')
    if not isinstance(data.get('values'),dict):raise ValueError('Expected resource values')
    spec=resources.SPECS[data['kind']]
    if set(data['values'])-{f['key'] for f in spec['fields']}:raise ValueError('Unknown resource value fields')
    with closing(local_accounts.connect(database)) as db,db:
        db.execute('BEGIN IMMEDIATE')
        user=access.identity(db,token)
        if not isinstance(csrf,str) or not hmac.compare_digest(csrf.encode(),user['csrf'].encode()):
            raise access.AccessError('Refresh before saving')
        farm_id=positive(data.get('farm_id'),'farm ID')
        access.require_farm(db,user['account_id'],farm_id,write=True)
        fid=positive(data.get('field_id'),'field ID')
        if not db.execute('SELECT 1 FROM fields WHERE id=? AND farm_id=?',(fid,farm_id)).fetchone():
            raise access.AccessError()
        bound=BoundStore(db,database)
        resources.initialize(bound)
        existing,current=resources.load(db,farm_id=farm_id)
        # Explicitly reject foreign roots/references before entering the service.
        if data.get('record_id') is not None:
            if positive(data['record_id'],'record ID') not in current:raise access.AccessError()
            positive(data.get('base_id'),'base entry ID')
        for field in spec['fields']:
            if field['type']=='reference':
                rid=positive(data['values'].get(field['key']),'resource reference')
                target=current.get(rid)
                if target is None or target['kind']!=field['ref'] or target['field_id']!=fid or target['payload']['source']!=data.get('source'):
                    raise access.AccessError('Choose an accessible reference with the same field and source')
        # Reporter is derived from the authenticated account, not a supplied role.
        payload=dict(data,reporter=user['username'])
        try:result=resources.save(bound,payload,farm_id=farm_id)
        except ValueError as error:
            if str(error)=='Record changed; refresh before saving a correction':
                raise ResourceConflict('This record changed. Refresh before correcting it.') from None
            raise
        if not result['reused']:
            event(db,'workspace_resource_'+data['kind'],actor=user['account_id'],affected=user['account_id'],farm=farm_id,summary='Protected resource record saved: '+data['kind'])
        return result
