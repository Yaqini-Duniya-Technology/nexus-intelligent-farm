"""Bounded, farm-authorised livestock records. No diagnosis or farm action."""
import hashlib
import hmac
import json
import re
import sqlite3
from contextlib import closing
from datetime import date, datetime, timezone
from nexus.farm_app import local_accounts, scoped_access as access
from nexus.farm_app.account_admin import event
from nexus.farm_app import livestock_intelligence as intelligence

SPECIES=('cattle','goat','sheep','poultry','pig','rabbit','fish')
CATEGORIES=('general','feeding','water','health','housing','breeding','production')
LIMIT=100

class LivestockConflict(ValueError):pass

def exists(db):
    return bool(db.execute("SELECT 1 FROM sqlite_master WHERE name='nexus_livestock_groups' AND type='table'").fetchone())

def initialize(db):
    # Additive module schema, following the resource ledger convention. The
    # caller owns the permission/write/audit transaction; never executescript.
    statements=[
      "CREATE TABLE IF NOT EXISTS nexus_livestock_groups (id INTEGER PRIMARY KEY, farm_id INTEGER NOT NULL REFERENCES farms(id), source TEXT NOT NULL CHECK(source IN ('actual','test')), name TEXT NOT NULL COLLATE NOCASE, species TEXT NOT NULL, group_type TEXT NOT NULL, created_at TEXT NOT NULL, actor_id INTEGER NOT NULL REFERENCES nexus_accounts(id), UNIQUE(farm_id,source,name))",
      "CREATE TABLE IF NOT EXISTS nexus_livestock_animals (id INTEGER PRIMARY KEY, farm_id INTEGER NOT NULL REFERENCES farms(id), source TEXT NOT NULL CHECK(source IN ('actual','test')), identifier TEXT NOT NULL COLLATE NOCASE, name TEXT NOT NULL, species TEXT NOT NULL, breed TEXT NOT NULL, sex TEXT NOT NULL, born_on TEXT, group_id INTEGER REFERENCES nexus_livestock_groups(id), created_at TEXT NOT NULL, actor_id INTEGER NOT NULL REFERENCES nexus_accounts(id), UNIQUE(farm_id,source,identifier))",
      "CREATE TABLE IF NOT EXISTS nexus_livestock_care (id INTEGER PRIMARY KEY, farm_id INTEGER NOT NULL REFERENCES farms(id), source TEXT NOT NULL CHECK(source IN ('actual','test')), target_kind TEXT NOT NULL CHECK(target_kind IN ('animal','group')), target_id INTEGER NOT NULL, category TEXT NOT NULL, observed_at TEXT NOT NULL, note TEXT NOT NULL, created_at TEXT NOT NULL, actor_id INTEGER NOT NULL REFERENCES nexus_accounts(id))",
      "CREATE TABLE IF NOT EXISTS nexus_livestock_receipts (farm_id INTEGER NOT NULL REFERENCES farms(id), actor_id INTEGER NOT NULL REFERENCES nexus_accounts(id), request_id TEXT NOT NULL, digest TEXT NOT NULL, kind TEXT NOT NULL, record_id INTEGER NOT NULL, PRIMARY KEY(farm_id,actor_id,request_id))",
      "CREATE INDEX IF NOT EXISTS nexus_livestock_care_farm ON nexus_livestock_care(farm_id,source,id)",
    ]
    statements.append("CREATE TABLE IF NOT EXISTS nexus_livestock_history (id INTEGER PRIMARY KEY, farm_id INTEGER NOT NULL REFERENCES farms(id), source TEXT NOT NULL CHECK(source IN ('actual','test')), animal_id INTEGER NOT NULL REFERENCES nexus_livestock_animals(id), revision INTEGER NOT NULL, kind TEXT NOT NULL CHECK(kind IN ('correction','movement')), changes TEXT NOT NULL, previous TEXT NOT NULL, reason TEXT NOT NULL, created_at TEXT NOT NULL, actor_id INTEGER NOT NULL REFERENCES nexus_accounts(id), UNIQUE(animal_id,revision))")
    statements.append("CREATE INDEX IF NOT EXISTS nexus_livestock_history_farm ON nexus_livestock_history(farm_id,source,animal_id,id)")
    for table in ('groups','animals','care','receipts','history'):
        for operation in ('UPDATE','DELETE'):
            statements.append(f"CREATE TRIGGER IF NOT EXISTS nexus_livestock_{table}_no_{operation.lower()} BEFORE {operation} ON nexus_livestock_{table} BEGIN SELECT RAISE(ABORT,'Livestock history is append-only'); END")
    for sql in statements:db.execute(sql)
    intelligence.initialize(db)

