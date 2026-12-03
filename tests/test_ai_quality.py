"""Offline quality/request contracts. Provider fixtures are tests, never application fallbacks."""
import json
from copy import deepcopy
from types import SimpleNamespace
import numpy as np
import pytest
from iq12.ai import service as module
from iq12.ai.client import AIUnavailable
from iq12.ai.quality import (display_numbers,clean_chat_text,history_edit_only,
    question_plan,questions_redundant,validate_question_diversity)
from iq12.ai.rag import Retriever,filter_reference_passages
from iq12.ai.service import AIService,chat_presentation
from iq12.storage import Store
from test_api import client
from test_chat import conversation
from test_v2_notes import flow,generate,add_note

@pytest.mark.parametrize('value',['0.05','0.70','0.75','0.01'])
@pytest.mark.parametrize('punctuation',[',','.',')',';'])
def test_technical_constants_survive_punctuation(value,punctuation):
    for prefix in ['r > ','r ≤ ','alpha = ','α = ','p-value ','q = ','threshold of ','r greater than ']:
        text=prefix+value+punctuation
        assert display_numbers(text)==text


def test_correlations_pvalues_means_and_scientific_notation():
    text='Mean 4.056. Gap -0.004, r .719, p-value .00321; 1.25e-06, version 1.2.3.'
    assert display_numbers(text)=='Mean 4.1. Gap 0.0, r 0.72, p-value .00321; 1.25e-06, version 1.2.3.'
    assert display_numbers('alpha 0.05 to 0.20.')=='alpha 0.05 to 0.20.'

@pytest.mark.parametrize('text,expected',[
 ('[Hi — how can I help with the team conversation?]','Hi — how can I help with the team conversation?'),
 ('[This finding describes average survey ratings.]','This finding describes average survey ratings.'),
 ('[1] Supports this interpretation.','[1] Supports this interpretation.'),
 ('[See Gallup: Effective Team Conversations, p. 2.]','[See Gallup: Effective Team Conversations, p. 2.]'),
 ('A [helpful] clarification.','A [helpful] clarification.'),
 ('[A result with citation [1].]','[A result with citation [1].]'),
 ('**Short answer:**\nwhat_it_means: These are `ratings`, not causes.','Short answer:\nThese are ratings, not causes.'),
 ('[Guidance](https://example.org/page)','Guidance (https://example.org/page)'),
 ('[Click](javascript:alert)','Click'),
])
def test_new_chat_plain_text_without_destroying_valid_brackets(text,expected):
    assert clean_chat_text(text)==expected


def test_inline_machine_wrappers_resolve_with_provenance():
    source={'id':'15741aab62a1-p2-c0','source_id':'15741aab62a1','page':2,'title':'Gallup: Effective Team Conversations'}
    shown=chat_presentation('Guidance [15741aab62a1-p2-c0]; evidence [1].',[source])
    assert shown['answer']=='Guidance Gallup: Effective Team Conversations · p. 2; evidence [1].'
    assert shown['citations']==[source]

@pytest.mark.parametrize('type_',list(module.question_plan.__globals__['PURPOSES']))
def test_detection_specific_purposes_without_fixed_pair_rotation(type_):
    plan=question_plan({'type':type_,'scores':{'Q01':{'gap':-.3}}})
    expected=4 if type_.startswith('Connected') else 3
    assert len(plan)==expected and len({p['purpose'] for p in plan})==expected
    assert plan[-1]['purpose']==('sustain' if type_=='Connected Strength' else 'priority')
    assert all('required_themes' not in p for p in plan)


