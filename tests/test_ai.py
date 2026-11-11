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

def test_ai_facts_exclude_pvalues_tiers_and_raw_employee_responses():
    item={'id':'x','type':'Score Difference','team_id':'a','year':2026,'questions':['Q00'],'edges':[],
          'scores':{'Q00':{'team_mean':3,'benchmark_mean':4,'gap':-1,'team_n':50,'benchmark_n':20000,'p_value':.001,'evidence_tier':.05}}}
    facts=facts_for(item)
    assert 'p_value' not in facts['scores']['Q00']
    assert 'evidence_tier' not in facts['scores']['Q00']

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
    assert shown[0]['content'] == 'Sources: Gallup: Team Conversations · p. 2'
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
    assert result['answer'] == 'Ask about different experiences.\n\nSources: Gallup: Team Conversations · p. 2'
    assert result['citations'] == [source]
    assert result['model'] == GENERATION_MODEL
    persisted = store.history('a',2026,'finding')
    assert persisted[-1]['content'] == raw_answer
    assert persisted[-1]['citations'] == [source]
    assert len(requests) == 1 and requests[0]['model'] == GENERATION_MODEL
    assert requests[0]['max_output_tokens'] == 3000
