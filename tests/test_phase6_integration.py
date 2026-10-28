"""Final integration regressions, with disposable storage and no network calls."""
import json
from uuid import uuid4

from test_api import client, login
from test_v2_notes import flow, generate, add_note
from test_chat import conversation


def test_chat_receives_exact_displayed_snapshot_and_rejects_wrong_scope(flow, monkeypatch):
    c,q,store,service,calls,_=flow
    original=generate(c,q).json()
    add_note(c,q,'Later context must not overwrite the displayed historical question.')
    newer=generate(c,q,True).json()
    captured=[]
    def chat(item,feedback,message):
        captured.append(item)
        return {'answer':'Explicit offline response fixture','citations':[]}
    monkeypatch.setattr(service,'chat',chat)
    response=c.post('/api/ai/chat',params=q,json={'message':'Rephrase the second question.',
        'question':'Q00','snapshot_id':original['snapshot_id']})
    assert response.status_code==200
    assert captured[0]['displayed_ai']['details']==original
    assert captured[0]['displayed_ai']['details']['questions']!=newer['questions']
    assert c.post('/api/ai/chat',params=q,json={'message':'hi','snapshot_id':str(uuid4())}).status_code==404
    other={**q,'finding_id':next(i['id'] for i in c.get('/api/analysis',params=q).json()['inventory'] if i['displayed'] and i['id']!=q['finding_id'])}
    assert c.post('/api/ai/chat',params=other,json={'message':'hi','snapshot_id':original['snapshot_id']}).status_code==404
    assert len(captured)==1 and len(calls)==2
    assert store.snapshot(q['team_id'],q['year'],q['finding_id'],original['snapshot_id'])['details']==original


def test_chat_provider_context_preserves_ordered_displayed_suggestions(conversation):
    service,item,source,requests,queries,outputs=conversation
    item['displayed_ai']={'snapshot_id':str(uuid4()),'note_ids':[],
        'details':{'questions':['First employee question?','Second employee question?','Third employee question?']}}
    outputs.append({'answer':'Offline follow-up fixture','source_ids':[]})
    service.chat(item,'','Rephrase the second question.')
    context=json.loads(requests[0]['input'][0]['content'].split('\n',1)[1])
    assert context['displayed_ai']==item['displayed_ai']
    assert 'prior generated text' in requests[0]['instructions']
    assert len(requests)==1


def test_activity_records_successful_interactions_not_cache_hits_or_failures(flow, monkeypatch):
    c,q,store,service,calls,control=flow
    generate(c,q)
    generate(c,q)  # Cache hit: not a new provider interaction.
    generate(c,q,True)
    control['fail']=True
    assert generate(c,q,True).status_code==503
    monkeypatch.setattr(service,'chat',lambda *a:{'answer':'Offline fixture','citations':[]})
    assert c.post('/api/ai/chat',params=q,json={'message':'hi'}).status_code==200
    rows=c.get('/api/activity',params={'team_id':q['team_id'],'year':q['year']}).json()
    assert [r['kind'] for r in rows]==['chat','refresh','generation']
    assert all(r['issue_id']==q['finding_id'] for r in rows)
    assert c.get('/api/analysis',params=q).json()['progress']['done']==0
    assert store.notes(q['team_id'],q['year'],q['finding_id'])==[]


def test_activity_filters_before_limit_and_enforces_access(client):
    import iq12.main as main
    login(client)
    store=main.store()
    store.record_activity('old-target','WH-O01-T01',2022,'chat','coordinator')
    for i in range(10):
        store.record_activity('other','WH-O01-T02',2026,'refresh','coordinator')
    assert [r['issue_id'] for r in client.get('/api/activity',params={'team_id':'WH-O01-T01','year':2022}).json()]==['old-target']
    client.post('/api/access/WH-O01-T01',json={'enabled':True})
    login(client,'WH-O01-T01')
    assert len(client.get('/api/activity').json())==1
    assert client.get('/api/activity',params={'team_id':'WH-O01-T02'}).status_code==403


def test_old_prompt_cache_is_read_only_previous_output(flow,monkeypatch):
    c,q,store,service,calls,_=flow
    item=next(i for i in __import__('iq12.main',fromlist=['repository']).repository().analysis(q['team_id'],q['year'])['inventory'] if i['id']==q['finding_id'])
    previous={'what_it_means':'Preserved older v2 output','questions':['A?','B?','C?']}
    key=service.cache_key(item,'',prompt_version='2')
    store.save_generation(key,q['team_id'],q['year'],q['finding_id'],previous)
    response=c.get('/api/ai/details/cached',params=q).json()
    assert response=={'available':False,'details':None,'previous_details':{**previous,'cached':True}}
    assert store.cached(key)==previous and not calls


def test_detail_prompt_distinguishes_methodology_and_question_intent(flow):
    c,q,store,service,calls,_=flow
    assert generate(c,q).status_code==200
    instructions=calls[0]['instructions']
    assert 'does NOT require a stronger' in instructions
    assert 'Score Analysis: descriptive' in instructions
    assert 'EACH question must connect at least TWO' in instructions and 'NOT inherently good/bad' in instructions
    context=json.loads(calls[0]['input'].split('\nReturn ')[0])
    assert context['team_name']=='Nursing'
    # This checks the request contract, not the semantic quality of a real future output.


def test_invalid_data_is_an_actionable_safe_error(client,monkeypatch):
    import iq12.main as main
    login(client)
    main.repository.cache_clear()
    def invalid():
        raise AssertionError('Internal validation details must not be sent to the browser')
    monkeypatch.setattr(main,'DataRepository',invalid)
    response=client.get('/api/bootstrap')
    assert response.status_code==503
    assert 'failed validation' in response.json()['detail']
    assert 'Internal validation' not in response.text
    main.repository.cache_clear()
