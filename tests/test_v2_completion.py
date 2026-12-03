"""Completion contracts; disposable state, provider fixtures only, no live Azure."""
import json
from uuid import uuid4
import pytest
from test_api import client,login
from test_v2_notes import flow,generate
from iq12.data import DataRepository
from iq12.ai.service import ordinary_text
from iq12.ai.client import AIUnavailable


def test_historical_percentiles_and_levels_match_each_years_existing_formula():
    repo=DataRepository()
    for team in ['all','WH-O01-T01','WH-O01-T04']:
        summary=repo.score_summary(team,2026)
        for wave in summary['history']:
            actual=repo.score_summary(team,wave['year'])
            assert wave['overall_percentile']==actual['overall_percentile']
            assert wave['levels']==actual['levels']
            assert sum(wave['levels'].values())==actual['respondents']


def test_diagnostic_sensitivity_cannot_change_any_detection_or_progress(client):
    import iq12.main as main
    login(client)
    q={'team_id':'WH-O01-T01','year':2026}
    before=client.get('/api/analysis',params=q).json()
    result=client.get('/api/diagnostics',params=q)
    assert result.status_code==200
    data=result.json()
    assert data['active_alpha']==.05 and data['diagnostic_only']
    assert len(data['candidates'])==91  # 13 Welch + 78 independent Fisher comparisons.
    for row in data['candidates']:
        assert row['qualifies_at']=={str(level):row['p_value']<=level for level in (.05,.10,.15,.20)}
    assert client.get('/api/analysis',params=q).json()==before
    assert client.get('/api/diagnostics',params={**q,'team_id':'all'}).status_code==400
    client.post('/api/access/WH-O01-T01',json={'enabled':True})
    login(client,'WH-O01-T01')
    assert client.get('/api/diagnostics',params=q).status_code==403


def test_relationship_history_uses_same_year_individual_samples_and_scope(client):
    import iq12.main as main
    login(client)
    q={'team_id':'WH-O01-T01','year':2026}
    inventory=client.get('/api/analysis',params=q).json()['inventory']
    item=next(i for i in inventory if i['displayed'] and i['type']=='Unique Relationship')
    response=client.get('/api/relationship-history',params={**q,'finding_id':item['id']})
    assert response.status_code==200
    rows=response.json()['history']
    assert [r['year'] for r in rows]==list(range(2022,2027))
    for row in rows:
        for edge in row['edges']:
            cols=[edge['a'],edge['b']]
            assert edge['team_r']==pytest.approx(main.repository().selected(q['team_id'],row['year'])[cols].corr().iloc[0,1])
            assert edge['benchmark_r']==pytest.approx(main.repository().benchmark_year(row['year'])[cols].corr().iloc[0,1])
    client.post('/api/access/WH-O01-T02',json={'enabled':True})
    login(client,'WH-O01-T02')
    assert client.get('/api/relationship-history',params={**q,'finding_id':item['id']}).status_code==403


def test_coverage_includes_all_55_scopes_and_no_target_or_adjustment(client):
    login(client)
    data=client.get('/api/coverage').json()
    assert len(data['runs'])==55 and data['coverage_target'] is None
    assert data['summary']['raw_detection_records']==1517
    assert data['summary']['zero_detection_cells']==60
    assert not data['data_regenerated']


