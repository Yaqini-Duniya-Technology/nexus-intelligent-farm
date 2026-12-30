"""Generate reviewable inventory from the single authoritative feature registry."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / 'nexus/farm_app/feature_registry.json'

def main():
    features = json.loads(REGISTRY.read_text())['features']
    fields = ['feature_name','purpose','existing_implementation','frontend_availability','backend_availability','database_integration','authentication_requirements','security_status','test_coverage','development_status','dependencies','required_improvements','proposed_integration_approach']
    with (ROOT/'docs/transformation/feature-inventory.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader()
        for x in features:
            w.writerow(dict(zip(fields,[x['name'],x['purpose'],x['implementation'],x['frontend'],x['backend'],x['database'],x['auth'],x['security'],x['tests'],x['readiness'],x['dependencies'],x['improvements'],x['integration'] ])))

if __name__ == '__main__':main()
