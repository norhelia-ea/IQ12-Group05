"""Bounded local presentation/quality guards. No provider calls or stored-data edits."""
from difflib import SequenceMatcher
from itertools import combinations
import re
import json
from pathlib import Path
from .client import AIUnavailable

NUMBER=re.compile(r'(?<![\w.])[+-]?(?:\d+\.\d+|\.\d+)(?!\w)(?!\.\d)')
TECHNICAL=re.compile(r'(?:\balpha|α|\bq|\bp(?:[- ]value)?|\bz(?:[- ]statistic)?|\bt[- ]statistic|\bdf|degrees of freedom|standard error|confidence (?:level|interval))\s*(?:is|of|equals|:|=)?\s*$',re.I)
CORRELATION=re.compile(r'(?:\br|ρ|Pearson(?: correlation)?|correlation(?: coefficient)?)\s*(?:is|of|equals|:|=)?\s*$',re.I)

def display_numbers(text, descriptive_digits=1):
    """Comparisons/p-values/constants stay exact; descriptive r uses two decimals.

    Recognizable descriptive means/gaps/ratings use one; unclassified numbers stay exact.
    A terminal punctuation mark is not
    part of a number; version/IP/exponent tokens are not rewritten.
    """
    def replace(match):
        left=text[max(0,match.start()-100):match.start()]
        right=text[match.end():]
        if re.search(r'(?:[<>=≤≥]|greater than|less than|at least|at most|exceeds)\s*$',left,re.I) or re.match(r'\s*[<>=≤≥]',right) or TECHNICAL.search(left) or re.search(r'(?:threshold|cutoff|cut-off|significance level|false discovery rate|FDR|probability)\s*(?:of|is|at|:|=|greater than|less than)?\s*$',left,re.I):
            return match.group()
        # Preserve subsequent constants in a technical range/list as well.
        if re.search(r'(?:\balpha|α|\bp[- ]?value|\bq|\br|correlation)\s*(?:[<>=≤≥]|is|of|:)?\s*[+-]?(?:\d*\.\d+)\s*(?:,|–|—|\bto\b|\band\b)\s*$',left,re.I):
            return match.group()
        if CORRELATION.search(left):
            digits=2
        elif re.search(r'(?:\bmean|\baverage|\brating|\bscore|\bgap|\bbenchmark|\bpercentile|\bpercent|\bpercentage)\s*(?:mean\s*)?(?:is|of|equals|:|=)?\s*$',left,re.I):
            digits=descriptive_digits
        else:
            return match.group()  # Never guess whether an unclassified number is a constant.
        value=float(match.group())
        if abs(value)<.5*10**(-digits):value=0
        return f'{value:.{digits}f}'
    return NUMBER.sub(replace,text)


def clean_chat_text(text):
    """Plain-text presentation for NEW replies/context copies, never database rewrites."""
    text=text.strip()
    labels={'required_score_statement':'score comparison','connected_r_min_exclusive':'strict correlation cutoff','connected_requires_every_item_welch':'every item must pass Welch','measurement_limits':'survey limitations','analytical_facts':'supplied team evidence','team_r':'team correlation','benchmark_r':'benchmark correlation','bh_family_size':'number of comparisons','unique_adjustment':'multiple-comparison correction'}
    for internal,label in labels.items():
        text=re.sub(r'\b'+re.escape(internal)+r'\b',label,text)
    text=re.sub(r'^```(?:text|markdown)?\s*\n([\s\S]*?)\n```$',r'\1',text,flags=re.I)
    text=re.sub(r'\*\*([^*]+)\*\*',r'\1',text)
    text=re.sub(r'(?<!\w)\*([^*\n]+)\*(?!\w)',r'\1',text)
    text=re.sub(r'(?<!\w)_([^_\n]+)_(?!\w)',r'\1',text)
    text=re.sub(r'`([^`]+)`',r'\1',text)
    text=re.sub(r'^\s{0,3}#{1,6}\s+', '',text,flags=re.M)
    text=re.sub(r'\[([^\]\n]+)\]\(([^)\n]+)\)',lambda m:f'{m[1]} ({m[2]})' if m[2].startswith(('https://','http://','/api/sources/')) else m[1],text)
    text=re.sub(r'^\s*(?:what_it_means|why_it_matters|potential_impact)\s*:\s*','',text,flags=re.M|re.I)
    if text.startswith('[') and text.endswith(']'):
        inner=text[1:-1].strip()
        # Only unwrap a single balanced prose wrapper, not [1], [sic], ranges,
        # document references, optional terms, or an answer containing [1] citations.
        balanced='[' not in inner and ']' not in inner
        reference=re.match(r'(?i)^(?:see|source|reference|citation|sic|note|emphasis|Gallup|AACN|NIOSH|TeamSTEPPS)\b',inner)
        greeting=re.match(r'(?i)^(?:hi|hello|hey|hola|thanks|thank you)\b',inner)
        prose=len(re.findall(r'\b[A-Za-z]+\b',inner))>=5 and bool(re.search(r'[.!?]$',inner))
        if balanced and not reference and (greeting or prose):text=inner
    return text


