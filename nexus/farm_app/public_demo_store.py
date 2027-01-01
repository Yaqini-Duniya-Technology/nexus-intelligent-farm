"""Disposable, per-visitor synthetic databases; never opens a genuine farm path."""
import json
import secrets
import shutil
import sqlite3
import tempfile
import threading
import time
from collections import deque
from contextlib import contextmanager,closing
from dataclasses import dataclass,field
from datetime import datetime,timedelta,timezone
from pathlib import Path
from nexus.farm_app import local_accounts,scoped_access as access,farm_resources,protected_livestock
from nexus.farm_app.store import FarmStore
from nexus.farm_app.audit import initialize_audit
from nexus.farm_app.atomic import create_observation_atomic
from nexus.farm_app.deployment_controls import migrate


class DemoLimit(ValueError):
    pass


@dataclass
class DemoInstance:
    directory:Path
    database:Path
    created:float
    seen:float
    role:str
    active:int=0
    retired:bool=False
    calls:deque=field(default_factory=deque)
    lock:threading.RLock=field(default_factory=threading.RLock)


def seed(directory,role):
    """Only fixed fictional data. Visitor input never selects a path or account."""
    path=directory/'demo.sqlite3';store=FarmStore(path);initialize_audit(store)
    farm=store.create('farms',dict(name='DEMO — Green Valley Farm',location='Fictional Kogi farm, Nigeria — demonstration only'))
    maize=store.create('fields',dict(farm_id=farm,name='DEMO maize plot',crop='maize'))
    store.create('fields',dict(farm_id=farm,name='DEMO cassava plot',crop='cassava'))
    other=store.create('farms',dict(name='DEMO — Unassigned farm',location='Synthetic isolation fixture; not assigned to this account'))
    store.create('fields',dict(farm_id=other,name='DEMO private comparison plot',crop='rice'))
    create_observation_atomic(store,dict(field_id=maize,note='DEMO: Some lower maize leaves appear yellow. Cause is unknown; no diagnosis has been made.',category='crop_health',source='farmer',condition='unknown',observed_at=(datetime.now(timezone.utc)-timedelta(days=2)).isoformat()))
    farm_resources.initialize(store)
    common=dict(field_id=maize,source='actual',reporter='DEMO dataset',reason='Fictional sample data; never an actual customer record')
    supply=farm_resources.save(store,dict(common,kind='supply',values=dict(name='DEMO harvest sacks',unit='piece',minimum='5',storage='DEMO store',notes='Synthetic stock item; no real stock is represented.')))
    farm_resources.save(store,dict(common,kind='movement',values=dict(supply_id=supply['record_id'],direction='receipt',quantity='20',occurred_at=(datetime.now(timezone.utc)-timedelta(days=1)).isoformat(),reference='DEMO receipt 001',notes='Fictional receipt of twenty sacks; no actual delivery.')))
    equipment=farm_resources.save(store,dict(common,kind='equipment',values=dict(name='DEMO manual irrigation pump',identifier='DEMO-PUMP-01',condition='needs_check',owner='DEMO farm team',notes='Illustrative reported condition; no equipment safety assessment.')))
    farm_resources.save(store,dict(common,kind='maintenance',values=dict(equipment_id=equipment['record_id'],name='DEMO pump inspection plan',due_date=(datetime.now(timezone.utc)+timedelta(days=7)).date().isoformat(),status='planned',performed_at=None,findings='Fictional plan; no equipment operation is executed.')))
    migrate(path,directory/'migration-backup')
    password=secrets.token_urlsafe(32);username='demo-'+role
    account=local_accounts.create(path,username,password);local_accounts.grant(path,account,farm,role)
    # Fixed fictional fixtures only. No request payload or genuine database is
    # accepted by this seeder. Viewer HTTP writes still use the protected service.
    with closing(local_accounts.connect(path)) as db,db:
        db.execute('BEGIN IMMEDIATE');protected_livestock.initialize(db)
        created=datetime.now(timezone.utc).isoformat()
        group=db.execute('INSERT INTO nexus_livestock_groups(farm_id,source,name,species,group_type,created_at,actor_id) VALUES (?,?,?,?,?,?,?)',(farm,'actual','DEMO goat herd','goat','herd',created,account)).lastrowid
        animal=db.execute('INSERT INTO nexus_livestock_animals(farm_id,source,identifier,name,species,breed,sex,born_on,group_id,created_at,actor_id) VALUES (?,?,?,?,?,?,?,?,?,?,?)',(farm,'actual','DEMO-GOAT-001','DEMO Amina','goat','Not verified','female',None,group,created,account)).lastrowid
        db.execute('INSERT INTO nexus_livestock_care(farm_id,source,target_kind,target_id,category,observed_at,note,created_at,actor_id) VALUES (?,?,?,?,?,?,?,?,?)',(farm,'actual','animal',animal,'general',created,'DEMO: Goat observed eating forage. Fictional report only; no health diagnosis.',created,account))
        fixture_now=datetime.now(timezone.utc)
        fixtures=[]
        for days,kg,method in [(14,28,'scale'),(7,30,'scale'),(2,29,'scale'),(1,31,'estimate')]:
            at=(fixture_now-timedelta(days=days)).isoformat()
            fixtures.append(('weight',dict(kg=kg,method=method,observed_at=at,note='DEMO fictional weight; not a real measurement.'),at))
        fixtures.append(('care_plan',dict(title='DEMO check water container',due_on=(fixture_now-timedelta(days=1)).date().isoformat(),note='Fictional farmer-defined plan, not veterinary advice.'),fixture_now.isoformat()))
        observed=(fixture_now-timedelta(days=1)).date().isoformat()
        fixtures.append(('production',dict(product='milk',quantity=2,unit='litres',observed_on=observed,note='DEMO fictional daily milk total; no sale or inventory movement.'),observed+'T00:00:00+00:00'))
        for kind,values,occurred in fixtures:
            db.execute('INSERT INTO nexus_livestock_entries(farm_id,source,animal_id,kind,values_json,occurred_at,created_at,actor_id) VALUES (?,?,?,?,?,?,?,?)',(farm,'actual',animal,kind,json.dumps(values),occurred,created,account))
    token,csrf=access.login(path,username,password)
    return path,token,csrf