def test_reference_guided_current_prompt_uses_diverse_question_purposes():
    assert module.DETAILS_PROMPT_VERSION.startswith('19')
    assert 'question draws out a different kind of employee information' in module.SYSTEM
    assert 'Each question must be open-ended and begin with What, When, Where, Which, or How' in module.SYSTEM
    assert 'Do not force every question to mention\nevery item' in module.SYSTEM
    assert 'EACH question must connect at least TWO included themes' not in module.SYSTEM
    assert 'not a checklist' in module.SYSTEM
    strength=question_plan({'type':'Connected Strength','scores':{}},candidate=False)
    weakness=question_plan({'type':'Connected Weakness','scores':{}},candidate=False)
    assert [entry['purpose'] for entry in strength]==['valued_experience','work_context','sustain_practice','specific_exception']
    assert [entry['purpose'] for entry in weakness]==['concrete_experience','possible_obstacle','employee_priority','specific_exception']
    assert 'ILLUSTRATIVE DETECTION DETAILS' in module.SYSTEM
    assert 'without an arbitrary word limit' in module.SYSTEM
    assert 'not an exhaustive list, required order or template' in module.SYSTEM
    assert 'question_plan' not in module.SYSTEM
    assert 'manager_notes' not in module.SYSTEM
    assert 'previous_questions to advance the conversation' in module.SYSTEM
    assert 'Q00 asks about the COMPANY as a place to work' in module.SYSTEM
    assert 'whether the condition applies or how the employee experiences it' in module.SYSTEM
    assert 'how, if at\nall, might X be connected with Y' not in module.SYSTEM
    assert 'Q11 progress conversations, retain its last-six-months frame' in module.SYSTEM
    assert not any('When, if at all' in q for examples in module.QUESTION_EXAMPLES.values() for example in examples for q in example['questions'])


def test_reference_guided_schema_addresses_manager_directly():
    description=module.GeneratedDetails.model_json_schema()['properties']['potential_impact']['description']
    assert 'you/your' in description and "Never call the reader 'the manager'" in description


def test_team_hypotheses_are_exploratory_context_not_detection_evidence(flow):
    _,_,_,service,_,_=flow
    item={
        'id':'WH-O01-T11:2026:Connected Weakness:Q00-Q04-Q05',
        'type':'Connected Weakness','team_id':'WH-O01-T11',
        'team_name':'Facilities and Operations','year':2026,
        'questions':['Q00','Q04','Q05'],
        'scores':{q:{'team_mean':3.0,'benchmark_mean':3.5,'gap':-.5,'team_n':200,'benchmark_n':2000} for q in ['Q00','Q04','Q05']},
        'edges':[{'a':'Q00','b':'Q04','team_r':.8,'benchmark_r':.5,'difference':.3},
                 {'a':'Q00','b':'Q05','team_r':.8,'benchmark_r':.5,'difference':.3},
                 {'a':'Q04','b':'Q05','team_r':.8,'benchmark_r':.5,'difference':.3}],
    }
    context,_=service.context(item,'',task='details')
    team=context['team_context']
    assert {'operational workload','work visibility','leadership communication'} <= set(team['hypothesis_topics'])
    assert 'Potential Impact and employee questions only' in team['scope']
    assert 'never evidence, observed facts or established causes' in team['scope']
    assert 'plausible work conditions' in context['question_focus']
    assert 'do not restrict the angles to a predefined purpose list' in context['question_focus']
    assert 'Let employees confirm, reject or qualify' in context['question_focus']
    assert 'without forcing the employee to explain a statistical or causal link' in context['question_focus']
    assert 'question_plan' not in context
    assert len(context['question_examples']['examples'])==2
    assert all(example['scenario'].startswith('Illustrative:') for example in context['question_examples']['examples'])
    assert 'team_context is\nillustrative vocabulary for this section and the questions, not independent evidence' in module.SYSTEM


@pytest.mark.parametrize('kind', ['Score Difference','Unique Relationship','Connected Weakness','Connected Strength'])
def test_few_shot_examples_are_type_specific_illustrations(kind,flow):
    _,_,_,service,_,_=flow
    item={'id':'illustration-only','type':kind,'team_id':'WH-O01-T01','team_name':'Nursing',
          'year':2026,'questions':['Q04'],
          'scores':{'Q04':{'team_mean':3.0,'benchmark_mean':3.5,'gap':-.5,'team_n':100,'benchmark_n':2000}},
          'edges':[]}
    context,_=service.context(item,'',task='details')
    examples=context['question_examples']['examples']
    assert len(examples)==2
    assert all(example['scenario'].startswith('Illustrative:') for example in examples)
    assert all(len(example['questions'])==3 for example in examples)
    assert all(question.endswith('?') for example in examples for question in example['questions'])
    assert all(question.split()[0].rstrip(',') in {'What','When','Where','Which','How'} for example in examples for question in example['questions'])
    assert all('you' in question.lower() or 'your' in question.lower() for example in examples for question in example['questions'])
    module.validate_question_framing([question for example in examples for question in example['questions']],strict=True)
    assert 'never findings or facts' in context['question_examples']['scope']
    if kind=='Score Difference':
        assert all('relationship detection is supplied' in example['scenario'] for example in examples)
    assert context['analytical_facts']['team_id']=='WH-O01-T01'


