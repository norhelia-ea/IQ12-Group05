"""Definitive prompt Phase 1: offline guards and exact compatibility, no GWU."""
import hashlib,json
from pathlib import Path
import pytest
from iq12.ai import service as module
from iq12.ai.quality import validate_evidence_language,validate_detection_presentation,detection_quality_metrics,question_plan
from iq12.ai.client import AIUnavailable
from iq12.storage import Store
from iq12.contracts import V2_POLICY_VERSION
from iq12.ai.model import GENERATION_MODEL


@pytest.fixture(autouse=True)
def no_credentials(monkeypatch):
    monkeypatch.setattr('iq12.ai.client.credential',lambda:None)
    monkeypatch.setattr(module,'DEFINITIVE_DETAILS_ENABLED',True)


def prose(text='A conversation could help identify which practices employees value.'):
    return dict(what_it_means='The supplied ratings vary together.',why_it_matters='The manager can explore these specific experiences.',potential_impact=text,questions=['When do you feel heard at work?','What practice would you retain?','Where do you see opportunities to learn?'])


@pytest.mark.parametrize('text',[
 'These practices may be driving higher satisfaction scores.',
 'These practices may contribute to higher satisfaction.',
 'A conversation may help learn which practices produce both satisfaction and the sense of being heard.',
 'Those experiences could influence satisfaction.',
 'These interventions might lead to improved scores.',
 'Those routines may result in higher satisfaction.',
 'These combinations are shaping satisfaction; this does not prove causation.',
])
def test_causal_claim_not_excused_by_hedging_or_later_disclaimer(text):
    with pytest.raises(AIUnavailable,match='causal'):
        validate_evidence_language(prose(text),expanded=True)


@pytest.mark.parametrize('text',[
 'Practices in how the team listens may help explain these ratings; this needs to be explored with employees.',
 'Conversations could help identify which practices employees value.',
 'The analysis does not establish that practices drive higher satisfaction.',
])
def test_exploratory_manager_actions_and_explicit_denials_pass(text):
    validate_evidence_language(prose(text),expanded=True)


@pytest.mark.parametrize('word',['me','my','we','us','our','I'])
def test_first_person_questions_rejected_for_details_only(word):
    with pytest.raises(AIUnavailable):module.validate_question_framing([f'What would you like {word} to understand?'],strict=True)


def test_score_analysis_framing_remains_compatible():
    module.validate_question_framing(['What would you like me to understand?'])
    with pytest.raises(AIUnavailable):module.validate_question_framing(['What would you like me to understand?'],strict=True)


@pytest.mark.parametrize('text',['What could you learn?','A conversation could help your team.'])
def test_potential_impact_addresses_reader_directly(text):
    validate_detection_presentation(prose(text))


@pytest.mark.parametrize('text',['The manager could explore this.','This can support the manager\'s decision.'])
def test_potential_impact_does_not_call_reader_manager(text):
    with pytest.raises(AIUnavailable):validate_detection_presentation(prose(text))


@pytest.mark.parametrize('question',['Experience: What do you notice?','**Priority:** What do you value?','1. What do you value?'])
def test_questions_are_plain_text_without_titles(question):
    p=prose();p['questions'][0]=question
    with pytest.raises(AIUnavailable):validate_detection_presentation(p)


def test_screening_metrics_report_without_rejecting_or_rewriting():
    p=prose();p['questions']=['What do you value?', 'When staffing is short, what situations do you want your manager to understand about your experience at work?', 'Where do you feel heard?']
    original=json.dumps(p,sort_keys=True)
    metrics=detection_quality_metrics(p)
    assert metrics['question_length_ratio']>1.5 and metrics['situation_terms_without_notes']==[2]
    assert detection_quality_metrics(p,has_manager_notes=True)['situation_terms_without_notes']==[]
    assert json.dumps(p,sort_keys=True)==original


