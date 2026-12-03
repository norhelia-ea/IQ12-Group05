import pytest
from pydantic import ValidationError
from iq12.ai.service import GeneratedDetails, facts_for, response_format
from iq12.ai.model import GENERATION_MODEL
from iq12.ai.rag import extract_chunks, source_records

def test_exactly_three_suggestions_contract():
    valid=dict(what_it_means='An exploratory pattern.',why_it_matters='Context matters for interpretation.',potential_impact='Further conversation may clarify experiences.',questions=['First?','Second?','Third?'],source_ids=['source'])
    assert len(GeneratedDetails(**valid).questions)==3
    with pytest.raises(ValidationError):GeneratedDetails(**{**valid,'questions':['One?']})

def test_curated_corpus_is_real_page_preserving_and_excludes_course_material():
    assert all('Management Consulting' not in s['path'] for s in source_records())
    chunks=extract_chunks()
    assert len(chunks)>30
    assert all(c['page']>=1 and c['source_id'] and len(c['text'])>=80 for c in chunks)
    assert len({c['id'] for c in chunks})==len(chunks)

def test_ai_facts_include_existing_welch_evidence_without_raw_employee_responses():
    item={'id':'x','type':'Score Difference','team_id':'a','year':2026,'questions':['Q00'],'edges':[],
          'scores':{'Q00':{'team_mean':3,'benchmark_mean':4,'gap':-1,'team_n':50,'benchmark_n':20000,'p_value':.001,'evidence_tier':.05}}}
    facts=facts_for(item)
    assert facts['scores']['Q00']['welch_p_value'] == .001
    assert facts['scores']['Q00']['score_difference_qualified'] is True
    assert 'evidence_tier' not in facts['scores']['Q00']

def test_unique_mean_direction_is_separate_from_welch_qualification():
    item={'id':'u','type':'Unique Relationship','team_id':'a','year':2026,'questions':['Q03','Q07'],'edges':[],
          'scores':{'Q03':{'team_mean':3.4,'benchmark_mean':3.6,'gap':-.2,'team_n':50,'benchmark_n':20000,'p_value':.16},
                    'Q07':{'team_mean':3.8,'benchmark_mean':3.5,'gap':.3,'team_n':50,'benchmark_n':20000,'p_value':.01}}}
    scores=facts_for(item)['scores']
    assert scores['Q03']['gap']<0 and scores['Q03']['score_difference_qualified'] is False
    assert scores['Q07']['gap']>0 and scores['Q07']['score_difference_qualified'] is True

def test_score_analysis_facts_keep_existing_cache_contract():
    item={'id':'n','type':'Score Analysis','team_id':'a','year':2026,'questions':['Q00'],'edges':[],
          'scores':{'Q00':{'team_mean':3,'benchmark_mean':4,'gap':-1,'team_n':50,'benchmark_n':20000,'p_value':.001}}}
    assert facts_for(item)['scores']['Q00']=={'team_mean':3,'benchmark_mean':4,'gap':-1,'team_n':50,'benchmark_n':20000}

