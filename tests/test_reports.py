"""Report contracts use disposable state and offline provider fixtures only."""
import json
import hashlib
from types import SimpleNamespace
from uuid import uuid4
import pytest
from pydantic import ValidationError
from test_api import client,login
from iq12.ai import reports as module
from iq12.ai.reports import ReportService
from iq12.ai.client import AIUnavailable
from iq12.ai.model import GENERATION_MODEL
from iq12.schemas import ReportInput
from iq12.reporting import build_report_context
from iq12.main import repository,progress_payload
from iq12.storage import Store

@pytest.fixture
def report_flow(client,monkeypatch):
    import iq12.main as main
    login(client)
    service=ReportService();calls=[];queries=[]
    service.retriever.loaded=True;service.retriever.fingerprint='offline-report-corpus'
    source=dict(id='15741aab62a1-p1-c0',source_id='15741aab62a1',page=1,title='Gallup: Elements of Engagement',text='Listen to employees and discuss the meaning of survey results.')
    monkeypatch.setattr(service.retriever,'retrieve',lambda q,limit=3:queries.append(q) or [source])
    control={'fail':False,'unknown':False,'number':False}
    def create(**kw):
        calls.append(kw)
        if control['fail']:raise RuntimeError('Offline report error fixture')
        ctx=json.loads(kw['input'])['report_context']
        sections=[]
        for key in ctx['selected_content']:
            sections.append({'category':key,'heading':ctx['categories'][key]['label'],
                'paragraphs':['A focused review may clarify experiences.' if ctx['categories'][key]['available'] else 'No applicable saved information is available.'],
                'bullets':[],'evidence_ids':ctx['categories'][key]['evidence_ids'][:1],
                'source_ids':['unknown' if control['unknown'] else source['id']]})
        if control['number']:sections[0]['paragraphs']=['The team improved by 99.9 percent.']
        return SimpleNamespace(status='completed',output_text=json.dumps({'sections':sections}))
    monkeypatch.setattr(module,'azure_client',lambda:SimpleNamespace(responses=SimpleNamespace(create=create),close=lambda:None))
    monkeypatch.setattr(main,'reports',lambda:service)
    return client,main.store(),service,calls,queries,control

@pytest.mark.parametrize('body',[
 {'pages':0,'audience':'myself','content':['descriptive']},
 {'pages':11,'audience':'myself','content':['descriptive']},
 {'pages':1.5,'content':['descriptive']},{'pages':True,'content':['descriptive']},
 {'content':[]},{'content':['descriptive','descriptive']},{'content':['unknown']},
 {'audience':'unknown','content':['descriptive']},{'team_id':'secret','content':['feedback']},
])
def test_report_options_reject_invalid_inputs(body):
    with pytest.raises(ValidationError):ReportInput(**body)


def test_report_request_inherits_scope_filters_and_selected_categories_only(report_flow):
    c,store,service,calls,queries,control=report_flow
    response=c.post('/api/ai/report?team_id=WH-O01-T01&year=2024',json={'pages':1,'audience':'senior_leadership','content':['relationships']})
    assert response.status_code==200
    result=response.json();ctx=json.loads(calls[0]['input'])['report_context']
    assert result['scope']['team_name']=='Nursing' and result['scope']['year']==2024
    assert result['audience_label']=='Senior Leadership' and ctx['selected_content']==['relationships']
    assert 'descriptive' not in result['figures'] and 'feedback' not in result['figures']
    assert all(e['category']=='relationships' for e in ctx['evidence'])
    assert 'historical_generated_output' not in json.dumps(ctx)
    assert len(calls)==1 and calls[0]['model']==GENERATION_MODEL


def test_generation_is_read_only_and_reports_use_exact_progress(report_flow):
    c,store,service,calls,queries,control=report_flow
    team,year='WH-O01-T01',2026
    item=next(i for i in repository().analysis(team,year)['inventory'] if i['counts_toward_progress'])
    store.update_detection(item['id'],team,year,'coordinator',addressed=True)
    before=hashlib.sha256(store.path.read_bytes()).hexdigest()
    body={'pages':2,'audience':'myself','content':['descriptive']}
    first=c.post(f'/api/ai/report?team_id={team}&year={year}',json=body)
    assert first.status_code==200
    figures=first.json()['figures']['descriptive']
    assert figures['recorded_progress'][0]['done']==1
    expected=progress_payload(repository().analysis(team,year),store.detection_states(team,year))
    assert figures['recorded_progress'][0]['total']==expected['total']
    assert max(h['year'] for h in figures['history'])==year
    second=c.post(f'/api/ai/report?team_id={team}&year={year}',json=body)
    assert second.json()['cached'] and len(calls)==1 and len(queries)==1
    assert hashlib.sha256(store.path.read_bytes()).hexdigest()==before