def _assert_notes_compatibility(tmp_path):
    baseline=json.loads((Path(__file__).parent/'fixtures/definitive_notes_compatibility.json').read_text())
    assert module.NOTES_PROMPT_VERSION.startswith('20-')
    assert 'nearest hundredth' in module.NOTES_SYSTEM
    assert 'never repeat the\nfull survey statement' in module.NOTES_SYSTEM
    engine=module.AIService(Store(tmp_path/'compat.sqlite3'))
    fixture={'id':'compat-p1-c0','source_id':'compat','page':1,'title':'Compatibility fixture','text':'A fixed local passage for before/after context equivalence.'}
    engine.retriever.retrieve=lambda *args,**kwargs:[fixture]
    module.protect_text.__globals__['credential']=lambda:None
    engine.retriever.loaded=True;engine.retriever.fingerprint='fixed-corpus'
    for saved in baseline['contexts'].values():
        item=saved['item']
        assert engine.context(item,'',task='notes')[0]==saved['context']
        current_input={'facts':module.facts_for(item),'feedback':'','corpus':'fixed-corpus','prompt_version':module.SCORE_ANALYSIS_CACHE_VERSION,'model':GENERATION_MODEL,'qualification_policy':V2_POLICY_VERSION}
        expected=hashlib.sha256(json.dumps(current_input,sort_keys=True).encode()).hexdigest()
        assert engine.cache_key(item,'')==expected
        assert engine.context(item,'',task='notes')[0]['interpretation_contract']['required_relationship_statement']=='No relationship detection supplied.'


def test_updated_notes_prompt_all_five_contexts_and_cache_keys_are_profile_independent(tmp_path):
    import os,subprocess,sys
    code="import sys,runpy; from pathlib import Path; sys.path[:0]=['backend','.']; from iq12 import config; config.RUNTIME=Path(sys.argv[1]); module=runpy.run_path('tests/test_definitive_details.py'); module['_assert_notes_compatibility'](Path(sys.argv[1]))"
    for profile in ['current','definitive-phase1']:
        subprocess.run([sys.executable,'-B','-c',code,str(tmp_path)],check=True,
            cwd=Path(__file__).resolve().parents[1],env={**os.environ,'IQ12_LOCAL_PROFILE':'validated-v2','IQ12_DETAILS_PROFILE':profile},capture_output=True,text=True)


def test_existing_guard_false_positive_is_not_silently_weakened():
    # Found during saved-output review. Preserve the old guard as required;
    # report the lexical limitation rather than asserting semantic certainty.
    with pytest.raises(AIUnavailable):
        validate_evidence_language(prose('A short conversation could explore which routines employees value rather than assigning causes.'),expanded=True)


def test_candidate_pool_not_three_mandatory_ordered_purposes():
    assert len(question_plan({'type':'Connected Strength','scores':{}}))==4
    assert len(question_plan({'type':'Connected Weakness','scores':{}}))==4


def test_context_uses_supplied_benchmark_label_and_illustrative_vocabulary_only(tmp_path,monkeypatch):
    engine=module.AIService(Store(tmp_path/'context.sqlite3'))
    fixture={'id':'source','source_id':'s','page':1,'title':'Reference','text':'Listen to employees.'}
    monkeypatch.setattr(engine.retriever,'retrieve',lambda *args,**kwargs:[fixture])
    item={'id':'test','type':'Score Difference','questions':['Q05'],'team_id':'WH-O01-T01','team_name':'Nursing','year':2026,'edges':[], 'scores':{'Q05':{'team_mean':3.1,'benchmark_mean':3.5,'gap':-.4,'team_n':220,'benchmark_n':20069}}}
    c,_=engine.context(item,'A qualitative manager observation.')
    assert 'benchmark' not in c['measurement_limits']
    assert c['manager_notes']==c['manager_feedback']=='A qualitative manager observation.'
    assert c['team_context']['illustrative_vocabulary'][:3]==['patient care','shifts','handoffs']
    assert {'staffing capacity','workload','communication'} <= set(c['team_context']['hypothesis_topics'])
    supplied='Actual metadata label supplied by the caller'
    c,_=engine.context({**item,'benchmark_label':supplied},'')
    assert c['measurement_limits']['benchmark']==supplied
    assert c['team_context']['detection_type']=='Score Difference'
    assert len(c['analytical_facts']['questions'])==1