class DemoManager:
    """One bounded registry per Gunicorn worker (deployment uses exactly one).

    Active-request leases prevent cleanup deleting a database being used. Each
    instance lock serialises its operations; different visitors remain isolated.
    Tokens are actual authenticated account sessions; registry keys are hashes.
    """
    def __init__(self,*,root=None,capacity=12,idle=1200,lifetime=3600,clock=time.monotonic,seed_factory=seed):
        self.root=Path(tempfile.mkdtemp(prefix='nexus-public-demo-')) if root is None else Path(root)
        if root is not None:self.root.mkdir(parents=True,exist_ok=False)
        self.capacity=capacity;self.idle=idle;self.lifetime=lifetime;self.clock=clock;self.seed_factory=seed_factory
        self.instances={};self.lock=threading.RLock();self.pending=0;self.creations=deque();self.requests=deque()

    def _cleanup(self):
        now=self.clock()
        for key,instance in list(self.instances.items()):
            if instance.retired or now-instance.seen>=self.idle or now-instance.created>=self.lifetime:
                instance.retired=True
                if not instance.active:
                    self.instances.pop(key,None);shutil.rmtree(instance.directory,ignore_errors=True)

    def budget(self):
        with self.lock:
            now=self.clock()
            while self.requests and self.requests[0]<=now-60:self.requests.popleft()
            if len(self.requests)>=600:raise DemoLimit('Demo traffic is temporarily limited. Please retry shortly.')
            self.requests.append(now)
            self._cleanup()

    def start(self,role,old_token=''):
        if role not in ('owner','viewer'):raise ValueError('Choose crop farmer or read-only reviewer')
        old_key=access.digest(old_token) if old_token else None
        with self.lock:
            self._cleanup();now=self.clock()
            while self.creations and self.creations[0]<=now-3600:self.creations.popleft()
            if len(self.creations)>=60 or sum(t>now-60 for t in self.creations)>=8:
                raise DemoLimit('Demo creation is temporarily limited. Retry in a few minutes.')
            replacement=int(old_key in self.instances)
            if len(self.instances)+self.pending-replacement>=self.capacity:raise DemoLimit('All demonstration slots are busy. Please retry later.')
            self.pending+=1;self.creations.append(now)
        directory=self.root/secrets.token_hex(20)
        try:
            directory.mkdir(mode=0o700)
            database,token,csrf=self.seed_factory(directory,role)
            instance=DemoInstance(directory,database,self.clock(),self.clock(),role)
            with self.lock:
                self.instances[access.digest(token)]=instance
                if old_key in self.instances:
                    self.instances[old_key].retired=True
                self._cleanup()
            return token,csrf
        except Exception:
            shutil.rmtree(directory,ignore_errors=True);raise
        finally:
            with self.lock:self.pending-=1

    @contextmanager
    def session(self,token,*,rate=True):
        if not isinstance(token,str) or not 32<=len(token)<=128:raise access.AccessError('Start a fresh demo to continue.',401)
        key=access.digest(token)
        with self.lock:
            self._cleanup();instance=self.instances.get(key)
            if instance is None or instance.retired:raise access.AccessError('Demo expired or restarted. Start a fresh demo.',401)
            now=self.clock()
            while instance.calls and instance.calls[0]<=now-60:instance.calls.popleft()
            if rate and len(instance.calls)>=90:raise DemoLimit('This demo session is temporarily limited. Retry shortly.')
            if rate:instance.calls.append(now)
            instance.active+=1;instance.seen=now
        try:
            with instance.lock:
                if instance.retired:raise access.AccessError('This demonstration session has ended.',401)
                yield instance
        finally:
            with self.lock:
                instance.active-=1;self._cleanup()

    def retire(self,token):
        with self.lock:
            instance=self.instances.get(access.digest(token))
            if instance:instance.retired=True
            self._cleanup()

    @staticmethod
    def check_write_quota(instance):
        if instance.database.stat().st_size>=4*1024*1024:raise DemoLimit('This demo reached its storage limit. Start a fresh demo.')
        with closing(sqlite3.connect(instance.database.resolve().as_uri()+'?mode=ro',uri=True)) as db:
            names={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            tracked={'fields','observations','tasks','task_actions','followups','field_inspections','crop_seasons','observation_season_history','resource_entries','nexus_scoped_notes','nexus_livestock_animals','nexus_livestock_groups','nexus_livestock_care','nexus_livestock_receipts','nexus_livestock_history','nexus_livestock_entries'}
            count=sum(db.execute('SELECT count(*) FROM '+name).fetchone()[0] for name in tracked&names)
        if count>=120:raise DemoLimit('This demo reached its record limit. Start a fresh demo.')

    def close(self):
        with self.lock:
            if any(i.active for i in self.instances.values()):raise RuntimeError('Cannot close active demo sessions')
            self.instances.clear();shutil.rmtree(self.root,ignore_errors=True)

