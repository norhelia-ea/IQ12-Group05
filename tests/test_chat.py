"""Offline request-contract and conversation tests; never call Azure or Keychain."""
import json
from types import SimpleNamespace

import pytest

from iq12.ai import service as module
from iq12.ai.client import AIUnavailable
from iq12.ai.service import AIService, ChatAnswer, response_format, social_only
from iq12.ai.model import GENERATION_MODEL
from iq12.storage import Store


@pytest.fixture
def conversation(tmp_path, monkeypatch):
    service = AIService(Store(tmp_path / 'chat.sqlite3'))
    item = {'id':'finding', 'type':'Score Difference', 'team_id':'a', 'team_name':'Nursing',
            'year':2026, 'questions':['Q00'], 'selected_question':'Q00', 'edges':[],
            'scores':{'Q00':{'team_mean':4.05,'benchmark_mean':3.45,'gap':.60,'team_n':220,'benchmark_n':20069}}}
    source = {'id':'15741aab62a1-p2-c0','source_id':'15741aab62a1','title':'Team Conversations','page':2,'text':'Use open-ended questions without assuming the cause.'}
    requests, queries = [], []
    outputs = []
    def create(**kwargs):
        requests.append(kwargs)
        return SimpleNamespace(status='completed', output_text=json.dumps(outputs.pop(0)))
    def retrieve(query):
        queries.append(query)
        return [source]
    monkeypatch.setattr(module, 'protect_text', lambda text:text)
    monkeypatch.setattr(module, 'azure_client', lambda:SimpleNamespace(responses=SimpleNamespace(create=create),close=lambda:None))
    monkeypatch.setattr(service.retriever, 'retrieve', retrieve)
    return service,item,source,requests,queries,outputs


@pytest.mark.parametrize('message,expected', [('Hi!',True),(' HELLO IQ12 ',True),('Gracias.',True),('hi, why is my score lower?',False),('Thanks, but explain the correlation.',False),('What does that mean?',False)])
def test_only_pure_courtesy_skips_retrieval(message,expected):
    assert social_only(message) is expected


def test_greeting_uses_real_provider_path_without_retrieval_or_forced_citations(conversation):
    service,item,source,requests,queries,outputs = conversation
    outputs.append({'answer':'Hello! How can I help?', 'source_ids':[]})
    result = service.chat(item,'','hi')
    assert queries == []
    assert result['citations'] == []
    assert result['model'] == GENERATION_MODEL
    assert len(requests) == 1  # Greeting text comes from the provider, not a canned branch.
    request = requests[0]
    assert request['input'][-1] == {'role':'user','content':'hi'}
    assert request['instructions'].startswith(module.CHAT_SYSTEM)
    assert 'REPLY_MODE: conversation' in request['instructions']
    context = json.loads(request['input'][0]['content'].split('\n',1)[1])
    assert context['selected_scope'] == {'team_id':'a','team_name':'Nursing','year':2026,'question':'Q00','detection_id':'finding','detection_type':'Score Difference'}
    schema = request['text']['format']['schema']['properties']['source_ids']
    assert schema['maxItems'] == 0 and 'enum' not in schema['items']
    assert [m['role'] for m in service.store.history('a',2026,'finding')] == ['user','assistant']


def test_statistical_question_and_followup_use_latest_message_and_scoped_history(conversation):
    service,item,source,requests,queries,outputs = conversation
    outputs.extend([
        {'answer':'Your score is 4.05 versus 3.45. Ask about experiences without assuming a cause.', 'source_ids':[source['id']]},
        {'answer':'What experiences have shaped how you feel about working here?', 'source_ids':[]},
    ])
    service.store.save_messages('other-team',2026,'finding','Unrelated private question','Unrelated answer')
    question = 'What does the Q00 score difference mean?'
    first = service.chat(item,'We have not discussed this yet.',question)
    followup = 'Turn that advice into one short opening question.'
    second = service.chat(item,'',followup)
    assert first['citations'][0]['title'] == source['title']
    assert second['citations'] == []
    assert len(queries) == 1 and question in queries[0]  # Rephrasing uses history, not a fresh embedding.
    turns = requests[1]['input']
    assert [m['role'] for m in turns] == ['user','user','assistant','user']
    assert turns[1]['content'] == question
    assert turns[2]['content'] == first['answer']
    assert turns[-1]['content'] == followup
    assert 'Unrelated private question' not in json.dumps(turns)
    assert len(service.store.history('a',2026,'finding')) == 4
    assert all(r['model'] == GENERATION_MODEL and r['max_output_tokens'] == 3000 for r in requests)


def test_recent_history_is_bounded_without_deleting_saved_messages(conversation):
    service,item,source,requests,queries,outputs = conversation
    for i in range(12):
        service.store.save_messages('a',2026,'finding',f'question {i}',f'answer {i}')
    outputs.append({'answer':'Hello! How can I help?', 'source_ids':[]})
    service.chat(item,'','hi')
    turns = requests[0]['input']
    assert len(turns) == 22  # Context, ten complete exchanges, latest user message.
    assert turns[1]['content'] == 'question 2'
    assert turns[-2]['content'] == 'answer 11'
    assert len(service.store.history('a',2026,'finding')) == 26


def test_invalid_citation_does_not_save_an_answer(conversation):
    service,item,source,requests,queries,outputs = conversation
    outputs.append({'answer':'Unsupported claim.', 'source_ids':['unknown-passage']})
    with pytest.raises(AIUnavailable,match='validation'):
        service.chat(item,'','What does this finding mean?')
    assert service.store.history('a',2026,'finding') == []


def test_no_sources_schema_is_valid_for_short_conversational_replies():
    schema = response_format(ChatAnswer, [], 'chat')['schema']
    assert schema['properties']['source_ids']['maxItems'] == 0
    assert ChatAnswer(answer='Hello!',source_ids=[]).answer == 'Hello!'
