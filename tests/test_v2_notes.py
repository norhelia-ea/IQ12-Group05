"""Saved Notes and exact AI history; provider fixtures never contact Azure."""
import json
import sqlite3
from types import SimpleNamespace
from uuid import uuid4

import pytest
from iq12.ai.client import AIUnavailable
from iq12.storage import Store
from iq12.preservation import read_legacy_history
from test_api import client, login


@pytest.fixture
def flow(client,monkeypatch):
    import iq12.main as main
    import iq12.ai.service as module
    login(client)
    query={'team_id':'WH-O01-T01','year':2026}
    inventory=client.get('/api/analysis',params=query).json()['inventory']
    item=next(i for i in inventory if i['type']=='Score Difference' and i['questions']==['Q00'])
    query['finding_id']=item['id']
    service=main.ai()
    service.retriever.loaded=True
    service.retriever.fingerprint='test-corpus-v1'
    source={'id':'fixture-p2-c0','title':'Reference title','page':2,'source_id':'fixture','text':'Reference passage supporting a manager conversation.'}
    monkeypatch.setattr(service.retriever,'retrieve',lambda *a:[source])
    calls=[]
    control={'fail':False}
    def create(**kwargs):
        calls.append(kwargs)
        if control['fail']:
            raise RuntimeError('Offline provider failure fixture')
        output={'what_it_means':f'Explanation version {len(calls)}.','why_it_matters':'Ask about different team experiences.',
                'potential_impact':'Further conversation may clarify the context.',
                'questions':[f'What recent experience {len(calls)} stands out to you?', f'When is your experience {len(calls)} different?', f'What would you want your manager to understand about priority {len(calls)}?'],'source_ids':[source['id']]}
        return SimpleNamespace(status='completed',output_text=json.dumps(output))
    monkeypatch.setattr(module,'azure_client',lambda:SimpleNamespace(responses=SimpleNamespace(create=create),close=lambda:None))
    return client,query,main.store(),service,calls,control


def add_note(client,query,text='A manager observation',note_id=None):
    return client.post('/api/notes',params=query,json={'text':text,'note_id':note_id or str(uuid4())})


def generate(client,query,refresh=False):
    return client.post('/api/ai/details',params=query,json={'refresh':refresh})


def test_notes_append_idempotently_without_progress_or_api_calls(flow):
    c,q,store,service,calls,_=flow
    before=read_legacy_history(store.path)
    note_id=str(uuid4())
    first=add_note(c,q,'First full observation\nSecond line',note_id)
    assert first.status_code==200
    note=first.json()['notes'][0]
    assert note['note_id']==note_id and note['saved_by']=='coordinator'
    assert note['saved_at'].endswith('+00:00') and note['snapshot_id'] is None
    assert add_note(c,q,'First full observation\nSecond line',note_id).json()['notes']==[note]
    assert add_note(c,q,'Changed text',note_id).status_code==409
    assert add_note(c,q,'   ').status_code==422
    assert add_note(c,q,'x'*4001).status_code==422
    add_note(c,q,'Second observation')
    restored=c.get('/api/notes',params=q).json()['notes']
    assert [n['text'] for n in restored]==['First full observation\nSecond line','Second observation']
    assert Store(store.path).notes(q['team_id'],q['year'],q['finding_id'])==restored
    assert c.get('/api/analysis',params=q).json()['progress']['done']==0
    assert read_legacy_history(store.path)==before and not calls
    with store.db() as db:
        assert db.execute("SELECT COUNT(*) FROM events_v2 WHERE kind='note'").fetchone()[0]==2


def test_cached_generation_and_refresh_create_immutable_context_versions(flow):
    c,q,store,service,calls,_=flow
    initial=generate(c,q).json()
    assert initial['note_ids']==[] and len(initial['questions'])==3 and len(calls)==1
    assert generate(c,q).json()['cached'] is True and len(calls)==1
    assert c.get('/api/ai/details/cached',params=q).json()['details']['snapshot_id']==initial['snapshot_id']
    note=add_note(c,q,'Describe access to needed supplies.').json()['notes'][0]
    output=generate(c,q,True).json()
    assert output['note_ids']==[note['note_id']]
    context=json.loads(calls[-1]['input'].split('\nReturn ')[0])
    assert note['text'] in context['manager_feedback']
    assert context['conversation_stage']=='follow-up'
    assert context['latest_manager_observation']['text']==note['text']
    assert context['previous_questions']==initial['questions']
    link=c.get('/api/notes',params=q).json()['notes'][0]['snapshot_id']
    assert link==output['snapshot_id']
    refreshed=generate(c,q,True).json()
    assert refreshed['snapshot_id']!=link and len(calls)==3
    assert c.get('/api/notes',params=q).json()['notes'][0]['snapshot_id']==link
    snapshot=store.snapshot(q['team_id'],q['year'],q['finding_id'],link)
    assert snapshot['details']==output
    assert snapshot['note_ids']==[note['note_id']]
    from iq12.ai.service import DETAILS_PROMPT_VERSION
    assert snapshot['policy_version']=='iq12-v2' and snapshot['prompt_version']==DETAILS_PROMPT_VERSION
    assert snapshot['corpus_fingerprint']=='test-corpus-v1'
    assert len(store.notes(q['team_id'],q['year'],q['finding_id']))==1