def _assert_candidate_generation(tmp_path):
    from types import SimpleNamespace
    baseline=json.loads((Path(__file__).parent/'fixtures/definitive_notes_compatibility.json').read_text())
    assert module.DEFINITIVE_DETAILS_ENABLED and module.DETAILS_PROMPT_VERSION.startswith('18.1-')
    assert 'Think like a statistical analyst' in module.SYSTEM
    assert 'No fixed order' in module.SYSTEM
    assert module.NOTES_PROMPT_VERSION.startswith('20-')
    module.protect_text.__globals__['credential']=lambda:None
    engine=module.AIService(Store(tmp_path/'candidate.sqlite3'))
    engine.retriever.loaded=True;engine.retriever.fingerprint='fixed-corpus'
    source={'id':'fixture-p1-c0','source_id':'fixture','title':'Offline fixture','page':1,'text':'Listen to employee experiences.'}
    engine.retriever.retrieve=lambda *a,**k:[source]
    item={**baseline['contexts']['Q00']['item'],'type':'Score Difference','id':'WH-O01-T01:2026:Score Difference:Q00','benchmark_label':'Supplied benchmark label'}
    output=prose();output.update(questions=[
        'What recent experience of working here stands out to you?',
        'Where does your experience of working here feel more positive or less positive?',
        'Which aspect of working here would you most want your manager to understand?'],source_ids=[source['id']])
    calls=[]
    def create(**kwargs):
        calls.append(kwargs)
        return SimpleNamespace(status='completed',output_text=json.dumps(output))
    module.azure_client=lambda:SimpleNamespace(responses=SimpleNamespace(create=create),close=lambda:None)
    key=engine.cache_key(item,'',note_ids=())
    previous_key=engine.cache_key(item,'',note_ids=(),prompt_version=module.NOTES_PROMPT_VERSION)
    assert key!=previous_key
    engine.store.save_generation(previous_key,item['team_id'],item['year'],item['id'],{'historical':'Preserved old cache'})
    assert engine.cached_details(item,'',note_ids=()) is None
    result=engine.generate(item,'',note_ids=())
    assert engine.store.snapshot(item['team_id'],item['year'],item['id'])['prompt_version']==module.DETAILS_PROMPT_VERSION
    assert engine.generate(item,'',note_ids=())['cached'] is True and len(calls)==1
    context=json.loads(calls[0]['input'].split('\nReturn ',1)[0])
    assert context['measurement_limits']['benchmark']=='Supplied benchmark label'
    assert len(context['question_plan'])==3 and context['manager_notes']==''
    output['questions'][0]='Tell me about your recent experience of working here?'
    with pytest.raises(AIUnavailable):engine.generate(item,'',refresh=True,note_ids=())
    assert len(calls)==2
    assert engine.store.snapshot(item['team_id'],item['year'],item['id'])['details']==result
    assert engine.store.cached(previous_key)=={'historical':'Preserved old cache'}


def test_candidate_profile_generation_fails_closed_and_preserves_old_cache(tmp_path):
    import os,subprocess,sys
    code="import sys,runpy; from pathlib import Path; sys.path[:0]=['backend','.']; from iq12 import config; config.RUNTIME=Path(sys.argv[1]); module=runpy.run_path('tests/test_definitive_details.py'); module['_assert_candidate_generation'](Path(sys.argv[1]))"
    subprocess.run([sys.executable,'-B','-c',code,str(tmp_path)],check=True,
        cwd=Path(__file__).resolve().parents[1],env={**os.environ,'IQ12_LOCAL_PROFILE':'validated-v2','IQ12_DETAILS_PROFILE':'definitive-phase1'},capture_output=True,text=True)