def history_edit_only(message,history,displayed_ai=None):
    if not history and not displayed_ai:return False
    if re.search(r'\b(research|evidence|stud(?:y|ies)|sources?|citations?|literature|guidelines?)\b',message,re.I):return False
    lead=re.sub(r'^(?:please\s+|(?:can|could|would) you\s+)+','',message.strip(),flags=re.I)
    action=re.match(r'(?i)^(?:make|keep|shorten|simplify|rephrase|rewrite|reword|translate|turn|expand|explain|clarify|say)\b',lead)
    target=re.search(r'(?i)\b(?:that|this|it|last|previous|above|second|first|third|answer|response|question|suggestion)\b',lead)
    return bool(action and target)


PURPOSES={
 'Connected Weakness':[
  ('experience','A concrete recent work experience relevant to the included themes; do not assume a difficulty.'),
  ('obstacle','What, if anything, gets in the way in the employee experience; do not assume a cause or a specific problem.'),
  ('variation','Where or when the experience is harder; use open wording, not different from usual.'),
  ('priority','What the employee would most like the manager to understand or consider about that combination; no predicted effects.')],
 'Connected Strength':[
  ('experience','A concrete recent experience relevant to the included strengths; do not assume events occurred together.'),
  ('variation','Where or when the experience is felt more or less; do not use different from usual.'),
  ('values','What the employee values about these experiences, without assuming a positive answer.'),
  ('sustain','A specific existing practice the employee values and would want sustained, without presuming it caused the scores.')],
 'Unique Relationship':[
  ('experience','Whether and how the included experiences coexist or differ for this employee; no connection is a valid answer.'),
  ('variation','A work situation or exception that distinguishes that association; do not assume it is good, bad, or causal.'),
  ('priority','The team-specific context the employee wants understood about the included experiences, without asking them to explain benchmark statistics.')],
 'Score Difference':[
  ('experience','A recent concrete experience with the one selected survey-item theme; do not presume the employee shares the average.'),
  ('variation','Variation or an exception in that one experience, allowing both favorable and unfavorable accounts.'),
  ('priority','The employee perspective or practical priority the manager should understand about that one item.')],
}

def question_plan(item,*,candidate=True):
    if not candidate:
        # Measured current guidance is prompt data, not predefined AI answers.
        plans=json.loads(Path(__file__).with_name('details_current_purposes.json').read_text())
        plan=[dict(p) for p in plans.get(item['type'],[])]
        if item['type']=='Score Difference' and not all(s['gap']>0 for s in item['scores'].values()):
            plan[2]={'number':3,'purpose':'priority','conversation_angle':'The employee perspective or practical priority the manager should understand about that one item.'}
        return plan
    roles=list(PURPOSES.get(item['type'],[]))
    if item['type']=='Score Difference' and all(s['gap']>0 for s in item['scores'].values()):
        roles[2]=('sustain','An existing practice the employee values and wants retained for this single theme, if any.')
    return [{'number':i+1,'purpose':purpose,'conversation_angle':angle} for i,(purpose,angle) in enumerate(roles)]


def question_purpose(question):
    q=question.casefold()
    if re.search(r'\b(keep|retain|sustain|preserve|continue|maintain|protect|worth repeating)\b',q):return 'sustain'
    if re.search(r'\bcoexist\b',q) and not re.search(r'\b(?:exception|unusual|different (?:from|than)|than usual)\b',q):return 'experience'
    if re.search(r'\b(change (?:from|over)|differ(?:ent)?|contrast|exception|less|without|not|instead|var(?:y|ies|iation)|more or less)\b',q):return 'variation'
    if re.search(r'\b(would|wish|prefer|priority|need|useful|helpful|want|like (?:me|your manager) to understand)\b',q):return 'priority'
    if re.search(r'\b(example|recent|experience|experienced|notice|situation|moment|occasion|describe|look like|show up)\b|^when\b',q):return 'experience'
    return None

