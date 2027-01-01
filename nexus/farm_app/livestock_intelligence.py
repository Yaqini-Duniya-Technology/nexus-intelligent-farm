"""Versioned descriptive farm-state engine. No diagnosis, prediction or automation.

All callers must hold the livestock service's authenticated farm transaction.
"""
import hashlib
import json
import math
from datetime import date, datetime, timezone

VERSION='livestock-evidence-rules-v1'
KINDS=('weight','care_plan','care_complete','production','intelligence_review')
PRODUCTS={'milk':('litres',('cattle','goat','sheep')), 'eggs':('count',('poultry',)), 'liveweight_output':('kg',('cattle','goat','sheep','poultry','pig','rabbit','fish'))}


def exists(db):
    return bool(db.execute("SELECT 1 FROM sqlite_master WHERE name='nexus_livestock_entries' AND type='table'").fetchone())


def initialize(db):
    db.execute("CREATE TABLE IF NOT EXISTS nexus_livestock_entries (id INTEGER PRIMARY KEY, farm_id INTEGER NOT NULL REFERENCES farms(id), source TEXT NOT NULL CHECK(source IN ('actual','test')), animal_id INTEGER NOT NULL REFERENCES nexus_livestock_animals(id), kind TEXT NOT NULL CHECK(kind IN ('weight','care_plan','care_complete','production','intelligence_review')), values_json TEXT NOT NULL, occurred_at TEXT NOT NULL, plan_id INTEGER REFERENCES nexus_livestock_entries(id), created_at TEXT NOT NULL, actor_id INTEGER NOT NULL REFERENCES nexus_accounts(id))")
    db.execute('CREATE INDEX IF NOT EXISTS nexus_livestock_entries_scope ON nexus_livestock_entries(farm_id,source,animal_id,id)')
    db.execute("CREATE UNIQUE INDEX IF NOT EXISTS nexus_livestock_once_completed ON nexus_livestock_entries(plan_id) WHERE kind='care_complete'")
    for op in ('UPDATE','DELETE'):
        db.execute(f"CREATE TRIGGER IF NOT EXISTS nexus_livestock_entries_no_{op.lower()} BEFORE {op} ON nexus_livestock_entries BEGIN SELECT RAISE(ABORT,'Livestock evidence is append-only'); END")


def number(value,maximum,*,integer=False):
    if type(value) not in (int,float) or not 0<value<=maximum or not math.isfinite(value) or (integer and int(value)!=value):
        raise ValueError('Enter a finite positive quantity within the pilot limit')
    return int(value) if integer else float(value)


def day(value,*,future=False,now=None):
    if not isinstance(value,str) or len(value)!=10:raise ValueError('Use a YYYY-MM-DD date')
    parsed=date.fromisoformat(value)
    if parsed.isoformat()!=value:raise ValueError('Use a YYYY-MM-DD date')
    today=(now or datetime.now(timezone.utc)).date()
    if not future and parsed>today:raise ValueError('A recorded observation cannot be in the future')
    if future and abs((parsed-today).days)>3650:raise ValueError('Care date must be within ten years of today')
    return value


def stamp(value,now):
    if not isinstance(value,str) or len(value)>40:raise ValueError('Enter observation time with timezone')
    value=datetime.fromisoformat(value.replace('Z','+00:00'))
    if value.tzinfo is None or value>now:raise ValueError('Observation time needs a timezone and cannot be in the future')
    return value.astimezone(timezone.utc).isoformat()


def rows(db,farm,source):
    if not exists(db):return []
    result=[]
    for record in db.execute('SELECT * FROM nexus_livestock_entries WHERE farm_id=? AND source=? ORDER BY id',(farm,source)):
        entry=dict(record);entry['values']=json.loads(entry.pop('values_json'));entry.pop('actor_id',None);result.append(entry)
    return result