def test_all_teams_uses_question_coverage_not_team_networks(report_flow):
    c,store,service,calls,queries,control=report_flow
    response=c.post('/api/ai/report?team_id=all&year=2026',json={'pages':3,'audience':'senior_leadership','content':['descriptive','relationships','details','feedback']})
    assert response.status_code==200
    result=response.json();ctx=json.loads(calls[0]['input'])['report_context']
    assert ctx['scope']['organization_wide']
    assert len(result['figures']['descriptive']['recorded_progress'])==11
    assert len(result['figures']['relationships']['question_coverage'])==13
    assert 'edges' not in json.dumps(ctx)
    assert all(t['done']==0 for t in result['figures']['descriptive']['recorded_progress'])
    assert all(q['score_change'] is not None for q in result['figures']['descriptive']['question_progress'])
    export=c.post('/api/ai/report/docx?team_id=all&year=2026',json={'report_id':result['report_id']})
    assert export.status_code==200
    assert export.content[:2]==b'PK'
    assert 'Organization_Engagement_Report_2026.docx' in export.headers['content-disposition']
    assert len(calls)==1


def test_first_year_has_no_future_history_and_no_fabricated_improvement(report_flow):
    c,store,service,calls,queries,control=report_flow
    response=c.post('/api/ai/report?team_id=all&year=2022',json={'content':['descriptive']})
    assert response.status_code==200
    d=response.json()['figures']['descriptive']
    assert [h['year'] for h in d['history']]==[2022]
    assert all(q['score_change'] is None and q['team_changes']==[] for q in d['question_progress'])


def test_missing_notes_questions_are_explicit_and_do_not_trigger_extra_generation(report_flow):
    c,store,service,calls,queries,control=report_flow
    response=c.post('/api/ai/report?team_id=WH-O01-T04&year=2023',json={'content':['questions','feedback']})
    assert response.status_code==200
    assert not response.json()['availability']['questions']['available']
    assert not response.json()['availability']['feedback']['available']
    assert all('No applicable' in s['paragraphs'][0] for s in response.json()['sections'])
    assert all(s['data_available'] is False and not s['citations'] for s in response.json()['sections'])
    assert len(calls)==1


def test_feedback_sources_are_scoped_and_employee_log_has_no_verbatim_notes(report_flow):
    c,store,service,calls,queries,control=report_flow
    item=next(i for i in repository().analysis('WH-O01-T01',2026)['inventory'] if i['displayed'] and i['type']=='Unique Relationship')
    store.append_note('WH-O01-T01',2026,item['id'],str(uuid4()),'Current selected observation','coordinator')
    store.append_note('WH-O01-T02',2026,'unrelated',str(uuid4()),'Other team private detail','coordinator')
    store.append_note('WH-O01-T01',2025,'unrelated',str(uuid4()),'Other year private detail','coordinator')
    response=c.post('/api/ai/report?team_id=WH-O01-T01&year=2026',json={'audience':'employees','content':['feedback']})
    assert response.status_code==200
    ctx=json.loads(calls[0]['input'])['report_context']
    assert 'Current selected observation' in json.dumps(ctx)
    assert 'Other team private detail' not in json.dumps(ctx) and 'Other year private detail' not in json.dumps(ctx)
    assert response.json()['figures']['feedback']['recent_activity'][0]['text']==''
    assert 'Current selected observation' not in json.dumps(response.json()['figures'])


def test_saved_suggestions_keep_provenance_and_do_not_claim_employee_conversations(report_flow):
    c,store,service,calls,queries,control=report_flow
    item=next(i for i in repository().analysis('WH-O01-T01',2026)['inventory'] if i['displayed'] and i['type']=='Unique Relationship')
    questions=['A previously generated question?','Another saved question?','A third saved question?']
    store.save_generation('old-saved','WH-O01-T01',2026,item['id'],{'questions':questions})
    response=c.post('/api/ai/report?team_id=WH-O01-T01&year=2026',json={'content':['questions']})
    assert response.status_code==200
    context=json.loads(calls[0]['input'])['report_context']
    e=next(e for e in context['evidence'] if e['data'].get('historical_generated_output'))
    assert e['data']['suggested_questions']==questions
    assert response.json()['figures']['questions'][0]['suggested_questions']==questions


def test_team_manager_report_permissions_match_existing_access_and_evidence_rules(report_flow):
    c,store,service,calls,queries,control=report_flow
    c.post('/api/access/WH-O01-T01',json={'enabled':True});login(c,'WH-O01-T01')
    for team in ['all','WH-O01-T02']:
        assert c.post('/api/ai/report?team_id='+team+'&year=2026',json={'content':['descriptive']}).status_code==403
    assert not calls
    response=c.post('/api/ai/report?team_id=WH-O01-T01&year=2026',json={'content':['details']})
    assert response.status_code==200
    context=json.loads(calls[0]['input'])['report_context']
    assert 'statistical_evidence' not in json.dumps(context) and 'score_tests' not in json.dumps(context)

