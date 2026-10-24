"""Opt-in live integration verification. Makes real GWU requests; no retries."""
import argparse
import json
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"backend"),str(ROOT)]
from fastapi.testclient import TestClient
from iq12.main import app

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--run",action="store_true",help="Explicitly permit real generation and embedding requests")
if not parser.parse_args().run:
    parser.error("No requests made. Supply --run only when live testing is authorized.")
logging.disable(logging.CRITICAL)
report={}

def checked(response,label):
    if response.status_code!=200:
        print(f"{label} failed: HTTP {response.status_code}: {response.json().get('detail','Request failed')}")
        raise SystemExit(1)
    return response.json()

with TestClient(app) as client:
    checked(client.post('/api/session',json={'profile':'coordinator'}),'Local profile')
    query={'team_id':'WH-O01-T01','year':2026}
    analysis=checked(client.get('/api/analysis',params=query),'Analysis')
    item=next(i for i in analysis['inventory'] if i['type']=='Score Difference' and i['questions']==['Q00'])
    params={**query,'finding_id':item['id']}
    details=checked(client.post('/api/ai/details',params=params,json={}), 'Detection details')
    assert len(details['questions'])==3 and details['citations']
    assert all(c['page']>=1 and c['source_id'] for c in details['citations'])
    report['details']={'status':'passed','model':details['model'],'questions':len(details['questions']),'citations':len(details['citations']),'finding_id':item['id'],'cached':details['cached']}
    print(json.dumps(report['details']),flush=True)
    cached=checked(client.post('/api/ai/details',params=params,json={}), 'Cached details')
    assert cached['cached'] is True
    report['cache']={'status':'passed','second_call_used_cached_result':True}
    chat=checked(client.post('/api/ai/chat',params=params,json={'message':'How can I start an open-ended conversation about this result without assuming why employees gave these ratings?'}),'Contextual chat')
    assert chat['answer'].strip()
    report['chat']={'status':'passed','visible_characters':len(chat['answer']),'citations':len(chat['citations'])}
    print(json.dumps(report['chat']),flush=True)
    notes=checked(client.post('/api/ai/score-notes',params={**query,'questions':'Q01,Q02'},json={}), 'Score notes')
    assert notes['what_it_means'] and notes['citations']
    report['score_notes']={'status':'passed','citations':len(notes['citations']),'model':notes['model']}
    print(json.dumps(report['score_notes']),flush=True)
(ROOT/'runtime/live-ai-validation.json').write_text(json.dumps(report,indent=2))
print('Real GWU generation, cache, contextual chat and score notes passed. No mock output used.')