def test_examples_reach_gpt54_request_without_affecting_score_notes(flow):
    c,q,_,_,calls,_=flow
    assert generate(c,q).status_code==200
    sent=json.loads(calls[-1]['input'].split('\nReturn ',1)[0])
    assert sent['question_examples']['examples']==module.QUESTION_EXAMPLES['Score Difference']
    assert calls[-1]['model']=='gpt-5.4'
    assert calls[-1]['max_output_tokens']==5000
    assert 'question_examples' in calls[-1]['instructions']
    notes=c.post('/api/ai/score-notes',params={'team_id':q['team_id'],'year':q['year'],'questions':'Q00'},json={})
    assert notes.status_code==200
    notes_sent=json.loads(calls[-1]['input'].split('\nReturn ',1)[0])
    assert 'question_examples' not in notes_sent
    assert calls[-1]['instructions']==module.NOTES_SYSTEM
    assert calls[-1]['max_output_tokens']==4000


def test_refutable_team_hypotheses_pass_existing_safety_guards():
    questions=[
        'In what ways, if any, might operational workload be connected with whether you feel recognized at work?',
        'What role, if any, might leadership communication play in whether you feel supported at work?',
        'How, if at all, might the visibility of facilities work relate to your overall satisfaction here?',
    ]
    module.validate_question_framing(questions,strict=True)
    validate_question_diversity(questions)


def test_reference_quality_questions_are_complementary_and_safe():
    questions=[
        'When do you feel your opinions are most valued at work?',
        'What opportunities have helped you learn or grow over the past year?',
        'What workplace practice would you most want maintained?',
    ]
    module.validate_question_framing(questions)
    validate_question_diversity(questions)


def test_semantic_paraphrases_fail_without_replacement():
    a='What recent experience of recognition and care stands out to you?'
    b='Which recent experience of praise and caring stands out to you?'
    assert questions_redundant(a,b)
    with pytest.raises(AIUnavailable,match='repeated'):
        validate_question_diversity([a,b,'What would you want your manager to understand?'])
    validate_question_diversity([a,'When is your experience of recognition and care different?',
        'What valued practice involving recognition and care would you keep?'])


def test_keyword_collision_does_not_reject_distinct_employee_requests():
    # All three are labelled priority because of 'would', despite distinct
    # experience / exception / practical-priority requests about Q01 and Q04.
    from iq12.ai.quality import question_purpose
    questions=[
        'What would you say a typical day feels like regarding clear expectations and recognition?',
        'Which unusual day would you highlight concerning expectations and recognition?',
        'What would you want your manager to understand about expectations and recognition?']
    assert [question_purpose(q) for q in questions]==['priority']*3
    validate_question_diversity(questions)


def test_duplicate_questions_still_reject_without_mutating_input():
    questions=['What recent experience of recognition and care stands out to you?']*3
    before=list(questions)
    with pytest.raises(AIUnavailable,match='repeated'):
        validate_question_diversity(questions)
    assert questions==before


def test_details_endpoint_accepts_keyword_collision_and_preserves_snapshot_on_duplicates(flow,monkeypatch):
    c,q,store,service,calls,control=flow
    questions=[
        'What would you say a typical day feels like regarding expectations and recognition?',
        'Which unusual day would you highlight concerning expectations and recognition?',
        'What would you want your manager to understand about expectations and recognition?']
    output=dict(what_it_means='The supplied finding describes average ratings.',
        why_it_matters='Listening can clarify individual experiences.',
        potential_impact='A conversation may clarify the context.',
        questions=questions,source_ids=['fixture-p2-c0'])
    requests=[]
    def create(**kwargs):
        requests.append(kwargs)
        return SimpleNamespace(status='completed',output_text=json.dumps(output))
    monkeypatch.setattr(module,'azure_client',lambda:SimpleNamespace(responses=SimpleNamespace(create=create),close=lambda:None))
    accepted=generate(c,q)
    assert accepted.status_code==200
    saved=accepted.json()
    assert saved['questions']==questions and saved['what_it_means']==output['what_it_means']
    assert generate(c,q).json()['cached'] is True and len(requests)==1
    output['questions']=[questions[0]]*3
    assert generate(c,q,True).status_code==503
    assert len(requests)==2  # No automatic provider retry.
    assert store.snapshot(q['team_id'],q['year'],q['finding_id'],saved['snapshot_id'])['details']==saved
    assert c.get('/api/ai/details/cached',params=q).json()['details']['snapshot_id']==saved['snapshot_id']