def test_score_notes_include_all_feedback_and_scoped_user_chat_without_reclassifying_it(flow):
    c,q,store,service,calls,_=flow
    store.append_note(q['team_id'],2026,q['finding_id'],str(uuid4()),'N'*4000,'coordinator')
    store.append_note(q['team_id'],2026,q['finding_id'],str(uuid4()),'M'*4000,'coordinator')
    store.save_messages(q['team_id'],2026,q['finding_id'],'Late qualitative detail must be retained','Assistant is not evidence')
    store.save_messages('WH-O01-T02',2026,'other','Other team feedback','Other reply')
    store.save_messages(q['team_id'],2025,'other','Previous year feedback','Old reply')
    before=store.notes(q['team_id'],2026,q['finding_id'])
    result=c.post('/api/ai/score-notes',params={'team_id':q['team_id'],'year':2026,'questions':'Q00'},json={})
    assert result.status_code==200
    context=json.loads(calls[-1]['input'].split('\nReturn ')[0])
    assert 'Late qualitative detail must be retained' in context['manager_feedback']
    assert 'Other team feedback' not in context['manager_feedback']
    assert 'Previous year feedback' not in context['manager_feedback']
    assert 'Assistant is not evidence' not in context['manager_feedback']
    assert len(context['manager_feedback'])>8000
    assert store.notes(q['team_id'],2026,q['finding_id'])==before
    assert 'Other team feedback' in store.team_note_context('all',2026)


def test_new_prose_uses_names_and_one_decimal_without_rewriting_facts():
    item={'team_id':'WH-O01-T01','team_name':'Nursing'}
    text=ordinary_text('WH-O01-T01: mean 4.056, r .719, gap -0.004; Q01 and Q12.',item)
    assert text=='Nursing: mean 4.1, r 0.72, gap 0.0; Q01 and Q12.'
    assert ordinary_text('Overall and all teams.',{'team_id':'all','team_name':'All teams'})=='Overall and all teams.'


def test_overlapping_suggestions_are_metadata_only_in_provider_context_and_exact_repeats_rejected(flow,monkeypatch):
    c,q,store,service,calls,_=flow
    import iq12.main as main
    other=next(i for i in main.repository().analysis(q['team_id'],2026)['inventory'] if i['displayed'] and i['type']=='Unique Relationship' and 'Q00' in i['questions'])
    other_q={**q,'finding_id':other['id']}
    first=c.post('/api/ai/details',params=other_q,json={}).json()
    assert first['questions']
    result=generate(c,q)
    assert result.status_code==200
    context=json.loads(calls[-1]['input'].split('\nReturn ')[0])
    assert context['related_suggestions'][0]['finding_id']==other['id']
    assert 'questions' not in context['related_suggestions'][0]
    assert first['questions'][0] not in calls[-1]['input']
    from types import SimpleNamespace
    output={'what_it_means':'Offline fixture explanation','why_it_matters':'Offline contextual explanation','potential_impact':'Exploratory association only','questions':first['questions'],'source_ids':['fixture-p2-c0']}
    monkeypatch.setattr('iq12.ai.service.azure_client',lambda:SimpleNamespace(responses=SimpleNamespace(create=lambda **kw:SimpleNamespace(status='completed',output_text=json.dumps(output))),close=lambda:None))
    assert generate(c,q,True).status_code==503
    assert len(store.notes(q['team_id'],q['year'],q['finding_id']))==0


def test_reproducible_browser_harness_disables_provider_and_isolates_storage():
    from scripts.serve_test_app import isolated_app
    from fastapi.testclient import TestClient
    from iq12.ai.client import AIUnavailable
    import iq12.main as main
    import iq12.ai.service as service
    original=main.store
    with isolated_app() as app:
        path=main.store().path
        assert path.exists() and 'iq12-browser-' in str(path)
        with pytest.raises(AIUnavailable,match='disabled'):service.azure_client()
        with TestClient(app) as client:
            assert client.get('/api/test-identity').json()['live_ai_disabled'] is True
            assert client.post('/api/session',json={'profile':'coordinator'}).status_code==200
    assert main.store is original and not path.exists()