def prepare(db,farm,source,kind,values,now):
    from nexus.farm_app import protected_livestock as L
    common={'animal_id','note'}
    keys={
        'weight':common|{'kg','method','observed_at'},
        'care_plan':common|{'title','due_on'},
        'care_complete':common|{'plan_id'},
        'production':common|{'product','quantity','unit','observed_on'},
        'intelligence_review':common|{'decision','snapshot_id'},
    }
    if set(values)!=keys[kind]:raise ValueError('Invalid evidence fields')
    v=dict(values);animal=L.current_animal(db,L.target(db,farm,source,'animal',v.pop('animal_id')))
    v['note']=L.text(v['note'],'Evidence note',1000,kind in ('care_complete','intelligence_review'))
    occurred=now.isoformat();plan_id=None
    if kind=='weight':
        v['kg']=number(v['kg'],10000)
        if v['method'] not in ('scale','estimate'):raise ValueError('Choose scale or estimate')
        v['observed_at']=stamp(v['observed_at'],now);occurred=v['observed_at']
        for entry in rows(db,farm,source):
            if entry['animal_id']==animal['id'] and entry['kind']=='weight' and entry['occurred_at']==occurred:
                raise L.LivestockConflict('A weight at this instant already exists. Inspect the recorded evidence.')
    elif kind=='care_plan':
        v['title']=L.text(v['title'],'Care plan title',160);v['due_on']=day(v['due_on'],future=True,now=now)
    elif kind=='care_complete':
        plan_id=L.positive(v['plan_id'])
        plan=db.execute("SELECT * FROM nexus_livestock_entries WHERE id=? AND farm_id=? AND source=? AND animal_id=? AND kind='care_plan'",(plan_id,farm,source,animal['id'])).fetchone()
        if plan is None:raise L.access.AccessError('Choose an accessible plan for this animal and source')
        if db.execute("SELECT 1 FROM nexus_livestock_entries WHERE plan_id=? AND kind='care_complete'",(plan_id,)).fetchone():raise L.LivestockConflict('That plan already has a reported completion')
    elif kind=='production':
        if v['product'] not in PRODUCTS:raise ValueError('Choose a supported production record')
        unit,species=PRODUCTS[v['product']]
        if v['unit']!=unit or animal['species'] not in species:raise ValueError('Product, species and unit must match')
        v['quantity']=number(v['quantity'],1000000,integer=unit=='count');v['observed_on']=day(v['observed_on'],now=now)
        occurred=v['observed_on']+'T00:00:00+00:00'
        for entry in rows(db,farm,source):
            if entry['animal_id']==animal['id'] and entry['kind']=='production' and entry['values']['product']==v['product'] and entry['values']['observed_on']==v['observed_on']:
                raise L.LivestockConflict('A daily total for this animal and product already exists')
    else:
        if v['decision'] not in ('acknowledged','follow_up','disagreed'):raise ValueError('Choose a review outcome')
        profile=analyse(db,farm,source,animal['id'],now=now)['profile']
        if not isinstance(v['snapshot_id'],str) or v['snapshot_id']!=profile['snapshot_id']:raise L.LivestockConflict('Evidence changed. Refresh and review the current snapshot before saving.')
        v['snapshot']=profile
    return dict(animal_id=animal['id'],kind=kind,values_json=json.dumps(v,sort_keys=True,allow_nan=False),occurred_at=occurred,plan_id=plan_id)