@pytest.mark.parametrize('failure',['fail','unknown','number'])
def test_provider_failures_unsupported_citations_and_fabricated_numbers_fail_without_writes(report_flow,failure):
    c,store,service,calls,queries,control=report_flow
    control[failure]=True
    before=hashlib.sha256(store.path.read_bytes()).hexdigest()
    response=c.post('/api/ai/report?team_id=WH-O01-T01&year=2026',json={'content':['descriptive']})
    assert response.status_code==503 and len(calls)==1
    assert hashlib.sha256(store.path.read_bytes()).hexdigest()==before


def test_new_progress_invalidates_memory_cache(report_flow):
    c,store,service,calls,queries,control=report_flow
    query='/api/ai/report?team_id=WH-O01-T01&year=2026';body={'content':['descriptive']}
    assert c.post(query,json=body).status_code==200
    item=next(i for i in repository().analysis('WH-O01-T01',2026)['inventory'] if i['counts_toward_progress'])
    store.update_detection(item['id'],'WH-O01-T01',2026,'coordinator',addressed=True)
    assert not c.post(query,json=body).json()['cached'] and len(calls)==2


def test_model_change_invalidates_report_memory_cache(report_flow,monkeypatch):
    c,store,service,calls,queries,control=report_flow
    query='/api/ai/report?team_id=WH-O01-T01&year=2026';body={'content':['descriptive']}
    assert c.post(query,json=body).status_code==200 and len(calls)==1
    monkeypatch.setattr(module,'GENERATION_MODEL','gpt-5.4-cache-test')
    result=c.post(query,json=body)
    assert result.status_code==200 and not result.json()['cached'] and len(calls)==2
    assert calls[-1]['model']=='gpt-5.4-cache-test'


def test_report_narrative_projection_removes_duplicate_exhibits_not_source_records():
    from iq12.ai.reports import narrative_context
    source={'scope':{'year':2026},'selected_content':['details','feedback','questions'],
        'evidence':[{'id':'one','category':'details','label':'Unique Q01 Q02','data':{
            'questions':{'Q01':'Expectations','Q02':'Resources'},'scores':{'Q01':{'gap':-.123456789}},
            'edges':[{'a':'Q01','b':'Q02','team_r':.123456789,'benchmark_r':.987654321,'difference':-.864197532}],
            'score_tests':{'Q01':{'p_value':.001}},'statistical_evidence':{'raw_fisher_p_value':.0001}}},
            {'id':'two','category':'feedback','label':'Saved note','data':{'notes':[{'text':'Exact full saved observation','saved_at':'original date'}]}},
            {'id':'three','category':'questions','label':'Saved questions','data':{'suggested_questions':['Original saved question?']}}]}
    original=json.dumps(source,sort_keys=True);compact=narrative_context(source)
    assert [e['id'] for e in compact['evidence']]==['one','two','three']
    assert compact['evidence'][0]['data']['edges'][0]==['Q01','Q02',.123456789,.987654321]
    assert compact['evidence'][1:]==source['evidence'][1:]
    assert compact['survey_items']=={'Q01':'Expectations','Q02':'Resources'}
    assert json.dumps(source,sort_keys=True)==original


def test_unique_report_overview_receives_associations_not_a_score_contrast(report_flow):
    c,store,service,calls,queries,control=report_flow
    response=c.post('/api/ai/report?team_id=WH-O01-T01&year=2026',json={'content':['relationships']})
    assert response.status_code==200
    ctx=json.loads(calls[0]['input'])['report_context']
    unique=next(e['data'] for e in ctx['evidence'] if e['data'].get('type')=='Unique Relationship')
    assert set(unique['association_comparison'])=={'team_r','benchmark_r','difference'}
    assert 'score_directions' not in unique
    assert 'association_comparison' in calls[0]['instructions']


def test_real_report_unique_score_conflation_is_rejected_without_changing_detector():
    from iq12.ai.reports import validate_report_meaning
    with pytest.raises(AIUnavailable,match='confused Unique'):
        validate_report_meaning('A set of unique relationships highlights contrasts where one item is relatively above benchmark while a paired item is relatively below.')
    validate_report_meaning('Unique Relationships identify differences in correlation relative to the healthcare benchmark.')
    validate_report_meaning('Unique Relationships are not defined by above- or below-benchmark score contrasts.')