def test_refresh_rejects_exact_previous_question_set_without_replacing_snapshot(flow, monkeypatch):
    import iq12.ai.service as module
    c,q,store,service,calls,_=flow
    initial=generate(c,q).json()
    def repeat_previous(**kwargs):
        calls.append(kwargs)
        return SimpleNamespace(status='completed',output_text=json.dumps({
            'what_it_means':'The supplied score differs from the benchmark.',
            'why_it_matters':'This result merits discussion in context.',
            'potential_impact':'A discussion could clarify the experience.',
            'questions':initial['questions'],'source_ids':['fixture-p2-c0']}))
    monkeypatch.setattr(module,'azure_client',lambda:SimpleNamespace(
        responses=SimpleNamespace(create=repeat_previous),close=lambda:None))
    assert generate(c,q,True).status_code==503
    assert store.snapshot(q['team_id'],q['year'],q['finding_id'])['snapshot_id']==initial['snapshot_id']
    sent=json.loads(calls[-1]['input'].split('\nReturn ')[0])
    assert sent['previous_questions']==initial['questions']


def test_failed_regeneration_preserves_note_previous_output_and_exact_restore_needs_no_provider(flow,monkeypatch):
    c,q,store,service,calls,control=flow
    n1=add_note(c,q,'First observation').json()['notes'][0]
    first=generate(c,q,True).json()
    n2=add_note(c,q,'Later observation').json()['notes'][-1]
    control['fail']=True
    assert generate(c,q,True).status_code==503
    assert len(calls)==2
    cached=c.get('/api/ai/details/cached',params=q).json()
    assert not cached['available'] and cached['previous_details']==first
    notes=c.get('/api/notes',params=q).json()['notes']
    assert len(notes)==2 and notes[1]['snapshot_id'] is None
    before_notes=json.dumps(notes)
    before_status=store.detection_states(q['team_id'],q['year'])
    def forbidden(*args,**kwargs):raise AssertionError('History restoration must be local and read-only')
    monkeypatch.setattr(service.retriever,'load',forbidden)
    monkeypatch.setattr('iq12.ai.service.azure_client',forbidden)
    saved=c.get('/api/ai/snapshots/'+first['snapshot_id'],params=q)
    assert saved.status_code==200 and saved.json()['details']==first
    assert saved.json()['note_ids']==[n1['note_id']] and n2['note_id'] not in saved.json()['note_ids']
    assert json.dumps(c.get('/api/notes',params=q).json()['notes'])==before_notes
    assert store.detection_states(q['team_id'],q['year'])==before_status
    assert len(calls)==2


def test_retry_uses_all_notes_without_resaving_or_losing_prior_snapshots(flow):
    c,q,store,service,calls,control=flow
    n1=add_note(c,q,'One observation').json()['notes'][0]
    first=generate(c,q).json()
    add_note(c,q,'Another observation')
    control['fail']=True
    assert generate(c,q,True).status_code==503
    control['fail']=False
    retry=generate(c,q,True).json()
    assert len(retry['note_ids'])==2
    assert retry['note_ids'][0]==n1['note_id']
    context=json.loads(calls[-1]['input'].split('\nReturn ')[0])
    assert 'One observation' in context['manager_feedback'] and 'Another observation' in context['manager_feedback']
    assert len(c.get('/api/notes',params=q).json()['notes'])==2
    assert store.snapshot(q['team_id'],q['year'],q['finding_id'],first['snapshot_id'])['details']==first
    assert c.get('/api/analysis',params=q).json()['progress']['done']==0


