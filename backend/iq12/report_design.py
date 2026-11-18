"""Code-owned structure and numerical exhibits for individual-team reports.

The model supplies prose in named slots. It never selects statistics, page
sections, chart data, progress states, or the audience's access level.
"""
from collections import Counter
from .config import QUESTIONS

GROUPS = ('Basic Needs', 'Individual Contribution', 'Teamwork', 'Growth')


def display(value, places=1):
    # Match JavaScript Number#toFixed for nonnegative survey scores. Gaps use
    # the magnitude so a negative half-step rounds away from zero too.
    from decimal import Decimal, ROUND_HALF_UP
    sign = '-' if value < 0 else ''
    rounded = Decimal.from_float(float(abs(value))).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
    return sign + f'{rounded:.{places}f}'


def signed(value, places=1):
    return ('+' if value >= 0 else '−') + display(abs(value), places)


def percent(count, total):
    return round(100 * count / total) if total else 0


def ordinal(value):
    n = round(value)
    suffix = 'th' if 10 <= n % 100 <= 20 else {1:'st', 2:'nd', 3:'rd'}.get(n % 10, 'th')
    return f'{n}{suffix}'


def status(gap, overall=False):
    limit = .1 if overall else .2
    return 'Above' if gap >= limit else 'Below' if gap <= -limit else 'In line'


def select_focus(figures):
    """Select report priorities from already displayed statistical findings."""
    d = figures['descriptive']
    rows = {r['question']:r for r in d['questions']}
    relationships = figures.get('details', [])
    if not isinstance(relationships, list): relationships = []
    weak = [r for r in relationships if r['type'] == 'Connected Weakness']
    strong = [r for r in relationships if r['type'] == 'Connected Strength']
    unique = [r for r in relationships if r['type'] == 'Unique Relationship']
    negatives = sorted((r for r in d['questions'][1:] if r['gap'] < 0), key=lambda r:r['gap'])
    positives = sorted((r for r in d['questions'][1:] if r['gap'] > 0), key=lambda r:-r['gap'])
    weak.sort(key=lambda r:min(rows[q]['gap'] for q in r['questions']))
    strong.sort(key=lambda r:-sum(rows[q]['gap'] for q in r['questions'])/len(r['questions']))
    focus = []
    if weak:
        focus.append({'kind':'weakness', 'label':weak[0]['label'], 'questions':list(weak[0]['questions']), 'relationship':weak[0]})
    elif negatives:
        focus.append({'kind':'gap', 'label':negatives[0]['short'], 'questions':[negatives[0]['question']]})
    if strong:
        focus.append({'kind':'strength','label':strong[0]['label'],'questions':list(strong[0]['questions']),'relationship':strong[0]})
    elif positives:
        focus.append({'kind':'strength_score','label':positives[0]['short'],'questions':[positives[0]['question']]})
    used = set(q for f in focus for q in f['questions'])
    other = [r for r in negatives if r['question'] not in used]
    if other:
        focus.append({'kind':'other_gaps','label':other[0]['short'],'questions':[r['question'] for r in other[:2]]})
    # A sparse team can have fewer than three distinct supported priorities.
    by_question=Counter(q for r in unique for q in r['questions'])
    themes=[]
    for q,_ in by_question.most_common(3):
        members=[r for r in unique if q in r['questions']]
        themes.append({'question':q,'label':rows[q]['short'],'relationships':[r['label'] for r in members[:4]],
                       'directions':['stronger' if all(e['team_r'] > e['benchmark_r'] for e in r.get('edges',[])) else 'weaker' for r in members[:4]]})
    return focus[:3], themes


def narrative_input(context, figures):
    d=figures['descriptive']; focus,themes=select_focus(figures)
    by_q={r['question']:r for r in d['questions']}
    feedback=[]
    if context['target_pages']>=6 and context['audience']=='myself':
        for item in context['evidence']:
            if item['category']!='feedback' or not item['data'].get('notes') and not item['data'].get('manager_feedback'):
                continue
            data=item['data']
            feedback.append({'focus':item['label'],'notes':[n['text'][:400] for n in data.get('notes',[])[:3]],
                             'manager_feedback':data.get('manager_feedback','')[:400]})
            if len(feedback)>=6:break
    return {'scope':context['scope'],'audience':context['audience'],'requested_pages':context['target_pages'],
            'overall':{'score':d['overall'],'benchmark':d['benchmark_overall'],'percentile':d['overall_percentile'],
                       'groups':d['engagement_groups'],'respondents':d['respondents']},
            'items':[{'code':r['question'],'name':r['short'],'wording':r['wording'],'score':r['mean'],
                      'benchmark':r['benchmark_mean'],'gap':r['gap'],'agree_percent':r['agree_percent']} for r in d['questions']],
            'history':[{'year':h['year'],'score':h['overall'],'benchmark':h['benchmark_overall'],
                        'percentile':h['overall_percentile'],'groups':h['levels']} for h in d['history']],
            'focus':focus,'themes':themes,
            'saved_questions':[q for q in figures.get('questions',[])[:6]],
            'recorded_progress':d['recorded_progress'][0],
            'feedback_available':bool(figures.get('feedback',{}).get('activity_count')),
            'saved_feedback_for_summary':feedback}