def test_report_relationship_mentions_must_match_cited_findings_not_an_inventory_dump():
    from iq12.ai.reports import validate_relationship_references
    entry={'data':{'questions':{'Q00':'satisfaction','Q03':'strengths','Q07':'voice'}}}
    validate_relationship_references('Q00–Q03–Q07 is the selected connected cluster.',[entry])
    validate_relationship_references('Q00/Q07 belongs to that same cluster.',[entry])
    with pytest.raises(AIUnavailable,match='outside its cited'):
        validate_relationship_references('Other pairs include Q01/Q04 and Q02/Q05.',[entry])
    with pytest.raises(AIUnavailable,match='organization report'):
        validate_relationship_references('Team network: Q00/Q03.',[entry],organization=True)


def test_known_named_relationships_get_exact_internal_provenance_but_unknowns_fail():
    from iq12.ai.reports import bind_named_relationships,ReportSection,exclude_unselected_absence_statements
    entries={str(i):{'category':'relationships','data':{'questions':qs}} for i,qs in enumerate([['Q00','Q07'],['Q01','Q03'],['Q07','Q11'],['Q07','Q12']])}
    section=ReportSection(category='relationships',heading='Associations',paragraphs=['Q00/Q07, Q07/Q11 and Q07/Q12 differ from benchmark.'],bullets=[],evidence_ids=['0','1'],source_ids=[])
    bind_named_relationships(section.paragraphs,section,entries,1)
    assert section.evidence_ids==['0','1','2','3']
    with pytest.raises(AIUnavailable,match='unknown or ambiguously'):
        bind_named_relationships(['Q02/Q04.'],section,entries,1)
    assert exclude_unselected_absence_statements(['A valid relationship explanation.','The supplied evidence does not include manager-recorded addressed status.'],['relationships'])==['A valid relationship explanation.']
    assert exclude_unselected_absence_statements(['No saved notes available.'],['feedback'])==['No saved notes available.']
    assert exclude_unselected_absence_statements(['No saved notes available.'],['descriptive'])==[]
    assert exclude_unselected_absence_statements(['Recorded progress is shown.'],['descriptive'])==['Recorded progress is shown.']


def test_report_inline_known_citation_keeps_readable_reference_and_source_metadata(report_flow,monkeypatch):
    c,store,service,calls,queries,control=report_flow
    original=module.azure_client
    def client_with_inline():
        client=original();create=client.responses.create
        def inline(**kwargs):
            response=create(**kwargs);payload=json.loads(response.output_text)
            payload['sections'][0]['source_ids']=[]
            payload['sections'][0]['paragraphs'][0]+=' 15741aab62a1-p1-c0'
            response.output_text=json.dumps(payload);return response
        client.responses.create=inline;return client
    monkeypatch.setattr(module,'azure_client',client_with_inline)
    response=c.post('/api/ai/report?team_id=WH-O01-T01&year=2026',json={'content':['relationships']})
    assert response.status_code==200
    section=response.json()['sections'][0]
    assert '15741aab62a1-p1-c0' not in section['paragraphs'][0]
    assert 'Gallup: Elements of Engagement' in section['paragraphs'][0]
    assert section['citations'][0]['source_id']=='15741aab62a1'


@pytest.mark.parametrize('pages',[2,6])
@pytest.mark.parametrize('cite_all',[False,True])
def test_two_and_six_page_reports_accept_more_than_eight_supported_relationships(report_flow,monkeypatch,pages,cite_all):
    """Reproduce both count-cap failures, without a new Azure request."""
    c,store,service,calls,queries,control=report_flow
    original=module.azure_client
    used=[]
    def many_supported():
        client=original();create=client.responses.create
        def response(**kwargs):
            answer=create(**kwargs);payload=json.loads(answer.output_text)
            context=json.loads(kwargs['input'])['report_context']
            items=[e for e in context['evidence'] if e['category']=='relationships' and e['data'].get('type')=='Unique Relationship'][:12]
            assert len(items)>8
            used.extend(e['label'] for e in items)
            section=next(s for s in payload['sections'] if s['category']=='relationships')
            section['paragraphs']=['These supplied associations differ from the benchmark: '+', '.join('/'.join(e['data']['questions']) for e in items)+'.']
            section['evidence_ids']=[e['id'] for e in (items if cite_all else items[:1])]
            assert kwargs['text']['format']['schema']['$defs']['ReportSection']['properties']['evidence_ids']['maxItems']>=len(items)
            answer.output_text=json.dumps(payload);return answer
        client.responses.create=response;return client
    monkeypatch.setattr(module,'azure_client',many_supported)
    before=hashlib.sha256(store.path.read_bytes()).hexdigest()
    response=c.post('/api/ai/report?team_id=WH-O01-T01&year=2026',json={'pages':pages,'audience':'myself','content':['descriptive','relationships','details','questions','feedback']})
    assert response.status_code==200,response.json()
    section=next(s for s in response.json()['sections'] if s['category']=='relationships')
    assert {e['label'] for e in section['evidence']}==set(used)
    assert response.json()['target_pages']==pages
    assert len(calls)==1 and hashlib.sha256(store.path.read_bytes()).hexdigest()==before