def test_prior_details_caches_are_preserved_but_not_reused_for_revised_prompt(tmp_path):
    import hashlib,json
    from iq12.storage import Store
    from iq12.ai.service import AIService,DETAILS_PROMPT_VERSION
    from iq12.contracts import V2_POLICY_VERSION
    assert DETAILS_PROMPT_VERSION.startswith('19.22-')
    item={'id':'x','type':'Unique Relationship','team_id':'a','year':2026,'questions':['Q03','Q07'],'edges':[],
          'scores':{'Q03':{'team_mean':3.4,'benchmark_mean':3.6,'gap':-.2,'team_n':50,'benchmark_n':20000,'p_value':.16},
                    'Q07':{'team_mean':3.8,'benchmark_mean':3.5,'gap':.3,'team_n':50,'benchmark_n':20000,'p_value':.01}}}
    service=AIService(Store(tmp_path/'prompt-cache.sqlite3'))
    service.retriever.loaded=True
    service.retriever.fingerprint='fixture-corpus'
    old_facts=facts_for(item)
    for score in old_facts['scores'].values():
        score.pop('welch_p_value')
        score.pop('score_difference_qualified')
    old_input={'facts':old_facts,'feedback':'','corpus':'fixture-corpus','prompt_version':'19.15-contextual-fewshot',
               'model':GENERATION_MODEL,'qualification_policy':V2_POLICY_VERSION}
    old_key=hashlib.sha256(json.dumps(old_input,sort_keys=True).encode()).hexdigest()
    previous={'what_it_means':'Preserved original output'}
    service.store.save_generation(old_key,'a',2026,'x',previous)
    prior_input={**old_input,'facts':facts_for(item),'prompt_version':'19.16-evaluation3-refined'}
    prior_key=hashlib.sha256(json.dumps(prior_input,sort_keys=True).encode()).hexdigest()
    service.store.save_generation(prior_key,'a',2026,'x',previous)
    recent_input={**old_input,'facts':facts_for(item),'prompt_version':'19.17-shared-dynamics-questions'}
    recent_key=hashlib.sha256(json.dumps(recent_input,sort_keys=True).encode()).hexdigest()
    service.store.save_generation(recent_key,'a',2026,'x',previous)
    intermediate_input={**old_input,'facts':facts_for(item),'prompt_version':'19.18-shared-dynamics-questions'}
    intermediate_key=hashlib.sha256(json.dumps(intermediate_input,sort_keys=True).encode()).hexdigest()
    service.store.save_generation(intermediate_key,'a',2026,'x',previous)
    last_input={**old_input,'facts':facts_for(item),'prompt_version':'19.19-shared-dynamics-questions'}
    last_key=hashlib.sha256(json.dumps(last_input,sort_keys=True).encode()).hexdigest()
    service.store.save_generation(last_key,'a',2026,'x',previous)
    baseline_input={**old_input,'facts':facts_for(item),'prompt_version':'19.20-shared-dynamics-questions'}
    baseline_key=hashlib.sha256(json.dumps(baseline_input,sort_keys=True).encode()).hexdigest()
    service.store.save_generation(baseline_key,'a',2026,'x',previous)
    assert service.cache_key(item,'')!=old_key
    assert service.cache_key(item,'')!=prior_key
    assert service.cache_key(item,'')!=recent_key
    assert service.cache_key(item,'')!=intermediate_key
    assert service.cache_key(item,'')!=last_key
    assert service.cache_key(item,'')!=baseline_key
    assert service.cached_details(item,'') is None
    assert service.store.cached(old_key)==previous
    assert service.store.cached(prior_key)==previous
    assert service.store.cached(recent_key)==previous
    assert service.store.cached(intermediate_key)==previous
    assert service.store.cached(last_key)==previous
    assert service.store.cached(baseline_key)==previous

def test_provider_schema_constrains_citations_to_exact_passages():
    fmt=response_format(GeneratedDetails,[{'id':'doc-p1-c0'},{'id':'doc-p2-c0'}],'test')
    assert fmt['strict'] is True
    assert fmt['schema']['additionalProperties'] is False
    assert fmt['schema']['properties']['source_ids']['items']['enum']==['doc-p1-c0','doc-p2-c0']
    assert fmt['schema']['properties']['questions']['minItems']==3
    assert fmt['schema']['properties']['questions']['maxItems']==3