def analyse(db,farm,source,animal_id=None,*,offset=0,now=None,include_snapshots=False):
    from nexus.farm_app import protected_livestock as L
    now=now or datetime.now(timezone.utc);today=now.date().isoformat()
    animals=[L.current_animal(db,r) for r in db.execute('SELECT * FROM nexus_livestock_animals WHERE farm_id=? AND source=? ORDER BY id',(farm,source))]
    groups=[dict(r) for r in db.execute('SELECT * FROM nexus_livestock_groups WHERE farm_id=? AND source=? ORDER BY id',(farm,source))]
    entries=rows(db,farm,source)
    production={key:dict(quantity=0,unit=unit,records=0) for key,(unit,_) in PRODUCTS.items()}
    for entry in entries:
        if entry['kind']=='production':
            total=production[entry['values']['product']];total['quantity']+=entry['values']['quantity'];total['records']+=1
    for total in production.values():total['quantity']=round(total['quantity'],6)
    completed={e['plan_id'] for e in entries if e['kind']=='care_complete'}
    open_plans=[e for e in entries if e['kind']=='care_plan' and e['id'] not in completed]
    summary=dict(registered_animals=len(animals),registered_groups=len(groups),by_species={s:sum(a['species']==s for a in animals) for s in L.SPECIES},groups=[dict(id=g['id'],name=g['name'],species=g['species'],registered_members=sum(a['group_id']==g['id'] for a in animals)) for g in groups],production=production,open_plans=len(open_plans),overdue_plans=sum(e['values']['due_on']<today for e in open_plans))
    result=dict(engine_version=VERSION,generated_at=now.isoformat(),as_of_date=today,provenance='Farmer-reported records, not live sensor data',summary=summary,directory=[dict(id=a['id'],identifier=a['identifier'],name=a['name'],species=a['species']) for a in animals],profile=None,entries=[],entries_total=0,timeline=[],timeline_total=0,has_next=False,offset=offset,limit=100)
    if animal_id is None:return result
    animal=next((a for a in animals if a['id']==animal_id),None)
    if animal is None:raise L.access.AccessError('Choose an accessible animal with the same source')
    relevant=[e for e in entries if e['animal_id']==animal_id]
    weights=sorted([e for e in relevant if e['kind']=='weight'],key=lambda e:(e['occurred_at'],e['id']))
    measured=[e for e in weights if e['values']['method']=='scale']
    trend=dict(status='insufficient_evidence',sample_count=len(measured),estimated_count=len(weights)-len(measured),kg_per_day=None,span_days=None,evidence=[],formula='(last scale weight − first scale weight) / elapsed days',limitations='Descriptive endpoint average only. Estimates excluded. No breed/age benchmark, health interpretation or forecast.')
    if len(measured)>=2:
        first,last=measured[0],measured[-1];span=(datetime.fromisoformat(last['occurred_at'])-datetime.fromisoformat(first['occurred_at'])).total_seconds()/86400
        if span>=1:
            trend.update(status='descriptive',kg_per_day=round((last['values']['kg']-first['values']['kg'])/span,6),span_days=round(span,6),evidence=[dict(kind='weight',id=first['id']),dict(kind='weight',id=last['id'])])
    quality=[]
    if not animal['breed']:quality.append('Breed is not recorded; optional context is missing.')
    if not animal['born_on']:quality.append('Birth date is unknown; age-based comparison is unavailable.')
    if animal['sex']=='unknown':quality.append('Recorded sex is unknown.')
    if animal['born_on'] and any(e['occurred_at'][:10]<animal['born_on'] for e in weights):quality.append('A weight date precedes the recorded birth date; check both records.')
    if len(measured)<2:quality.append('Fewer than two scale weights; a measured growth trend may be unavailable.')
    signals=[]
    for plan in open_plans:
        if plan['animal_id']!=animal_id:continue
        if plan['values']['due_on']<=today:
            overdue=plan['values']['due_on']<today
            signals.append(dict(rule_id='care-overdue-v1' if overdue else 'care-due-today-v1',explanation='A farmer-defined care date has passed without reported completion.' if overdue else 'A farmer-defined care plan is due today.',evidence=[dict(kind='care_plan',id=plan['id'])],next_step='Review the saved plan and actual care status. No work or notification has been executed.'))
    if len(measured)>=2 and measured[-1]['values']['kg']<measured[-2]['values']['kg']:
        signals.append(dict(rule_id='recorded-weight-decrease-v1',explanation='The latest scale reading is lower than the previous scale reading. This may reflect measurement conditions or an actual change; cause is unknown.',evidence=[dict(kind='weight',id=e['id']) for e in measured[-2:]],next_step='Check identification, scale, timing and recorded values; seek qualified assessment if concerned. This is not a diagnosis.'))
    if not measured:signals.append(dict(rule_id='scale-evidence-gap-v1',explanation='No scale weight is stored for this animal.',evidence=[],next_step='Record a measurement when practical; do not substitute an estimate as a measured value.'))
    care=[dict(r) for r in db.execute('SELECT * FROM nexus_livestock_care WHERE farm_id=? AND source=? AND target_kind=\'animal\' AND target_id=? ORDER BY id',(farm,source,animal_id))]
    history=[dict(r) for r in db.execute('SELECT * FROM nexus_livestock_history WHERE farm_id=? AND source=? AND animal_id=? ORDER BY id',(farm,source,animal_id))] if L.has_history(db) else []
    evidence=[dict(kind=e['kind'],id=e['id']) for e in relevant if e['kind']!='intelligence_review']+[dict(kind='care',id=e['id']) for e in care]+[dict(kind='history',id=e['id']) for e in history]
    safe_animal={k:v for k,v in animal.items() if k!='actor_id'}
    plans=[dict(id=e['id'],title=e['values']['title'],due_on=e['values']['due_on'],completed=e['id'] in completed) for e in relevant if e['kind']=='care_plan']
    trend['points']=[dict(id=e['id'],at=e['occurred_at'],kg=e['values']['kg']) for e in measured]
    profile=dict(plans=plans,animal=safe_animal,engine_version=VERSION,as_of_date=today,trend=trend,quality=quality,signals=signals,evidence=evidence,limitations='Reported evidence and transparent rules only; no validated predictive model or diagnosis.')
    profile['snapshot_id']=hashlib.sha256(json.dumps(profile,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    timeline=[dict(kind='registration',id=animal_id,at=animal['created_at'],details='Original animal registration')]
    timeline += [dict(kind='care',id=e['id'],at=e['observed_at'],details=e['note']) for e in care]
    timeline += [dict(kind=e['kind'],id=e['id'],at=e['created_at'],details=dict(changes=json.loads(e['changes']),previous=json.loads(e['previous']),reason=e['reason'])) for e in history]
    timeline += [dict(kind=e['kind'],id=e['id'],at=e['occurred_at'],details={k:v for k,v in e['values'].items() if k!='snapshot'}) for e in relevant]
    timeline.sort(key=lambda e:(e['at'],e['kind'],e['id']),reverse=True)
    newest=sorted(relevant,key=lambda e:e['id'],reverse=True)
    if not include_snapshots:
        newest=[dict(e,values={k:v for k,v in e['values'].items() if k!='snapshot'}) for e in newest]
    result.update(profile=profile,entries=newest[offset:offset+100],entries_total=len(newest),timeline=timeline[offset:offset+100],timeline_total=len(timeline),has_next=offset+100<max(len(timeline),len(newest)))
    return result
