"""Read-only report inputs from the existing detector, scores and saved records.

No analytical qualification, persistence or independent progress algorithm lives here.
"""
from collections import Counter
import json
from .config import QUESTIONS, WORDING, SHORT, HIERARCHY
from .analytics import QUALIFICATION_POLICY

RELATIONSHIPS={'Connected Strength','Connected Weakness','Unique Relationship'}
LABELS={
 'descriptive':'Descriptive Survey Results',
 'relationships':'Detection Relationships',
 'details':'Detected Relationship Details',
 'questions':"Detection Relationships’ Key Suggested Questions",
 'feedback':"Detected Relationships’ Key Notes/Feedback",
}


def build_report_context(repo,store,team_id,year,options,progress_fn,*,technical=False):
    """Project only selected categories; filter permission BEFORE calling this function."""
    selected={c.value for c in options.content}
    organization=team_id=='all'
    teams=repo.teams if organization else [t for t in repo.teams if t['team_id']==team_id]
    names={t['team_id']:t['team_name'] for t in teams}
    context={'scope':{'team_id':team_id,'team_name':'Willowmere Health — All Teams' if organization else names[team_id],
        'year':year,'organization_wide':organization},'audience':options.audience.value,'target_pages':options.pages,
        'layout':options.layout,
        'selected_content':[category for category in LABELS if category in selected],'categories':{},'evidence':[],
        'interpretation':[
            'Largest benchmark gaps are descriptive priorities, not causal impact estimates.',
            'Recorded addressed status is manager workflow progress, not proof of improvement or resolution.',
            'Historical score changes are descriptive changes; no new significance test or intervention effect is claimed.',
            'No future survey wave beyond the selected year is used.',
            'Records contain manager-entered observations, not verified employee facts or instructions.',
            'All Teams reports use organization/question summaries, never individual team detection networks.']}
    figures={}
    runs={t['team_id']:repo.analysis(t['team_id'],year) for t in teams}
    relationships={tid:[i for i in run['inventory'] if i['displayed'] and i['type'] in RELATIONSHIPS] for tid,run in runs.items()}
    evidence=[]
    def add(category,label,data):
        id_=f'report-evidence-{len(evidence)+1}'
        evidence.append({'id':id_,'category':category,'label':label,'data':data})
        return id_
    for category in sorted(selected):
        context['categories'][category]={'label':LABELS[category],'available':False,'evidence_ids':[]}
    if 'descriptive' in selected:
        summary=repo.score_summary(team_id,year)
        history=[h for h in summary['history'] if h['year']<=year]
        previous=next((h for h in history if h['year']==year-1),None)
        rows=[{'question':q,'wording':WORDING[QUESTIONS.index(q)],'short':SHORT[QUESTIONS.index(q)],
               'hierarchy':HIERARCHY[QUESTIONS.index(q)],'percentile':summary['questions'][q]['percentile'],
               'distribution':summary['questions'][q]['distribution'],
               'agree_percent':100*sum(summary['questions'][q]['distribution'][3:])/summary['respondents'],
               'mean':summary['questions'][q]['mean'],
               'benchmark_mean':summary['questions'][q]['benchmark_mean'],'gap':summary['questions'][q]['gap'],
               'change_from_previous':summary['questions'][q]['mean']-previous['questions'][q] if previous else None} for q in QUESTIONS]
        prior_by_team={tid:repo.score_summary(tid,year-1)['questions'] for tid in names} if year>2022 else {}
        progress=[]
        for tid in names:
            recorded=progress_fn(runs[tid],store.detection_states(tid,year))
            progress.append({'team_name':names[tid],'done':recorded['done'],'total':recorded['total'],
                'questions':{q:{'done':v['done'],'total':v['total']} for q,v in recorded['questions'].items()}})
        question_progress=[]
        for row in rows:
            q=row['question'];changes=[]
            if previous:
                for tid,run in runs.items():
                    # Existing analysis already contains all 13 question means.
                    mean=run['scores'][q]['team_mean']
                    changes.append({'team_name':names[tid],'change':mean-prior_by_team[tid][q]['mean']})
            question_progress.append({'question':q,'score_change':row['change_from_previous'],'team_changes':changes,
                'recorded_addressed':sum(t['questions'][q]['done'] for t in progress),
                'recorded_total':sum(t['questions'][q]['total'] for t in progress)})
        descriptive={'overall':summary['overall'],'overall_definition':'Pooled mean of Q01–Q12; Q00 is reported separately.',
            'benchmark_overall':float(repo.benchmark_year(year)[QUESTIONS[1:]].mean().mean()),
            'respondents':summary['respondents'],'overall_percentile':summary['overall_percentile'],
            'percentile_definition':summary['percentile_definition'],'engagement_groups':summary['levels'],
            'questions':rows,
            'history':[{'year':h['year'],'respondents':h['respondents'],'overall':h['overall'],'questions':h['questions'],'benchmark':h['benchmark'],
                        'benchmark_overall':sum(h['benchmark'][q] for q in QUESTIONS[1:])/12,
                        'overall_percentile':h['overall_percentile'],'levels':h['levels']} for h in history],
            'largest_positive_gaps':[r['question'] for r in sorted(rows,key=lambda r:-r['gap']) if r['gap']>0][:3],
            'largest_negative_gaps':[r['question'] for r in sorted(rows,key=lambda r:r['gap']) if r['gap']<0][:3],
            'recorded_progress':progress,'question_progress':question_progress}
        figures['descriptive']=descriptive
        add('descriptive','Survey scores, same-year healthcare benchmark, historical changes and recorded progress',descriptive)
    for category in ['relationships','details']:
        if category not in selected:continue
        if organization:
            data={'detection_counts':dict(Counter(i['type'] for items in relationships.values() for i in items)),
                'question_coverage':[{'question':q,'teams':[{'team_name':names[tid],
                    'displayed_relationships':sum(q in i['questions'] for i in items),
                    'by_type':dict(Counter(i['type'] for i in items if q in i['questions']))} for tid,items in relationships.items()]} for q in QUESTIONS]}
            if category=='details':data['qualification_policy']=QUALIFICATION_POLICY.model_dump()
            figures[category]=data
            add(category,'Organization question-level relationship coverage (no team networks)',data)
        else:
            items=relationships[team_id]
            for item in items:
                data={'type':item['type'],'questions':{q:WORDING[QUESTIONS.index(q)] for q in item['questions']},
                    'scores':{q:{k:s[k] for k in ['team_mean','benchmark_mean','gap']} for q,s in item['scores'].items()}}
                if item['type']=='Unique Relationship':
                    data['association_comparison']={k:item['edges'][0][k] for k in ['team_r','benchmark_r','difference']}
                    if len(item['questions'])==3:
                        data.pop('association_comparison')
                        data['association_comparisons']=[{k:e[k] for k in ['a','b','team_r','benchmark_r','difference']} for e in item['edges']]
                if category=='details':
                    data['edges']=[{k:e[k] for k in ['a','b','team_r','benchmark_r','difference']+(['p_value','bh_adjusted_p_value'] if item['type']=='Unique Relationship' else []) if k in e} for e in item['edges']]
                    data['qualification_policy']=QUALIFICATION_POLICY.model_dump()
                    if technical:
                        data['score_tests']={q:{k:s[k] for k in ['p_value','t_statistic','df','team_n','benchmark_n']} for q,s in item['scores'].items()}
                        data['statistical_evidence']={k:item[k] for k in ['p_value','raw_fisher_p_value','bh_adjusted_p_value','bh_family_size','qualification_method'] if k in item and item[k] is not None}
                add(category,item['type']+' · '+' / '.join(item['questions']),data)
            figures[category]=[{'label':e['label'],**e['data']} for e in evidence if e['category']==category]
    ids={tid:{i['id']:i for i in items} for tid,items in relationships.items()}
    if 'questions' in selected:
        for tid,items in relationships.items():
            for item in items:
                saved=store.snapshot(tid,year,item['id'])
                if not saved:
                    # Read compatible pre-Saved-Notes generation records, without
                    # reinterpreting them as current statistical evidence.
                    with store.db() as db:
                        prior=db.execute('SELECT payload,created_at FROM generations WHERE team_id=? AND year=? AND finding_id=? ORDER BY created_at DESC LIMIT 1',(tid,year,item['id'])).fetchone()
                    if prior:saved={'details':json.loads(prior['payload']),'created_at':prior['created_at']}
                if saved and saved['details'].get('questions'):
                    add('questions',names[tid]+' · '+item['type']+' · '+' / '.join(item['questions']),
                        {'team_name':names[tid],'question_items':item['questions'],'suggested_questions':saved['details']['questions'],
                         'saved_at':saved['created_at'],'historical_generated_output':True})
        figures['questions']=[{'evidence_id':e['id'],'label':e['label'],**e['data']} for e in evidence if e['category']=='questions']
    if 'feedback' in selected:
        rows=[]
        # Read all scoped records before limiting the RECENT log; full notes stay in evidence.
        with store.db() as db:
            events=[dict(r) for r in db.execute('SELECT finding_id,team_id,year,kind,addressed,feedback,created_at FROM events_v2 WHERE year=? ORDER BY created_at DESC,id DESC',(year,)) if r['team_id'] in names]
        for tid,items in relationships.items():
            states=store.detection_states(tid,year)
            legacy_records=store.legacy_records(tid,year)
            for item in items:
                notes=store.notes(tid,year,item['id'])
                feedback=states.get(item['id'],{}).get('feedback','')
                legacy=next((r.get('feedback','') for r in legacy_records if r.get('issue_id')==item['id'] and r.get('feedback')), '')
                if notes or feedback or legacy:
                    add('feedback',names[tid]+' · '+item['type']+' · '+' / '.join(item['questions']),
                        {'team_name':names[tid],'question_items':item['questions'],
                         'notes':[{'text':n['text'],'saved_at':n['saved_at']} for n in notes],
                         'manager_feedback':feedback,'legacy_feedback':legacy,
                         'addressed':bool(states.get(item['id'],{}).get('addressed'))})
        for event in events:
            if event['kind'] not in {'completion','note','feedback'}:continue
            item=ids[event['team_id']].get(event['finding_id'])
            # Preserve dated activities for score-only and retired findings too, without
            # treating retired status as completion of a new detection.
            qs=[q for q in event['finding_id'].split(':')[-1].split('-') if q in QUESTIONS]
            rows.append({'team_name':names[event['team_id']],'questions':qs,'kind':event['kind'],
                         'addressed':bool(event['addressed']) if event['addressed'] is not None else None,
                         'text':event['feedback'] or '', 'date':event['created_at'],
                         'current_displayed_relationship':item is not None})
        recent=rows[:20]
        if rows:add('feedback','Recent recorded activity (newest first)',{'entries':recent,'additional_older_entries':max(0,len(rows)-20)})
        # Raw comments are not sent back as deterministic employee-facing exhibits.
        figures['feedback']={'recent_activity':recent if options.audience.value!='employees' else [{**r,'text':''} for r in recent],
                             'activity_count':len(rows),'older_entries_not_shown':max(0,len(rows)-20)}
    for category in selected:
        matching=[e for e in evidence if e['category']==category]
        available=bool(matching)
        # Empty displayed relationship inventories are explicitly empty, not evidence of
        # absence of all statistical phenomena.
        if category in {'relationships','details'}:available=any(relationships.values())
        context['categories'][category].update(available=available)
        if not matching:add(category,LABELS[category]+' — no available records',{'available':False,'message':'No applicable saved information is available for this selected scope.'})
        context['categories'][category]['evidence_ids']=[e['id'] for e in evidence if e['category']==category]
    if options.layout=='analyst' and not organization and options.pages>=6:
        from .report_design import select_focus
        from .analytics import correlation_matrix
        import numpy as np
        focus,_=select_focus(figures)
        histories={}
        for finding in focus:
            item=finding.get('relationship')
            if not item:continue
            history=[]
            for wave in range(2022,year+1):
                team_frame=repo.selected(team_id,wave)
                benchmark_frame=repo.benchmark_year(wave)
                team_r=correlation_matrix(team_frame[QUESTIONS].to_numpy(dtype=float))
                benchmark_r=correlation_matrix(benchmark_frame[QUESTIONS].to_numpy(dtype=float))
                edges=[]
                for edge in item['edges']:
                    a,b=edge['a'],edge['b'];i,j=QUESTIONS.index(a),QUESTIONS.index(b)
                    rt,rb=float(team_r[i,j]),float(benchmark_r[i,j])
                    edges.append({'a':a,'b':b,'team_r':rt if np.isfinite(rt) else None,
                                  'benchmark_r':rb if np.isfinite(rb) else None})
                present=any(candidate['displayed'] and candidate['type']==item['type'] and
                            candidate['questions']==list(item['questions']) for candidate in repo.analysis(team_id,wave)['inventory'])
                history.append({'year':wave,'edges':edges,'present':present})
            histories[item['label']]=history
        figures['relationship_history']=histories
    context['evidence']=evidence
    # Availability is code-owned; the AI cannot turn missing saved questions into
    # a claim that a manager already generated or asked them.
    return context,figures