def test_details_inline_reference_is_readable_and_citation_is_retained(flow,monkeypatch):
    from types import SimpleNamespace
    c,q,store,service,calls,_=flow
    source={'id':'15741aab62a1-p2-c0','title':'Gallup conversation context','page':2,'source_id':'15741aab62a1','text':'Supporting passage for the employee conversation.'}
    monkeypatch.setattr(service.retriever,'retrieve',lambda *args:[source])
    payload={'what_it_means':'A supplied exploratory score finding.',
        'why_it_matters':'Context for the question (15741aab62a1-p2-c0).',
        'potential_impact':'A conversation may help clarify employee experiences.',
        'questions':['What do you notice?','When is your experience different?','What would you like to discuss?'],
        'source_ids':[source['id']]}
    monkeypatch.setattr('iq12.ai.service.azure_client',lambda:SimpleNamespace(responses=SimpleNamespace(create=lambda **kw:SimpleNamespace(status='completed',output_text=json.dumps(payload))),close=lambda:None))
    out=generate(c,q).json()
    assert '15741aab62a1-p2-c0' not in out['why_it_matters']
    assert 'Gallup conversation context · p. 2' in out['why_it_matters']
    assert out['citations'][0]['page']==2
    payload['why_it_matters']='Unsupported reference 000000000000-p99-c0'
    assert generate(c,q,True).status_code==503
    assert store.snapshot(q['team_id'],q['year'],q['finding_id'])['details']==out


def test_question_framing_rejects_clear_causation_and_separate_requests():
    from iq12.ai.service import validate_question_framing
    from iq12.ai.client import AIUnavailable
    for question in ['How does recognition affect your satisfaction?',
                     'When supplies are missing, how does that change your expectations?',
                     'Describe your work and say whether you were recognized.',
                     'What matters to you and why?',
                     'When do you feel satisfied, and what about that situation stands out?',
                     'Tell me about a shift; what was that like?']:
        with pytest.raises(AIUnavailable):validate_question_framing([question])
    validate_question_framing(['What do you notice about feeling supported and heard during the same conversation?'])
    validate_question_framing(['How does your satisfaction change over the working week?'])


def test_new_ai_prose_rejects_invisible_corruption_without_flattening_paragraphs():
    from iq12.ai.client import AIUnavailable
    item={'team_id':'all','team_name':'All teams'}
    with pytest.raises(AIUnavailable,match='unreadable control'):
        ordinary_text('First\x02 paragraph.',item)
    assert ordinary_text('First paragraph.\n\nSecond\tline.',item)=='First paragraph.\n\nSecond\tline.'
    assert ordinary_text('First\r\nSecond.',item)=='First\r\nSecond.'
    assert ordinary_text('Employees\x00who responded.',item)=='Employees who responded.'
    assert ordinary_text('The manager\x02s note says you\x02ve shared feedback.',item)=="The manager's note says you've shared feedback."
    with pytest.raises(AIUnavailable):ordinary_text('A damaged\x02word.',item)


def test_related_suggestions_do_not_import_superseded_prompt_wording(flow):
    from iq12.ai.service import NOTES_PROMPT_VERSION
    from iq12.contracts import V2_POLICY_VERSION
    from uuid import uuid4
    c,q,store,service,calls,_=flow
    other={**q,'id':q['finding_id'].replace('Score Difference:Q00','Unique Relationship:Q00-Q04'),'questions':['Q00','Q04']}
    for version,question in [('superseded','Old causal framing?'),(NOTES_PROMPT_VERSION,'Current exploratory wording?')]:
        payload={'snapshot_id':str(uuid4()),'questions':[question]}
        store.save_snapshot_generation(str(uuid4()),other,payload,[],V2_POLICY_VERSION,version,'fixture')
    item={**q,'id':q['finding_id'],'questions':['Q00']}
    current=store.related_questions(item,V2_POLICY_VERSION,'fixture',prompt_version=NOTES_PROMPT_VERSION)
    assert len(current)==1 and current[0]['questions']==['Current exploratory wording?']
    assert store.related_questions(item,V2_POLICY_VERSION,'fixture',prompt_version='absent')==[]
    assert store.snapshot(q['team_id'],q['year'],other['id']) is not None


def test_score_analysis_notes_are_not_blocked_by_detection_question_reuse(flow,monkeypatch):
    c,q,store,service,calls,_=flow
    import iq12.main as main
    def detection_only(*args,**kwargs):
        raise AssertionError('Score Analysis is not an overlapping detection')
    monkeypatch.setattr(store,'related_questions',detection_only)
    result=c.post('/api/ai/score-notes',params={'team_id':q['team_id'],'year':2026,'questions':'Q00'},json={})
    assert result.status_code==200
    assert json.loads(calls[-1]['input'].split('\nReturn ')[0])['related_suggestions']==[]