def test_cached_generation_needs_no_live_client(tmp_path,monkeypatch):
    from iq12.storage import Store
    from iq12.ai.service import AIService
    import iq12.ai.service as module
    import hashlib,json
    item={'id':'x','type':'Score Difference','team_id':'a','year':2026,'questions':['Q00'],'edges':[],
          'scores':{'Q00':{'team_mean':3,'benchmark_mean':4,'gap':-1,'team_n':50,'benchmark_n':20000}}}
    service=AIService(Store(tmp_path/'cache.sqlite3'))
    service.retriever.loaded=True
    service.retriever.fingerprint='fixture-corpus'
    from iq12.contracts import V2_POLICY_VERSION
    key=hashlib.sha256(json.dumps({'facts':facts_for(item),'feedback':'','corpus':'fixture-corpus','prompt_version':module.DETAILS_PROMPT_VERSION,'model':GENERATION_MODEL,'qualification_policy':V2_POLICY_VERSION},sort_keys=True).encode()).hexdigest()
    payload={'what_it_means':'Offline test cache fixture','questions':['A?','B?','C?']}
    service.store.save_generation(key,'a',2026,'x',payload)
    def forbidden():raise AssertionError('Cached generation must not construct a network client')
    monkeypatch.setattr(module,'azure_client',forbidden)
    assert service.cached_details(item,'')['cached'] is True
    assert service.cached_details(item,'Different feedback') is None
    assert service.generate(item,'')['cached'] is True

def test_chat_passage_ids_become_readable_citations_without_losing_text():
    from iq12.ai.service import chat_presentation
    sources = [{'id':'15741aab62a1-p2-c0','title':'Gallup: Effective Team Conversations','page':2,'source_id':'15741aab62a1'}]
    answer = 'First paragraph.\n\nSources: `15741aab62a1-p2-c0`.\nFinal sentence remains readable.'
    shown = chat_presentation(answer, sources)
    assert '15741aab62a1-p2-c0' not in shown['answer']
    assert 'Gallup: Effective Team Conversations · p. 2' in shown['answer']
    assert shown['answer'].endswith('Final sentence remains readable.')
    assert '\n\n' in shown['answer']
    assert shown['citations'] == sources
    missing = chat_presentation('Sources: 000000000000-p99-c0', sources)
    assert missing == {'answer':'Sources: Reference unavailable', 'citations':[]}


def test_chat_places_verified_bibliography_only_in_sources():
    from iq12.ai.service import chat_body_without_reference_labels, chat_presentation
    source = {'id':'15741aab62a1-p2-c0','title':'Project reference: Q12 engagement background',
              'page':7,'source_id':'15741aab62a1'}
    shown = chat_presentation('A useful conversation can explore this [15741aab62a1-p2-c0]. '
                              'See Project Reference, page 7.', [source])
    body = chat_body_without_reference_labels(shown['answer'], shown['citations'])
    assert body == 'A useful conversation can explore this.'
    assert shown['citations'] == [source]
    assert chat_body_without_reference_labels('Keep [the team] involved.', [source]) == 'Keep [the team] involved.'


def test_concatenated_passage_ids_keep_both_source_citations():
    from iq12.ai.service import PASSAGE_ID, chat_body_without_reference_labels, chat_presentation
    sources = [
        {'id':'9eab48b6f826-p7-c0','title':'Project reference: Q12 engagement background',
         'page':7,'source_id':'9eab48b6f826'},
        {'id':'4f4a9325c062-p2-c0','title':'Gallup: Interpreting Your Engagement Results',
         'page':2,'source_id':'4f4a9325c062'},
    ]
    answer = 'Use conversations to understand what is behind the scores.9eab48b6f826-p7-c04f4a9325c062-p2-c0'
    assert PASSAGE_ID.findall(answer) == [s['id'] for s in sources]
    shown = chat_presentation(answer, sources)
    assert shown['citations'] == sources
    assert '9eab48b6f826' not in shown['answer']
    assert '4f4a9325c062' not in shown['answer']
    assert chat_body_without_reference_labels(shown['answer'], shown['citations']) == \
        'Use conversations to understand what is behind the scores.'