def positive(value):
    if type(value) is not int or value<1:raise ValueError('Choose a valid record')
    return value

def text(value,label,limit,required=True):
    if not isinstance(value,str) or len(value)>limit or (required and not value.strip()) or any(ord(c)<32 and c not in '\n\t' for c in value):
        raise ValueError(f'{label}: enter {1 if required else 0}–{limit} characters')
    return value.strip()

def target(db,farm,source,kind,record):
    if kind not in ('animal','group'):raise ValueError('Choose an animal or group')
    table='animals' if kind=='animal' else 'groups'
    row=db.execute('SELECT * FROM nexus_livestock_'+table+' WHERE id=? AND farm_id=? AND source=?',(positive(record),farm,source)).fetchone()
    if row is None:raise access.AccessError('Choose an accessible record with the same source')
    return row

def has_history(db):
    return bool(db.execute("SELECT 1 FROM sqlite_master WHERE name='nexus_livestock_history' AND type='table'").fetchone())

def current_animal(db,animal):
    result=dict(animal);result['revision']=0
    if has_history(db):
        for entry in db.execute('SELECT revision,changes FROM nexus_livestock_history WHERE animal_id=? AND farm_id=? AND source=? ORDER BY revision',(animal['id'],animal['farm_id'],animal['source'])):
            result.update(json.loads(entry['changes']));result['revision']=entry['revision']
    return result

def birth_date(value,now):
    if value is not None:
        if not isinstance(value,str) or len(value)!=10:raise ValueError('Birth date must be YYYY-MM-DD')
        if date.fromisoformat(value)>now.date():raise ValueError('Birth date cannot be in the future')
    return value

def read(database,token,farm_id=None,*,source='actual',offset=0,include_intelligence=False,animal_id=None,include_snapshots=False):
    if source not in ('actual','test') or type(offset) is not int or not 0<=offset<=1_000_000:raise ValueError('Invalid livestock filters')
    if type(include_intelligence) is not bool or type(include_snapshots) is not bool:raise ValueError('Invalid intelligence mode')
    if animal_id is not None:
        positive(animal_id)
        if farm_id is None:raise ValueError('Choose a farm first')
    with closing(local_accounts.connect(database)) as db,db:
        db.execute('BEGIN')
        user=access.identity(db,token)
        farms=[dict(r) for r in db.execute('SELECT f.id,f.name,m.role FROM farms f JOIN nexus_farm_memberships m ON m.farm_id=f.id WHERE m.account_id=? ORDER BY f.id',(user['account_id'],))]
        result=dict(farms=farms,csrf=user['csrf'],can_write=False,farm_id=farm_id,source=source,species=SPECIES,categories=CATEGORIES,groups=[],animals=[],care=[],history=[],totals={},offset=offset,limit=LIMIT,has_next=False)
        if farm_id is None:return result
        positive(farm_id);role=access.require_farm(db,user['account_id'],farm_id);result['can_write']=role in ('owner','editor')
        if not exists(db):return result
        for kind in ('groups','animals','care','history'):
            table='nexus_livestock_'+kind
            if kind=='history' and not has_history(db):continue
            total=db.execute('SELECT count(*) FROM '+table+' WHERE farm_id=? AND source=?',(farm_id,source)).fetchone()[0]
            result['totals'][kind]=total;result['has_next']|=offset+LIMIT<total
            rows=[dict(r) for r in db.execute('SELECT * FROM '+table+' WHERE farm_id=? AND source=? ORDER BY id DESC LIMIT ? OFFSET ?',(farm_id,source,LIMIT,offset))]
            # Identity columns stay server-side; these are not public profiles.
            for row in rows:
                if kind=='animals':row.update(current_animal(db,row))
                if kind=='history':
                    row['changes']=json.loads(row['changes']);row['previous']=json.loads(row['previous'])
                row.pop('actor_id',None)
            result[kind]=rows
        if include_intelligence:result['intelligence']=intelligence.analyse(db,farm_id,source,animal_id,offset=offset,include_snapshots=include_snapshots)
        return result

