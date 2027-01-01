"""Central capability registry. Only verified protected routes can be launched."""
import json
from functools import lru_cache
from pathlib import Path

STATUSES = {'Available','Available — Pilot','In Development','Upcoming','Experimental','Restricted'}
PROTECTED_ROUTES = {'/workspace','/field-inspections','/protected-seasons','/protected-resources','/livestock','/livestock-intelligence','/admin','/signin'}

@lru_cache(maxsize=1)
def registry():
    data = json.loads(Path(__file__).with_name('feature_registry.json').read_text(encoding='utf-8'))
    ids=set()
    for feature in data['features']:
        if feature['id'] in ids or feature['status'] not in STATUSES:
            raise ValueError('Invalid capability registry')
        ids.add(feature['id'])
        route=feature['route']
        if route and (feature['status'] not in ('Available','Available — Pilot','Restricted') or route not in PROTECTED_ROUTES):
            raise ValueError('Only reviewed protected workflows may be launched')
    return data

def find(feature_id):
    return next((f for f in registry()['features'] if f['id']==feature_id),None)

def search(query='', category='', status=''):
    if any(not isinstance(s,str) or len(s)>200 for s in (query,category,status)):
        raise ValueError('Search filters must be 200 characters or fewer')
    words=query.casefold().split()
    return [f for f in registry()['features'] if (not category or f['category']==category) and (not status or f['status']==status) and all(w in (f['name']+' '+f['purpose']+' '+f['category']).casefold() for w in words)]