def test_q00_prefers_its_actual_measurement_source_over_broad_outcome_research(flow,monkeypatch):
    c,q,store,service,calls,_=flow
    direct={'id':'fixture-p2-c0','title':'Q00 definition','page':2,'source_id':'fixture','text':'Q00 asks about satisfaction with the company as a place to work.'}
    broad={'id':'broad-p1-c0','title':'Broad engagement study','page':1,'source_id':'broad','text':'Broad engagement is associated with safety measures.'}
    bibliography={'id':'bib-p35-c0','title':'References only','page':35,'source_id':'bib','text':'31 references 1. Q00 satisfaction: a study title, without study findings.'}
    monkeypatch.setattr(service.retriever,'retrieve',lambda *a:[direct,broad,bibliography])
    assert generate(c,q).status_code==200
    context=json.loads(calls[-1]['input'].split('\nReturn ')[0])
    assert direct in context['sources'] and bibliography not in context['sources']
    # General guidance is no longer discarded just because a Q00 definition exists.
    assert 'do not infer Q00-specific' in context['research_scope']


def test_overlapping_trio_question_plan_explores_distinct_combination(flow):
    from iq12.contracts import V2_POLICY_VERSION
    from uuid import uuid4
    c,q,store,service,calls,_=flow
    inventory=DataRepository().analysis('WH-O01-T02',2025)['inventory']
    first=next(i for i in inventory if i['type']=='Connected Weakness' and i['questions']==['Q04','Q05','Q07'])
    other=next(i for i in inventory if i['type']=='Connected Weakness' and i['questions']==['Q04','Q05','Q08'])
    store.save_snapshot_generation('test-overlap',first,{'snapshot_id':str(uuid4()),'questions':['Shared praise and care question?']},[],V2_POLICY_VERSION,'19.21-natural-complementary-questions',service.retriever.fingerprint)
    context,_=service.context(other,'')
    assert 'question_plan' not in context
    assert set(context['eligible_themes'])==set(other['questions'])
    assert context['related_suggestions'][0]['questions']==['Shared praise and care question?']
    assert 'different plausible work conditions' in context['question_focus']
    assert not calls
    # Historical wording remains in the local duplicate guard, but only overlap
    # metadata reaches the model so a prior detection cannot set its phrasing.
    try:
        service.generate(other,'',refresh=True)
    except AIUnavailable:
        pass
    sent=json.loads(calls[-1]['input'].split('\nReturn ')[0])
    assert sent['related_suggestions'][0]['finding_id']==first['id']
    assert set(sent['related_suggestions'][0]['question_ids'])==set(first['questions'])
    assert 'Shared praise and care question?' not in calls[-1]['input']


def test_generation_focus_uses_latest_included_note_not_a_later_record(flow):
    import iq12.main as main
    c,q,store,service,calls,_=flow
    first,second=str(uuid4()),str(uuid4())
    store.append_note(q['team_id'],q['year'],q['finding_id'],first,'Earlier handoff observation','coordinator')
    store.append_note(q['team_id'],q['year'],q['finding_id'],second,'Later routine-work observation','coordinator')
    assert generate(c,q).status_code==200
    context=json.loads(calls[-1]['input'].split('\nReturn ')[0])
    assert context['latest_manager_observation']['text']=='Later routine-work observation'
    item=next(i for i in main.repository().analysis(q['team_id'],q['year'])['inventory'] if i['id']==q['finding_id'])
    service.generate(item,'Earlier handoff observation',refresh=True,note_ids=[first])
    earlier=json.loads(calls[-1]['input'].split('\nReturn ')[0])
    assert earlier['latest_manager_observation']['text']=='Earlier handoff observation'
    assert 'Later routine-work observation' not in json.dumps(earlier)