def test_snapshot_and_notes_are_team_year_detection_scoped(flow):
    c,q,store,service,calls,_=flow
    add_note(c,q)
    first=generate(c,q).json()
    assert c.get('/api/notes',params={**q,'year':2025}).status_code==404
    other={**q,'year':2025,'finding_id':q['finding_id'].replace(':2026:',':2025:')}
    assert c.get('/api/notes',params=other).json()['notes']==[]
    assert c.get('/api/ai/snapshots/'+first['snapshot_id'],params=other).status_code==404
    fallback=c.get('/api/ai/snapshots/not-a-snapshot',params=q)
    assert fallback.status_code==200
    assert fallback.json()['snapshot_id']==first['snapshot_id'] and fallback.json()['context_notice']
    c.post('/api/access/WH-O01-T02',json={'enabled':True})
    login(c,'WH-O01-T02')
    assert c.get('/api/notes',params=q).status_code==403
    assert add_note(c,q).status_code==403
    assert c.get('/api/ai/snapshots/'+first['snapshot_id'],params=q).status_code==403
    assert len(calls)==1


def test_preserved_phase3_feedback_is_context_not_fabricated_saved_note(flow):
    c,q,store,service,calls,_=flow
    store.update_detection(q['finding_id'],q['team_id'],q['year'],'original',feedback='Prior exact detection feedback')
    response=c.get('/api/notes',params=q).json()
    assert response['notes']==[] and response['preserved_feedback']['feedback']=='Prior exact detection feedback'
    generate(c,q)
    assert 'Prior exact detection feedback' in calls[-1]['input']
    assert c.get('/api/notes',params=q).json()['notes']==[]


def test_phase4_upgrade_backs_up_all_phase3_state_without_reassigning(tmp_path):
    path=tmp_path/'phase3.sqlite3'
    store=Store(path)
    store.update_detection('finding','team',2026,'original',addressed=True,feedback='Preserved Phase 3 feedback')
    store.save_messages('team',2026,'finding','A question','An answer')
    with store.db() as db:
        db.execute('DROP TABLE saved_notes_v2')
        db.execute('DROP TABLE ai_snapshots_v2')
        original={name:[tuple(r) for r in db.execute(f'SELECT * FROM {name}')] for name in ('progress_v2','feedback_v2','events_v2','messages')}
    reopened=Store(path)
    backups=list((tmp_path/'backups').glob('*.sqlite3'))
    assert len(backups)==1
    with sqlite3.connect(backups[0]) as db:
        for name,rows in original.items():assert db.execute(f'SELECT * FROM {name}').fetchall()==rows
    with reopened.db() as db:
        for name,rows in original.items():assert [tuple(r) for r in db.execute(f'SELECT * FROM {name}')]==rows
    assert reopened.notes('team',2026,'finding')==[]
    Store(path)
    assert len(list((tmp_path/'backups').glob('*.sqlite3')))==1


def test_pre_notes_v2_cache_remains_visible_without_inventing_a_snapshot(flow):
    c,q,store,service,calls,_=flow
    import iq12.main as main
    item=next(i for i in main.repository().analysis(q['team_id'],q['year'])['inventory'] if i['id']==q['finding_id'])
    previous={'what_it_means':'Original compatible v2 cached explanation','questions':['First?','Second?','Third?'],'citations':[]}
    store.save_generation(service.cache_key(item,'',prompt_version='2'),q['team_id'],q['year'],q['finding_id'],previous)
    response=c.get('/api/ai/details/cached',params=q).json()
    assert response['available'] is False
    assert response['previous_details']=={**previous,'cached':True}
    assert store.snapshot(q['team_id'],q['year'],q['finding_id']) is None
    assert store.cached(service.cache_key(item,'',prompt_version='2'))==previous and not calls


def test_score_analysis_keeps_team_feedback_context_with_new_notes(flow,monkeypatch):
    c,q,store,service,calls,_=flow
    add_note(c,q,'Current team observation for Score Analysis')
    store.append_note('WH-O01-T02',2026,'other-finding',str(uuid4()),'Other team must not appear','coordinator')
    captured=[]
    def score_generation(item,feedback,refresh=False):
        captured.append((item,feedback))
        return {'test_fixture':True}
    monkeypatch.setattr(service,'generate',score_generation)
    response=c.post('/api/ai/score-notes',params={'team_id':q['team_id'],'year':q['year'],'questions':'Q00'},json={'refresh':False})
    assert response.status_code==200
    assert captured[0][0]['type']=='Score Analysis'
    assert 'Current team observation for Score Analysis' in captured[0][1]
    assert 'Other team must not appear' not in captured[0][1] and not calls