STOP=set('a an the you your do does did have has had is are was were what when how which can could would please tell describe about of in on at with and or to for if any one it that this work working'.split())
ALIASES={'recall':'experience','remember':'experience','experienced':'experience','experiences':'experience','noticed':'notice','observe':'notice','observed':'notice','occasion':'situation','moment':'situation','satisfied':'satisfaction','cared':'care','caring':'care','supported':'support','supportive':'support','appreciation':'recognition','praised':'recognition','praise':'recognition','colleagues':'employees','coworkers':'employees','retain':'keep','preserve':'keep','sustain':'keep','continue':'keep','responsibilities':'expectations','role':'expectations','voicing':'opinions','ideas':'opinions','heard':'opinions'}

def semantic_tokens(question):
    return {ALIASES.get(w,w) for w in re.findall(r'[\w]+',question.casefold()) if w not in STOP}

def questions_redundant(a,b):
    if a.strip().casefold()==b.strip().casefold():return True
    pa,pb=question_purpose(a),question_purpose(b)
    if pa and pb and pa!=pb:return False
    aa,bb=semantic_tokens(a),semantic_tokens(b)
    if not aa or not bb:return False
    jaccard=len(aa&bb)/len(aa|bb)
    similarity=SequenceMatcher(None,' '.join(sorted(aa)),' '.join(sorted(bb))).ratio()
    return jaccard>=.65 or similarity>=.88


def validate_question_diversity(questions,*,descriptive=False):
    """Reject evidenced repetition, not an uncertain keyword classification.

    Purpose labels guide generation and similarity checks. They are not a
    semantic proof: e.g. 'would' can occur in an experience, exception or
    practical-priority question. Rejecting equal labels alone blocked the whole
    details response even when the questions requested different information.
    Keep the detection-specific purpose plan in the prompt and fail closed on
    actual duplicate/paraphrase evidence below; never rewrite generated text.
    """
    for a,b in combinations(questions,2):
        if questions_redundant(a,b):
            raise AIUnavailable('The AI questions repeated the same conversational purpose or meaning. Previous output was preserved; no automatic retry was made.')


def validate_descriptive_notes(prose):
    """Reject explicit item-to-item statistical claims when no finding was supplied.

    This bounded guard complements the descriptive prompt; it is not a general
    natural-language verifier and does not invent missing evidence.
    """
    for field in ('what_it_means','why_it_matters','potential_impact'):
        for sentence in re.split(r'(?<=[.!?])\s+',prose[field]):
            if len(set(re.findall(r'\bQ\d{2}\b',sentence)))<2:continue
            relationship=re.search(r'\b(?:correlat\w*|move together|statistically (?:linked|related)|connected (?:strength|weakness)|unique relationship)\b',sentence,re.I)
            negated=re.search(r'\b(?:no|not|cannot|can.t|doesn.t|without|neither|never)\b',sentence,re.I)
            if relationship and not negated:
                raise AIUnavailable('Descriptive IQNotes implied an item-to-item statistical relationship without a supplied detection. Previous output was preserved; no automatic retry was made.')


def validate_evidence_language(prose,*,expanded=False):
    """Fail closed on bounded, confirmed unsupported team-result interpretations."""
    for field in ('what_it_means','why_it_matters','potential_impact'):
        for sentence in re.split(r'(?<=[.!?])\s+',prose[field]):
            negated=re.search(r'\b(?:not|no|cannot|never|doesn.t|without assuming)\b',sentence,re.I)
            causal=re.search(r'\b(?:practices?|routines?|combinations?|interventions?)\b[^.!?\n]{0,80}\b(?:produce|produces|cause|causes|drive|drives|shape|shapes)\b',sentence,re.I)
            # A caveat after an affirmative causal clause does not undo the clause.
            causal_negated=causal and re.search(r'\b(?:not|cannot|never|no)\b',sentence[:causal.end()],re.I)
            if causal and not causal_negated:
                raise AIUnavailable('The AI implied a causal effect unsupported by the supplied analysis. Previous output was preserved; no automatic retry was made.')
            if expanded:
                # Non-greedy: a later disclaimer must not excuse an earlier
                # affirmative causal claim. Explicit verb forms avoid nouns
                # such as "drivers" found in the saved-output audit.
                claim=re.search(r'\b(?:practices?|routines?|combinations?|interventions?|experiences?)\b[^.!?\n]{0,160}?\b(?:produc(?:e[ds]?|ing)|caus(?:e[ds]?|ing)|driv(?:e[sn]?|ing)|shap(?:e[ds]?|ing)|influenc(?:e[ds]?|ing)|contribut(?:e[ds]?|ing)\s+to|(?:lead(?:s|ing)?|led)\s+to|result(?:s|ed|ing)?\s+in)\b',sentence,re.I)
                denial=claim and re.search(r"\b(?:not|cannot|never|no evidence|doesn.t|without assuming|rather than assigning)\b",sentence[:claim.end()],re.I)
                if claim and not denial:
                    raise AIUnavailable('The AI implied a causal effect unsupported by the supplied analysis. Previous output was preserved; no automatic retry was made.')
            event_count=re.search(r'\b(?:fewer|more|less frequent|more frequent)\s+(?:recent\s+|progress\s+|development\s+|learning\s+){0,3}(?:talks|conversations|opportunities|resources|materials|equipment)\b',sentence,re.I)
            attributed=re.search(r'\b(?:reported|described|said|observed|manager note|employee observation)\b',sentence,re.I)
            if event_count and not (negated or attributed):
                raise AIUnavailable('The AI inferred workplace event counts from survey ratings. Previous output was preserved; no automatic retry was made.')