def test_bibliography_continuation_excluded_with_its_whole_page():
    def chunk(id_,page,text):return dict(id=id_,source_id='doc',page=page,text=text)
    chunks=[chunk('head',35,'31 References 1. Example.'),chunk('continuation',35,'Smith, A. 2018. A paper title.'),chunk('body',34,'Ask employees open-ended questions.')]
    assert filter_reference_passages(chunks)==[chunks[-1]]
    assert len(chunks)==3


def test_retrieval_filters_before_limit_and_prioritizes_guidance_without_api(monkeypatch):
    r=Retriever();r.loaded=True
    def chunk(id_,page,title,text):return dict(id=id_,source_id='doc',page=page,title=title,text=text)
    r.chunks=[chunk('bib',1,'References','References 1. Example.'),
        chunk('continuation',1,'References','Publication title without findings.'),
        chunk('study',2,'Research','Healthcare results from engagement studies.'),
        chunk('guide',3,'Gallup: Effective Team Conversations','Listen and ask open-ended questions about employee experience.'),
        chunk('definition',4,'Survey definitions','Q04 recognition and Q05 care definitions.'),
        chunk('support',5,'Context','Healthcare team conversation context.')]
    r.vectors=np.array([[1,0],[.99,0],[.98,0],[.94,0],[.93,0],[.9,0]],dtype=float)
    query='Q04 Q05 healthcare employee-conversation guidance'
    r.query_cache[query]=np.array([1,0])
    monkeypatch.setattr('iq12.ai.rag.azure_client',lambda:pytest.fail('No live embedding allowed'))
    found=r.retrieve(query,limit=3)
    assert [s['id'] for s in found]==['guide','definition','study']
    assert all(s['page']!=1 for s in found)

@pytest.mark.parametrize('message,expected',[
 ('Make that last question shorter.',True),('Rephrase the second suggestion.',True),
 ('Please clarify that answer.',True),('Make that answer grounded in research.',False),
 ('What research supports this relationship?',False),('Explain the new clinical guidelines.',False),
])
def test_history_edit_routing(message,expected):
    assert history_edit_only(message,[{'role':'assistant','content':'Earlier answer'}]) is expected
    assert not history_edit_only(message,[])


def test_chat_clean_context_does_not_rewrite_stored_history(conversation):
    service,item,source,requests,queries,outputs=conversation
    old='[**Hi — how can I help with the team conversation?**]'
    service.store.save_messages('a',2026,'finding','hi',old)
    outputs.append({'answer':'[A shorter greeting for your next conversation.]','source_ids':[]})
    result=service.chat(item,'','Make that response shorter.')
    assert not queries
    assert requests[0]['input'][2]['content']=='Hi — how can I help with the team conversation?'
    assert service.store.history('a',2026,'finding')[1]['content']==old
    assert result['answer']=='A shorter greeting for your next conversation.'
    assert 'PLAIN-LANGUAGE DETAILS' not in requests[0]['instructions']
    assert 'exactly THREE' not in requests[0]['instructions']


def test_saved_notes_feed_retrieval_and_generation_and_failure_preserves_snapshot(flow,monkeypatch):
    c,q,store,service,calls,control=flow
    initial=generate(c,q).json()
    queries=[]
    source={'id':'fixture-p2-c0','title':'Conversation guidance','page':2,'source_id':'fixture','text':'Listen to employee experiences before proposing changes.'}
    monkeypatch.setattr(service.retriever,'retrieve',lambda query:queries.append(query) or [source])
    add_note(c,q,'Employees described handoff routines during evening shifts.')
    refreshed=generate(c,q,True)
    assert refreshed.status_code==200
    context=json.loads(calls[-1]['input'].split('\nReturn ')[0])
    assert 'handoff' in queries[-1] and 'handoff' in context['latest_manager_observation']['text']
    saved=refreshed.json()
    control['fail']=True
    assert generate(c,q,True).status_code==503
    assert len(store.notes(q['team_id'],q['year'],q['finding_id']))==1
    assert store.snapshot(q['team_id'],q['year'],q['finding_id'],initial['snapshot_id'])['details']==initial
    assert store.snapshot(q['team_id'],q['year'],q['finding_id'],saved['snapshot_id'])['details']==saved