def build_team_document(context, figures, prose):
    d=figures['descriptive'];scope=context['scope'];pages=context['target_pages'];audience=context['audience']
    focus,themes=select_focus(figures)
    rows={r['question']:r for r in d['questions']}
    current=d['history'][-1];prior=d['history'][-2] if len(d['history'])>1 else None
    last_name='Team this year';prior_name='Team last year' if prior else 'Previous year'
    at_glance=[
      ['Engagement (Q01–Q12)',display(d['overall']),display(d['benchmark_overall']),display(prior['overall']) if prior else '—',status(d['overall']-d['benchmark_overall'],True)],
      ['Healthcare percentile',ordinal(d['overall_percentile']),'—',ordinal(prior['overall_percentile']) if prior else '—','Up' if prior and d['overall_percentile']>prior['overall_percentile'] else 'Down' if prior and d['overall_percentile']<prior['overall_percentile'] else 'In line'],
      ['Engaged team members',f"{percent(d['engagement_groups']['engaged'],d['respondents'])}%",'—',f"{percent(prior['levels']['engaged'],prior['respondents'])}%" if prior else '—','Up' if prior and percent(d['engagement_groups']['engaged'],d['respondents'])>percent(prior['levels']['engaged'],prior['respondents']) else 'Down' if prior and percent(d['engagement_groups']['engaged'],d['respondents'])<percent(prior['levels']['engaged'],prior['respondents']) else 'In line'],
      ['Actively disengaged',f"{percent(d['engagement_groups']['actively_disengaged'],d['respondents'])}%",'—',f"{percent(prior['levels']['actively_disengaged'],prior['respondents'])}%" if prior else '—','Down' if prior and percent(d['engagement_groups']['actively_disengaged'],d['respondents'])>percent(prior['levels']['actively_disengaged'],prior['respondents']) else 'Up' if prior and percent(d['engagement_groups']['actively_disengaged'],d['respondents'])<percent(prior['levels']['actively_disengaged'],prior['respondents']) else 'In line'],
      ['Overall satisfaction (Q00)',display(rows['Q00']['mean']),display(rows['Q00']['benchmark_mean']),display(prior['questions']['Q00']) if prior else '—',status(rows['Q00']['gap'])],
    ]
    detail=[]
    for r in d['questions']:
        detail.append({'group':'Overall satisfaction' if r['question']=='Q00' else r['hierarchy'],
                       'item':f"{r['question']} {r['short']}",'wording':r['wording'],
                       'score':display(r['mean']),'benchmark':display(r['benchmark_mean']),
                       'gap':signed(r['gap']), 'change':signed(r['change_from_previous'],2) if r['change_from_previous'] is not None else '—',
                       'status':status(r['gap'])})
    sections=[]
    def add(kind,title,**kw):sections.append({'kind':kind,'title':title,**kw})
    add('summary','Summary',paragraphs=prose['summary'])
    add('table','Results at a glance',columns=['Measure',last_name,'Benchmark',prior_name,'Status'],rows=at_glance)
    add('gap_chart','Scores compared with the benchmark',paragraphs=['Average score out of 5 for each item, grouped by Gallup level. Bars to the left fall below the benchmark.'])
    if pages>=4:add('trend','Five-year trend',paragraphs=[prose['trend']])
    if pages>=3:
        add('detail','Detailed results by item',rows=detail,paragraphs=[prose['item_change']])
    if pages>=2:
        findings=[]
        for i,f in enumerate(focus):
            text=prose['findings'][i] if i<len(prose['findings']) else None
            if text:findings.append({'title':text['title'],'paragraph':text['paragraph'],'questions':f['questions']})
        if findings:add('findings','Key findings',items=findings)
    if pages>=5 and themes and audience=='myself':
        theme_items=[]
        for i,t in enumerate(themes):
            text=prose['themes'][i] if i<len(prose['themes']) else None
            if text:theme_items.append({'title':text['title'],'paragraph':text['paragraph']})
        if theme_items:add('themes','Other patterns',items=theme_items)
    if pages>=2:
        options=[]
        for i,f in enumerate(focus):
            if i>=len(prose['actions']):break
            a=prose['actions'][i]
            options.append([str(i+1),', '.join(rows[q]['short'] for q in f['questions']),
                            a['option'],a['timing']])
        if options and audience!='employees':add('actions','Recommended next steps',rows=options,
            columns=['Priority','Focus area','Options to discuss with the team','Timing'],
            paragraphs=['The team agrees its own actions; these options are starting points for discussion.'])
    if audience!='senior_leadership':
        if pages>=4:
            add('guide','Team conversation guide',paragraphs=['A State of the Team conversation can follow four steps.'],
                steps=['Agree on the team’s most important performance goal.',
                       'Review the results together and ask what surprises people.',
                       'Choose one focus area and agree on actions with owners.',
                       'Return to the plan regularly to check what happened.'],questions=prose['questions'][:4])
        elif pages>=2:add('questions','Questions for the team conversation',questions=prose['questions'][:3])
    if audience=='senior_leadership' and pages>=2:
        p=d['recorded_progress'][0]
        add('progress','Recorded progress',paragraphs=[f"Managers marked {p['done']} of {p['total']} displayed issues as addressed. This records review, not measured improvement."])
    elif pages>=2 and audience!='employees':
        p=d['recorded_progress'][0];focus_areas=[rows[q]['short'] for f in focus for q in f['questions']]
        focus_areas=list(dict.fromkeys(focus_areas))[:(2 if pages==2 else 4)]
        add('followup','Follow-up',paragraphs=[f"Managers marked {p['done']} of {p['total']} displayed issues as addressed. The team can complete this table after discussion."],
            columns=['Focus area','Action agreed','Owner','Target date','Done'],rows=[[x,'','','','☐'] for x in focus_areas])
    if pages>=5 and audience=='myself':
        add('appendix','Appendix A · How to read this report',paragraphs=[
            'Scores average responses on a 1–5 scale. Engagement uses Q01–Q12; overall satisfaction (Q00) is separate.',
            f"Benchmark means pooled healthcare responses in {scope['year']}. The percentile ranks this team among 20 role-matched teams.",
            'Status is Above or Below at a score gap of at least 0.2 (0.1 for overall engagement); otherwise it is In line.',
            'Linked items describe association, not cause. A Unique Relationship differs from the benchmark correlation; it does not imply a score difference.'])
        pairs=[]
        seen=set()
        for r in figures.get('details',[]):
            for e in r.get('edges',[]):
                key=tuple(sorted((e['a'],e['b'])))
                if key in seen:continue
                seen.add(key)
                kind=r['type'].replace('Connected ','').replace(' Relationship','')
                pairs.append(f"{key[0]}–{key[1]} · {kind} · {display(e['team_r'],2)} / {display(e['benchmark_r'],2)}")
        if pairs:
            paired_rows=[[pairs[i],pairs[i+1] if i+1<len(pairs) else ''] for i in range(0,len(pairs),2)]
            add('appendix_table','Appendix B · Relationship statistics',
                columns=['Pair · type · team r / benchmark r']*2,rows=paired_rows)
    if pages>=6 and audience=='myself':
        for i,f in enumerate(focus[:min(5,pages-5)]):
            r=f.get('relationship')
            if not r:continue
            add('appendix','Finding detail · '+', '.join(f['questions']),paragraphs=[
                f"{r['type']} was displayed for this team and survey year. The full question wording and correlation evidence are listed in the report tables."])
            historical=figures.get('relationship_history',{}).get(r['label'],[])
            if historical:
                rows_history=[]
                for wave in historical:
                    pair_text='; '.join(f"{e['a']}–{e['b']}: {display(e['team_r'],2)} vs {display(e['benchmark_r'],2)}" for e in wave['edges'] if e['team_r'] is not None and e['benchmark_r'] is not None)
                    rows_history.append([str(wave['year']),'Yes' if wave['present'] else 'No',pair_text])
                add('appendix_table','Relationship history · '+', '.join(f['questions']),
                    columns=['Year','Displayed','Team r vs benchmark r'],rows=rows_history)
        if prose.get('feedback_summary'):
            add('appendix','Saved notes and feedback',paragraphs=prose['feedback_summary'][:3])
    # Section numbers are assigned after audience and length selection.
    n=0
    for s in sections:
        if not s['title'].startswith('Appendix') and not s['title'].startswith('Finding detail'):
            n+=1;s['number']=n
    next_steps=next((s['number'] for s in sections if s['title']=='Recommended next steps'),None)
    if next_steps and len(sections[0].get('paragraphs',[]))>1:
        sections[0]['paragraphs'][1]+=' See section '+str(next_steps)+' for options to discuss with the team.'
    return {'scope':scope,'audience':audience,'pages':pages,'respondents':d['respondents'],
            'sections':sections,'closing':'Team-level results only. Keep individual names out of notes.',
            'chart_data':{'gap':d['questions'][1:],'trend':d['history']},
            'status_policy':{'item':.2,'overall':.1}}