def validate_detection_presentation(prose):
    """Additional Phase 1 guards, scoped to Details; never rewrite saved text."""
    if re.search(r"\b(?:the manager|manager's|managers')\b",prose['potential_impact'],re.I):
        raise AIUnavailable('Potential Impact referred to the reader as a manager instead of addressing them directly. Previous output was preserved; no automatic retry was made.')
    for question in prose['questions']:
        if re.match(r'^\s*(?:#{1,6}\s|\*\*|[-*]\s|\d+[.)]\s|[A-Za-z][\w /-]{0,50}:\s)',question):
            raise AIUnavailable('The AI questions contained titles instead of plain employee-facing questions. Previous output was preserved; no automatic retry was made.')


def detection_quality_metrics(prose,*,has_manager_notes=False):
    """Informational checks only; lexical heuristics are not human review."""
    questions=prose.get('questions',[])
    lengths=[len(re.findall(r"\b[\w'-]+\b",q)) for q in questions]
    a,b=semantic_tokens(prose.get('why_it_matters','')),semantic_tokens(prose.get('potential_impact',''))
    situations=re.compile(r'\b(?:short[- ]staffed|short staffing|staffing|recent changes|heavy workload)\b',re.I)
    starts=[' '.join(re.findall(r'\w+',q.casefold())[:2]) for q in questions]
    return {'section_words':{f:len(re.findall(r"\b[\w'-]+\b",prose.get(f,''))) for f in ('what_it_means','why_it_matters','potential_impact')},
            'question_words':lengths,'question_length_ratio':max(lengths)/min(lengths) if lengths and min(lengths)>0 else None,
            'impact_matters_word_overlap':len(a&b)/len(a|b) if a|b else 0,
            'situation_terms_without_notes':[i+1 for i,q in enumerate(questions) if not has_manager_notes and situations.search(q)],
            'repeated_question_starts':len(starts)!=len(set(starts)),
            'review_required':'Metrics are screening aids, not a semantic or usefulness judgment.'}


def brief_finding_request(message):
    """Selected-finding clarification needs supplied facts, not an external search."""
    if re.search(r'\b(?:detail(?:ed)?|comprehensive|technical|research|evidence|sources?|citations?|studies|Fisher|Welch|BH|thresholds?)\b',message,re.I):return False
    return bool(re.search(r'\b(?:understand|explain|clarify|mean|meaning)\b',message,re.I)
                and re.search(r'\b(?:this|that|selected|current)\b',message,re.I)
                and re.search(r'\b(?:finding|result|pattern|detection)\b',message,re.I))


def chat_reply_instruction(message,history,displayed_ai=None):
    if re.search(r'\b(?:detail(?:ed)?|comprehensive|thorough|step.by.step)\b',message,re.I):
        return 'REPLY_MODE: detailed. Explain the requested concepts comprehensively in readable paragraphs. Use ordinary names for evidence and thresholds; never copy JSON keys or internal policy field names. Separate team evidence from supported research. No unsolicited follow-up task menu.'
    if history_edit_only(message,history,displayed_ai):
        return 'REPLY_MODE: edit. Return only the requested revision of the relevant prior text. For shortening, keep only essential meaning in one or two sentences (unless the user specifies another format), not another report, headings, new recommendations, a checklist or a task menu. Preserve supported meaning and meaningful citations.'
    if brief_finding_request(message):
        return 'REPLY_MODE: brief finding clarification. Answer the selected finding in two or three short natural sentences: its meaning and its limitation. No headings, lists, score table, policy field names, suggested questions, action plan or menu. Do not narrate the background JSON. The user did not request a statistical report.'
    return 'REPLY_MODE: conversation. Answer the specific latest intent naturally. Greetings need only a brief greeting and offer to help. Do not add statistical tables, report headings, unsolicited questions, action plans or a task menu.'