def test_saved_chat_with_concatenated_passage_ids_displays_titles_without_database_changes(tmp_path):
    from iq12.ai.service import AIService
    from iq12.storage import Store
    source = {'id':'9eab48b6f826-p7-c0','title':'Project reference: Q12 engagement background',
              'page':7,'source_id':'9eab48b6f826'}
    other = {'id':'4f4a9325c062-p2-c0','title':'Gallup: Interpreting Your Engagement Results',
             'page':2,'source_id':'4f4a9325c062'}
    raw = 'The result is a starting point.9eab48b6f826-p7-c04f4a9325c062-p2-c0'
    store = Store(tmp_path/'history.sqlite3')
    store.save_messages('nursing',2026,'finding','Explain this',raw)
    service = AIService(store)
    service.retriever.loaded = True
    service.retriever.chunks = [source, other]
    shown = service.history('nursing',2026,'finding')[-1]
    assert shown['content'] == 'The result is a starting point.'
    assert shown['citations'] == [source, other]
    assert store.history('nursing',2026,'finding')[-1]['content'] == raw


def test_v1_cache_is_preserved_but_not_presented_as_v2_output(tmp_path, monkeypatch):
    import hashlib,json
    from iq12.storage import Store
    from iq12.ai.service import AIService
    import iq12.ai.service as module
    item={'id':'x','type':'Score Difference','team_id':'a','year':2026,'questions':['Q00'],'edges':[],
          'scores':{'Q00':{'team_mean':3,'benchmark_mean':4,'gap':-1,'team_n':50,'benchmark_n':20000}}}
    service=AIService(Store(tmp_path/'legacy-cache.sqlite3'))
    service.retriever.loaded=True
    service.retriever.fingerprint='fixture-corpus'
    old_key=hashlib.sha256(json.dumps({'facts':facts_for(item),'feedback':'','corpus':'fixture-corpus','prompt_version':'2','model':'gpt-5-mini'},sort_keys=True).encode()).hexdigest()
    old_output={'what_it_means':'Original v1 explanation','questions':['A?','B?','C?']}
    service.store.save_generation(old_key,'a',2026,'x',old_output)
    def forbidden(): raise AssertionError('Cache invalidation must never call the provider')
    monkeypatch.setattr(module, 'azure_client', forbidden)
    assert service.cached_details(item,'') is None
    assert service.store.cached(old_key)==old_output


def test_same_prompt_mini_cache_is_preserved_but_not_reused_as_gpt54(tmp_path, monkeypatch):
    import hashlib,json
    from iq12.storage import Store
    from iq12.ai.service import AIService
    import iq12.ai.service as module
    from iq12.contracts import V2_POLICY_VERSION
    item={'id':'x','type':'Score Difference','team_id':'a','year':2026,'questions':['Q00'],'edges':[],
          'scores':{'Q00':{'team_mean':3,'benchmark_mean':4,'gap':-1,'team_n':50,'benchmark_n':20000}}}
    service=AIService(Store(tmp_path/'model-cache.sqlite3'))
    service.retriever.loaded=True
    service.retriever.fingerprint='fixture-corpus'
    mini_key=hashlib.sha256(json.dumps({'facts':facts_for(item),'feedback':'','corpus':'fixture-corpus',
        'prompt_version':module.DETAILS_PROMPT_VERSION,'model':'gpt-5-mini',
        'qualification_policy':V2_POLICY_VERSION},sort_keys=True).encode()).hexdigest()
    old_output={'what_it_means':'Historical mini output','questions':['A?','B?','C?'],'model':'gpt-5-mini'}
    service.store.save_generation(mini_key,'a',2026,'x',old_output)
    monkeypatch.setattr(module,'azure_client',lambda:(_ for _ in ()).throw(AssertionError('No provider expected')))
    assert service.cached_details(item,'') is None
    assert service.store.cached(mini_key)==old_output