@pytest.mark.parametrize('questions',['Q00','Q01,Q02','Q03,Q04,Q05,Q06','Q07,Q08,Q09,Q10','Q11,Q12'])
def test_five_iqnotes_categories_have_descriptive_task_not_relationship_plan(flow,questions):
    c,q,store,service,calls,control=flow
    result=c.post('/api/ai/score-notes',params={'team_id':q['team_id'],'year':q['year'],'questions':questions},json={})
    assert result.status_code==200
    context=json.loads(calls[-1]['input'].split('\nReturn ')[0])
    assert set(context['analytical_facts']['questions'])==set(questions.split(','))
    assert 'question_plan' not in context and context['related_suggestions']==[]
    assert calls[-1]['instructions']==module.NOTES_SYSTEM
    assert 'ONE included survey item' in calls[-1]['instructions']
    assert context['interpretation_contract']['required_relationship_statement']=='No relationship detection supplied.'
    # Automatic page visits use refresh=False: persisted output must avoid a
    # second provider call, while the explicit Refresh control still regenerates.
    params={'team_id':q['team_id'],'year':q['year'],'questions':questions}
    again=c.post('/api/ai/score-notes',params=params,json={'refresh':False})
    assert again.status_code==200 and again.json()['cached'] is True
    assert len(calls)==1
    refreshed=c.post('/api/ai/score-notes',params=params,json={'refresh':True})
    assert refreshed.status_code==200 and len(calls)==2


def test_descriptive_guard_rejects_unsupplied_q11_q12_association():
    from iq12.ai.quality import validate_descriptive_notes
    valid=dict(what_it_means='Q11 is below benchmark; Q12 is above benchmark.',
        why_it_matters='Explore each experience separately.',potential_impact='The survey does not establish that Q11 and Q12 are correlated.')
    validate_descriptive_notes(valid)
    with pytest.raises(AIUnavailable,match='without a supplied detection'):
        validate_descriptive_notes({**valid,'what_it_means':'Q11 and Q12 ratings move together in this team.'})


def test_real_inventory_contexts_cover_all_four_types_and_multiple_team_years(tmp_path,monkeypatch):
    from iq12.data import DataRepository
    repo=DataRepository();service=AIService(Store(tmp_path/'quality-context.sqlite3'))
    source=dict(id='fixture',source_id='fixture',page=1,title='Conversation guidance',text='Listen and ask open-ended employee questions.')
    monkeypatch.setattr(service.retriever,'retrieve',lambda query:[source])
    seen=set()
    for team,year in [('WH-O01-T01',2026),('WH-O01-T02',2025),('WH-O01-T07',2022)]:
        inventory=repo.analysis(team,year)['inventory']
        for kind in ['Connected Strength','Connected Weakness','Unique Relationship','Score Difference']:
            item=next((i for i in inventory if i['type']==kind and i['displayed']),None)
            if not item:continue
            context,sources=service.context(item,'Evening-shift handoffs were discussed, not verified as a cause.')
            assert context['analytical_facts']['team_id']==team and context['analytical_facts']['year']==year
            assert set(context['eligible_themes'])==set(item['questions'])
            assert 'question_plan' not in context
            assert 'different plausible work conditions' in context['question_focus']
            seen.add(kind)
    assert len(seen)==4


@pytest.mark.parametrize('question',[
 'When do you notice recognition and care, and which routine would you keep?',
 'Are there times your opinions count, and can you tell me about one example?',
 'What would you want me to know so I can better consider your work experience?',
])
def test_live_discovered_double_requests_and_manager_i_are_rejected(question):
    with pytest.raises(AIUnavailable):module.validate_question_framing([question])


def test_valid_live_variation_and_coexistence_purposes_are_not_false_rejections():
    validate_question_diversity([
        'Tell me about a recent time when you felt satisfied with the company as a place to work.',
        'When have you noticed your satisfaction with the company change from how it usually feels?',
        'What practice or routine helps you feel satisfied with the company that you would want to keep?',
    ])
    validate_question_diversity([
        'When you think about your shifts, how do your access to necessary equipment and recent recognition coexist or differ for you?',
        'Can you describe a specific work situation, such as an evening-shift handoff, when your access to equipment and receiving praise looked different?',
        'What do you most want your manager to understand about your access to materials and whether you receive recognition in the last seven days?',
    ])

