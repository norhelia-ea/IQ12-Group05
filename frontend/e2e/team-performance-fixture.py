"""Serialize existing V2 view data for frontend-only tests; no SQLite/API access.

Run: PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B frontend/e2e/team-performance-fixture.py /private/tmp/iq12-team-performance-fixture.json
"""
from pathlib import Path
import sys,os,json
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'backend'),str(ROOT)]
os.environ['IQ12_LOCAL_PROFILE']='validated-v2'
from iq12.data import DataRepository
from iq12.main import public_finding,progress_payload
repo=DataRepository()
fixture={'bootstrap':{'organization':'Willowmere Health','profile':'coordinator','role':'Cross-team manager','teams':repo.teams,'years':list(range(2022,2027)),'questions':repo.question_metadata(),'knowledge_ready':True},'scores':{},'analysis':{},'evidence':{}}
for year in [2025,2026]:
    for scope in ['all',*[t['team_id'] for t in repo.teams]]:
        key=f'{scope}:{year}';fixture['scores'][key]=repo.score_summary(scope,year)
        if scope=='all':continue
        run=repo.analysis(scope,year)
        fixture['evidence'][key]=run
        fixture['analysis'][key]={'team_id':scope,'year':year,'inventory':[public_finding(i) for i in run['inventory']],'progress':progress_payload(run,{}),'states':{},'correlations':run['correlations'],'benchmark_definition':run['benchmark_definition'],'legacy_records':[]}
target=Path(sys.argv[1]);target.write_text(json.dumps(fixture))
print('Read-only V2 frontend fixture written; no database opened or provider called.')