def test_legacy_chat_history_is_preserved_and_presented_without_network(tmp_path, monkeypatch):
    import sqlite3
    from iq12.storage import Store
    from iq12.ai.service import AIService
    import iq12.ai.service as module
    path = tmp_path/'legacy.sqlite3'
    # Simulate the old database, before citation persistence existed.
    with sqlite3.connect(path) as db:
        db.execute('CREATE TABLE messages (id INTEGER PRIMARY KEY, team_id TEXT, year INTEGER, finding_id TEXT, role TEXT, content TEXT, created_at TEXT)')
        db.execute('INSERT INTO messages VALUES (1,?,?,?,?,?,?)', ('a',2026,'finding','assistant','Sources: 15741aab62a1-p2-c0','original timestamp'))
    store = Store(path)
    service = AIService(store)
    source = {'id':'15741aab62a1-p2-c0','title':'Gallup: Team Conversations','page':2,'source_id':'15741aab62a1'}
    service.retriever.loaded = True
    service.retriever.chunks = [source]
    def forbidden():raise AssertionError('Displaying history must never construct an Azure client')
    monkeypatch.setattr(module, 'azure_client', forbidden)
    shown = service.history('a', 2026, 'finding')
    assert shown[0]['content'] == ''
    assert shown[0]['citations'] == [source]
    assert shown[0]['id'] == 1 and shown[0]['created_at'] == 'original timestamp'
    assert store.history('a',2026,'finding')[0]['content'] == 'Sources: 15741aab62a1-p2-c0'
    assert service.history('b',2026,'finding') == []
    store.save_messages('a',2026,'finding','A follow-up','A new answer', [source])
    restored = AIService(Store(path)).history('a',2026,'finding')
    assert len(restored) == 3
    assert restored[-1]['citations'] == [source]

def test_history_remains_readable_when_local_index_is_unavailable(tmp_path, monkeypatch):
    from iq12.storage import Store
    from iq12.ai.service import AIService
    from iq12.ai.client import AIUnavailable
    store = Store(tmp_path/'chat.sqlite3')
    store.save_messages('a',2026,'finding','Original question','Retained answer. Source: 15741aab62a1-p2-c0')
    service = AIService(store)
    def unavailable():raise AIUnavailable('Local index unavailable')
    monkeypatch.setattr(service.retriever, 'load', unavailable)
    history = service.history('a',2026,'finding')
    assert history[0]['content'] == 'Original question'
    assert history[1]['content'] == 'Retained answer. Source: Reference unavailable'

def test_chat_presents_metadata_and_persists_citations_without_changing_provider_request(tmp_path, monkeypatch):
    import json
    from types import SimpleNamespace
    from iq12.storage import Store
    from iq12.ai.service import AIService
    import iq12.ai.service as module
    store = Store(tmp_path/'chat.sqlite3')
    service = AIService(store)
    source = {'id':'15741aab62a1-p2-c0','title':'Gallup: Team Conversations','page':2,'source_id':'15741aab62a1'}
    raw_answer = 'Ask about different experiences.\n\nSources: 15741aab62a1-p2-c0'
    requests = []
    def create(**kwargs):
        requests.append(kwargs)
        return SimpleNamespace(status='completed', output_text=json.dumps({'answer':raw_answer,'source_ids':[source['id']]}))
    provider = SimpleNamespace(responses=SimpleNamespace(create=create), close=lambda:None)
    monkeypatch.setattr(module, 'azure_client', lambda:provider)
    monkeypatch.setattr(module, 'protect_text', lambda text:text)
    monkeypatch.setattr(service, 'chat_context', lambda item,feedback,message,history:({'analytical_facts':{}},[source]))
    result = service.chat({'team_id':'a','year':2026,'id':'finding'}, '', 'How can I begin?')
    assert result['answer'] == 'Ask about different experiences.'
    assert result['citations'] == [source]
    assert result['model'] == GENERATION_MODEL
    persisted = store.history('a',2026,'finding')
    assert persisted[-1]['content'] == raw_answer
    assert persisted[-1]['citations'] == [source]
    assert len(requests) == 1 and requests[0]['model'] == GENERATION_MODEL
    assert requests[0]['max_output_tokens'] == 3000