@pytest.mark.parametrize('text',[
 'Learn which specific shifts, routines, or practices produce both satisfaction and feeling heard, without assuming a single cause.',
 'Understand when lower satisfaction and fewer recent progress talks tend to appear together for you.',
 'Understand how those combinations shape employees views of the company.',
])
def test_confirmed_live_unsupported_interpretations_fail_safely(text):
    from iq12.ai.quality import validate_evidence_language
    prose=dict(what_it_means='These are average survey ratings.',why_it_matters='Explore individual experiences.',potential_impact=text)
    with pytest.raises(AIUnavailable):validate_evidence_language(prose)
    validate_evidence_language({**prose,'potential_impact':'Lower ratings do not establish fewer progress conversations or that practices cause satisfaction.'})


def test_positive_impact_question_and_resource_counts_fail_without_changing_evidence():
    from iq12.ai.quality import validate_evidence_language
    with pytest.raises(AIUnavailable):
        module.validate_question_framing(['Which learning opportunities this year had the biggest positive impact on your skills?'])
    with pytest.raises(AIUnavailable):
        validate_evidence_language(dict(what_it_means='Average ratings are lower.',
            why_it_matters='Employees report less clarity and fewer resources than benchmark.',
            potential_impact='A conversation could clarify their experience.'))


@pytest.mark.parametrize('message,mode',[
 ('Help me understand this finding.','brief finding clarification'),
 ('Make that last answer shorter.','edit'),
 ('Please explain this finding in detail, including research.','detailed'),
 ('Hi','conversation'),
])
def test_live_discovered_verbosity_uses_intent_specific_last_instruction(message,mode):
    from iq12.ai.quality import chat_reply_instruction
    instruction=chat_reply_instruction(message,[{'role':'assistant','content':'Earlier answer.'}])
    assert 'REPLY_MODE: '+mode in instruction


def test_simple_live_finding_request_skips_rag_and_report_instructions(conversation):
    service,item,source,requests,queries,outputs=conversation
    outputs.append({'answer':'The team average is above benchmark. This does not explain why employees rated it that way.','source_ids':[]})
    service.chat(item,'','Help me understand this finding.')
    assert not queries and 'brief finding clarification' in requests[0]['instructions']
    assert 'No headings, lists, score table' in requests[0]['instructions']


def test_new_internal_labels_are_readable_without_altering_technical_numbers():
    text='connected_r_min_exclusive = 0.70; alpha = 0.05; required_score_statement. team_r = 0.725.'
    shown=clean_chat_text(display_numbers(text))
    assert 'connected_r_min_exclusive' not in shown and 'required_score_statement' not in shown
    assert 'strict correlation cutoff = 0.70' in shown and 'alpha = 0.05' in shown
    assert 'team correlation = 0.725' in shown


def test_real_retrieved_hierarchy_page_actually_defines_q00(monkeypatch):
    from iq12.config import ROOT
    # A fresh clone has the packaged read-only index, not the ignored runtime copy.
    monkeypatch.setattr('iq12.ai.rag.RAG_DIR', ROOT / 'knowledge/index')
    retriever=Retriever();retriever.load()  # Local index read only; no Azure call.
    page=next(c for c in retriever.chunks if c['id']=='15741aab62a1-p1-c0')
    assert 'Q00' in page['text'] and 'How satisfied are you with your company as a place to work?' in page['text']


def test_rewrite_uses_latest_answer_sources_not_unrelated_older_research(conversation):
    service,item,source,requests,queries,outputs=conversation
    service.store.save_messages('a',2026,'finding','Older research request','Older research answer',[source])
    service.store.save_messages('a',2026,'finding','Explain this finding','This is a selected team finding without a research claim.',[])
    outputs.append({'answer':'This is the team finding.','source_ids':[]})
    service.chat(item,'','Make that last answer shorter.')
    context=json.loads(requests[0]['input'][0]['content'].split('\n',1)[1])
    assert not context['sources'] and not queries
    assert requests[0]['text']['format']['schema']['properties']['source_ids']['maxItems']==0