def save(database,token,csrf,data):
    if not isinstance(data,dict):raise ValueError('Expected a livestock record')
    allowed={'farm_id','source','kind','request_id','values'}
    if set(data)!=allowed or data.get('kind') not in ('group','animal','care','correction','movement')+intelligence.KINDS or data.get('source') not in ('actual','test') or not isinstance(data.get('values'),dict):raise ValueError('Invalid livestock record fields')
    request_id=data['request_id']
    if not isinstance(request_id,str) or not re.fullmatch(r'[a-zA-Z0-9-]{16,64}',request_id):raise ValueError('A stable save identifier is required')
    digest=hashlib.sha256(json.dumps(data,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
    with closing(local_accounts.connect(database)) as db,db:
        db.execute('BEGIN IMMEDIATE');user=access.identity(db,token)
        if not isinstance(csrf,str) or not hmac.compare_digest(csrf.encode(),user['csrf'].encode()):raise access.AccessError('Refresh before saving')
        farm=positive(data['farm_id']);access.require_farm(db,user['account_id'],farm,write=True)
        initialize(db)
        receipt=db.execute('SELECT * FROM nexus_livestock_receipts WHERE farm_id=? AND actor_id=? AND request_id=?',(farm,user['account_id'],request_id)).fetchone()
        if receipt:
            if receipt['digest']!=digest:raise LivestockConflict('This save identifier already belongs to different content. Refresh and review.')
            return dict(id=receipt['record_id'],kind=receipt['kind'],reused=True)
        source=data['source'];kind=data['kind'];v=data['values'];now=datetime.now(timezone.utc);created=now.isoformat()
        table={'animal':'animals','group':'groups','care':'care','correction':'history','movement':'history',**{k:'entries' for k in intelligence.KINDS}}[kind]
        if db.execute('SELECT count(*) FROM nexus_livestock_'+table+' WHERE farm_id=? AND source=?',(farm,source)).fetchone()[0]>=1000:raise ValueError('This pilot supports up to 1,000 records of each type per farm and source')
        row=dict(farm_id=farm,source=source,created_at=created,actor_id=user['account_id'])
        if kind in ('animal','group'):
            if v.get('species') not in SPECIES:raise ValueError('Choose a supported species')
            row['species']=v['species']
        if kind in intelligence.KINDS:
            row.update(intelligence.prepare(db,farm,source,kind,v,now))
        elif kind=='group':
            if set(v)!={'name','species','group_type'}:raise ValueError('Invalid group fields')
            expected='flock' if v['species']=='poultry' else 'batch' if v['species']=='fish' else 'herd'
            if v['group_type']!=expected:raise ValueError('Use flock for poultry, batch for fish or herd for other species')
            row.update(name=text(v['name'],'Group name',120),group_type=expected)
        elif kind=='animal':
            if set(v)!={'identifier','name','species','breed','sex','born_on','group_id'}:raise ValueError('Invalid animal fields')
            if v['sex'] not in ('female','male','unknown'):raise ValueError('Choose a recorded sex or unknown')
            born=v['born_on']
            if born is not None:
                if not isinstance(born,str) or len(born)!=10:raise ValueError('Birth date must be YYYY-MM-DD')
                if date.fromisoformat(born)>now.date():raise ValueError('Birth date cannot be in the future')
            gid=v['group_id']
            if gid is not None:
                group=target(db,farm,source,'group',gid)
                if group['species']!=v['species']:raise ValueError('Animal and group species must match')
            row.update(identifier=text(v['identifier'],'Identification',100),name=text(v['name'],'Animal name',120,False),breed=text(v['breed'],'Breed',120,False),sex=v['sex'],born_on=born,group_id=gid)
        elif kind in ('correction','movement'):
            expected={'animal_id','expected_revision','reason','changes'} if kind=='correction' else {'animal_id','expected_revision','reason','group_id'}
            if set(v)!=expected:raise ValueError('Invalid history fields')
            animal=current_animal(db,target(db,farm,source,'animal',v['animal_id']))
            if type(v['expected_revision']) is not int or v['expected_revision']<0:raise ValueError('Refresh the animal revision')
            if v['expected_revision']!=animal['revision']:raise LivestockConflict('Animal history changed. Refresh and review before saving again.')
            if kind=='correction':
                changes=v['changes']
                if not isinstance(changes,dict) or not changes or not set(changes)<={'name','breed','sex','born_on'}:raise ValueError('Only animal name, breed, sex and birth date can be corrected')
                changes=dict(changes)
                for field in ('name','breed'):
                    if field in changes:changes[field]=text(changes[field],field,120,False)
                if 'sex' in changes and changes['sex'] not in ('female','male','unknown'):raise ValueError('Choose a recorded sex or unknown')
                if 'born_on' in changes:birth_date(changes['born_on'],now)
            else:
                gid=v['group_id']
                if gid is not None:
                    group=target(db,farm,source,'group',gid)
                    if group['species']!=animal['species']:raise ValueError('Animal and group species must match')
                changes={'group_id':gid}
            if all(animal[k]==value for k,value in changes.items()):raise ValueError('No change to save')
            row.update(animal_id=animal['id'],revision=animal['revision']+1,kind=kind,changes=json.dumps(changes,sort_keys=True),previous=json.dumps({k:animal[k] for k in changes},sort_keys=True),reason=text(v['reason'],'Reason',1000))
        else:
            if set(v)!={'target_kind','target_id','category','observed_at','note'}:raise ValueError('Invalid care fields')
            target(db,farm,source,v['target_kind'],v['target_id'])
            if v['category'] not in CATEGORIES:raise ValueError('Choose a care category')
            observed=v['observed_at']
            if observed is None:observed=created
            if not isinstance(observed,str) or len(observed)>40:raise ValueError('Enter a dated observation with timezone')
            dt=datetime.fromisoformat(observed.replace('Z','+00:00'))
            if dt.tzinfo is None or dt>now:raise ValueError('Observation needs a timezone and cannot be in the future')
            row.update(target_kind=v['target_kind'],target_id=v['target_id'],category=v['category'],observed_at=dt.astimezone(timezone.utc).isoformat(),note=text(v['note'],'Observation',3000))
        columns=','.join(row);marks=','.join('?' for _ in row)
        try:rid=db.execute('INSERT INTO nexus_livestock_'+table+' ('+columns+') VALUES ('+marks+')',tuple(row.values())).lastrowid
        except sqlite3.IntegrityError:raise LivestockConflict('That identification or group name already exists in this farm and source. Check the saved records.') from None
        db.execute('INSERT INTO nexus_livestock_receipts VALUES (?,?,?,?,?,?)',(farm,user['account_id'],request_id,digest,kind,rid))
        event(db,'livestock_'+kind+'_create',actor=user['account_id'],farm=farm,summary='Livestock '+kind+' record saved')
        return dict(id=rid,kind=kind,reused=False)
