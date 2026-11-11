from fastapi.testclient import TestClient
import pytest
from iq12.main import app, store, ai, repository
from iq12.storage import Store

@pytest.fixture
def client(tmp_path,monkeypatch):
    # Offline route tests must not read the user's real credential or Keychain.
    monkeypatch.setattr('iq12.ai.client.credential',lambda:None)
    isolated=Store(tmp_path/'test.sqlite3')
    app.dependency_overrides.clear()
    import iq12.main as main
    original=main.store
    main.store=lambda:isolated
    main.ai.cache_clear()
    with TestClient(app) as c:
        yield c
    main.store=original
    main.ai.cache_clear()

def login(client,profile='coordinator'):
    return client.post('/api/session',json={'profile':profile})

def test_session_required_and_origin_restricted(client):
    assert client.get('/api/scores').status_code==401
    assert client.post('/api/session',json={'profile':'coordinator'},headers={'origin':'https://untrusted.example'}).status_code==403

def test_end_to_end_results_evidence_and_persisted_progress(client):
    assert login(client).status_code==200
    assert client.get('/api/bootstrap').json()['organization']=='Willowmere Health'
    params={'team_id':'WH-O01-T01','year':2026}
    result=client.get('/api/analysis',params=params).json()
    item=result['inventory'][0]
    assert 'p_value' not in item
    assert item['questions']
    q={**params,'finding_id':item['id']}
    evidence=client.get('/api/evidence',params=q)
    assert evidence.status_code==200
    assert evidence.json()['qualification_policy']['alpha']==.05
    assert evidence.json()['qualification_policy']['connected_r_min_exclusive']==.75
    assert evidence.json()['coverage_shortfall'] is None
    assert len(evidence.json()['ladder'])==1
    updated=client.post('/api/status',params=q,json={'addressed':True,'feedback':'Discussed resource access without assuming a cause.'}).json()
    assert updated['states'][item['issue_id']]['addressed']==1
    assert updated['progress']['done']==1
    again=client.post('/api/status',params=q,json={'addressed':True,'feedback':'Followed up.'}).json()
    assert again['progress']['done']==1
    reopened=client.post('/api/status',params=q,json={'addressed':False,'feedback':'Revisit next month.'}).json()
    assert reopened['progress']['done']==0

def test_backend_enforces_team_access_and_revocation(client):
    login(client)
    assert client.post('/api/session',json={'profile':'WH-O01-T01'}).status_code==403
    assert client.post('/api/access/WH-O01-T01',json={'enabled':True}).status_code==200
    assert login(client,'WH-O01-T01').status_code==200
    assert client.get('/api/scores',params={'team_id':'WH-O01-T01'}).status_code==200
    assert client.get('/api/scores',params={'team_id':'all'}).status_code==403
    assert client.get('/api/analysis',params={'team_id':'WH-O01-T02'}).status_code==403
    assert client.get('/api/access').status_code==403
    result=client.get('/api/scores',params={'team_id':'WH-O01-T01'}).json()
    assert len(result['team_scores'])==1
    assert client.get('/api/evidence',params={'team_id':'WH-O01-T01','year':2026,'finding_id':'anything'}).status_code==403

def test_grant_revocation_applies_to_existing_manager_session(client):
    login(client)
    assert client.post('/api/access/WH-O01-T01',json={'enabled':True}).status_code==200
    with TestClient(app) as manager:
        assert login(manager,'WH-O01-T01').status_code==200
        assert manager.get('/api/scores',params={'team_id':'WH-O01-T01'}).status_code==200
        assert client.post('/api/access/WH-O01-T01',json={'enabled':False}).status_code==200
        assert manager.get('/api/analysis',params={'team_id':'WH-O01-T01'}).status_code==403

def test_cache_only_read_never_generates_content(client,monkeypatch):
    login(client)
    result=client.get('/api/analysis',params={'team_id':'WH-O01-T01','year':2026}).json()
    import iq12.ai.service as service
    def forbidden():raise AssertionError('Cache-only route must not construct an Azure client')
    monkeypatch.setattr(service,'azure_client',forbidden)
    response=client.get('/api/ai/details/cached',params={'team_id':'WH-O01-T01','year':2026,'finding_id':result['inventory'][0]['id']})
    assert response.status_code==200
    assert response.json()=={'available':False,'details':None,'previous_details':None}

def test_ai_unavailable_is_explicit_not_mocked(client,monkeypatch):
    login(client)
    result=client.get('/api/analysis',params={'team_id':'WH-O01-T01','year':2026}).json()
    from iq12.ai.client import AIUnavailable
    def unavailable(*args,**kwargs):raise AIUnavailable('AI unavailable for offline test')
    import iq12.main as main
    monkeypatch.setattr(main.ai(),'generate',unavailable)
    response=client.post('/api/ai/details',params={'team_id':'WH-O01-T01','year':2026,'finding_id':result['inventory'][0]['id']},json={})
    assert response.status_code==503
    assert 'questions' not in response.json()

def test_chat_validates_selected_question_and_passes_team_context(client,monkeypatch):
    login(client)
    query={'team_id':'WH-O01-T01','year':2026}
    analysis=client.get('/api/analysis',params=query).json()
    item=next(i for i in analysis['inventory'] if i['type']=='Score Difference' and i['questions']==['Q00'])
    query['finding_id']=item['id']
    import iq12.main as main
    captured=[]
    def reply(item,feedback,message):
        captured.append((item,message))
        return {'answer':'Offline route fixture','citations':[]}
    monkeypatch.setattr(main.ai(),'chat',reply)
    assert client.post('/api/ai/chat',params=query,json={'message':'hi','question':'Q99'}).status_code==422
    assert client.post('/api/ai/chat',params=query,json={'message':'hi','question':'Q01'}).status_code==200
    assert client.post('/api/ai/chat',params=query,json={'message':'  ','question':'Q00'}).status_code==422
    assert captured[0][0]['selected_question']=='Q00'
    assert client.post('/api/ai/chat',params=query,json={'message':'hi','question':'Q00'}).status_code==200
    assert captured[1][0]['team_name']=='Nursing'
    assert captured[1][0]['selected_question']=='Q00'
