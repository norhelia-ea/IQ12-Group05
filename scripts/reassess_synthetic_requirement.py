"""Read-only downstream analysis; no synthesis, production mutation or API use."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'backend'))

from itertools import combinations
import hashlib
import json
import numpy as np
import pandas as pd

from iq12 import analytics
from iq12.config import QUESTIONS
from iq12.data import DataRepository
from data_generation.candidate_analysis import analyze_dataset, correlation_rows, distribution, aggregate, BIN_LABELS
from data_generation.varied_correlations import load_tables
from data_generation.v3_analysis import protected_hashes, history_hashes


def md(frame):
    def cell(v):
        if isinstance(v,(float,np.floating)):
            return f'{v:.3e}' if 0<abs(v)<.0001 else f'{v:.4f}'
        return str(v)
    return '\n'.join(['| '+' | '.join(frame.columns)+' |','| '+' | '.join(['---']*len(frame.columns))+' |']+
                     ['| '+' | '.join(cell(v) for v in r)+' |' for r in frame.itertuples(index=False,name=None)])


def describe(frame,**context):
    d=distribution(frame.r)
    bins=d.pop('bins')
    return {**context,**d,**bins,'percent_strict_040_085':float(100*((frame.r>.4)&(frame.r<.85)).mean())}


def benchmark_diagnostics(repo):
    records=[]
    for year in range(2022,2027):
        frame=repo.benchmark_year(year)
        x=frame[QUESTIONS].to_numpy(float);mean=x.mean(0)
        cov=np.cov(x,rowvar=False,ddof=0)
        within=np.zeros((13,13));between=np.zeros((13,13));team_rs=[]
        for _,group in frame.groupby('team_id'):
            y=group[QUESTIONS].to_numpy(float);mu=y.mean(0);weight=len(y)/len(x)
            within+=weight*np.cov(y,rowvar=False,ddof=0)
            between+=weight*np.outer(mu-mean,mu-mean)
            team_rs.append(analytics.correlation_matrix(y))
        np.testing.assert_allclose(cov,within+between,atol=1e-12)
        rs=np.array(team_rs);denom=np.sqrt(np.outer(np.diag(cov),np.diag(cov)))
        assert len(rs)==220 and np.isfinite(rs).all()
        pooled=analytics.correlation_matrix(x)
        np.testing.assert_allclose(pooled,(within+between)/denom,atol=1e-12)
        for a,b in combinations(range(13),2):
            vals=rs[:,a,b]
            records.append(dict(year=year,a=QUESTIONS[a],b=QUESTIONS[b],benchmark_n=len(frame),benchmark_teams=len(rs),
                                pooled_r=pooled[a,b],mean_team_r=vals.mean(),median_team_r=np.median(vals),
                                min_team_r=vals.min(),q25_team_r=np.quantile(vals,.25),q75_team_r=np.quantile(vals,.75),max_team_r=vals.max(),
                                pooled_minus_mean_team_r=pooled[a,b]-vals.mean(),
                                within_covariance_component=within[a,b],between_covariance_component=between[a,b],
                                within_component_on_pooled_r_scale=within[a,b]/denom[a,b],
                                between_component_on_pooled_r_scale=between[a,b]/denom[a,b]))
    return pd.DataFrame(records)


def run(check_only=False):
    out=ROOT/'analysis/data_synthesis_reassessment';report=ROOT/'docs/DATA_SYNTHESIS_REQUIREMENT_REASSESSMENT.md'
    if (out.exists() or report.exists()) and not check_only:raise FileExistsError('Existing audit outputs preserved; use --check-only to recompute without writes')
    before=protected_hashes(ROOT);hist=history_hashes(ROOT/'runtime/iq12.sqlite3')
    dbfile=ROOT/'runtime/iq12.sqlite3';dbhash=hashlib.sha256(dbfile.read_bytes()).hexdigest() if dbfile.exists() else None
    policy=analytics.QUALIFICATION_POLICY.model_dump()
    repo=DataRepository()
    sets={'Original':repo.tables['willowmere'],
          'V2':load_tables(ROOT/'data_generation/willowmere/candidates/varied_correlations_v2/outputs'),
          'V3':load_tables(ROOT/'data_generation/willowmere/candidates/varied_correlations_v3/outputs')}
    frames=[];counts=[];distributions=[];edge_distributions=[];gates=[]
    for label,tables in sets.items():
        corr=correlation_rows(label,tables);frames.append(corr)
        cy=corr[corr.scope=='team_year']
        distributions.append(describe(cy,dataset=label,scope='all_55_contexts',team='all',year='2022-2026'))
        for (tid,year),f in cy.groupby(['team_id','year']):
            name=next(t['team_name'] for t in repo.teams if t['team_id']==tid)
            distributions.append(describe(f,dataset=label,scope='team_year',team=name,year=year))
        for tid,f in cy.groupby('team_id'):
            name=next(t['team_name'] for t in repo.teams if t['team_id']==tid)
            distributions.append(describe(f,dataset=label,scope='team_all_years',team=name,year='2022-2026'))
        for year,f in cy.groupby('year'):
            distributions.append(describe(f,dataset=label,scope='all_teams_one_year',team='all',year=year))
        for year,f in corr[corr.scope=='pooled_organization_year_diagnostic'].groupby('year'):
            distributions.append(describe(f,dataset=label,scope='organization_year_pooled',team='all',year=year))
        rows,findings,_=analyze_dataset(label,tables,repo.benchmark)
        counts.append(rows)
        # Display-edge instances vs distinct visible pair/context keys, at official .75.
        edges=[]
        for item in findings:
            if item['threshold_exclusive']==.75 and item['displayed']:
                for e in item['edges']:
                    edges.append({'dataset':label,'team_id':item['team_id'],'year':item['year'],'a':e['a'],'b':e['b'],'r':e['team_r']})
        ef=pd.DataFrame(edges)
        for scope,f in [('displayed_edge_appearances',ef),('distinct_displayed_pair_context',ef.drop_duplicates(['team_id','year','a','b']))]:
            edge_distributions.append(describe(f,dataset=label,scope=scope,team='all',year='2022-2026'))
        for team in repo.teams:
            for year in range(2022,2027):
                survey=tables['synthetic_engagement'];x=survey[(survey.team_id==team['team_id'])&(survey.survey_year==year)]
                b=repo.benchmark_year(year);_,scores,rt=analytics.candidates(x,b,team['team_id'],year)
                rb=analytics.correlation_matrix(b[QUESTIONS].to_numpy(float))
                for ia,ib in combinations(range(13),2):
                    a,c=QUESTIONS[ia],QUESTIONS[ib];sa,sb=scores[a],scores[c]
                    fisher=analytics.fisher(rt[ia,ib],rb[ia,ib],len(x),len(b))
                    gates.append(dict(dataset=label,team=team['team_name'],team_id=team['team_id'],year=year,a=a,b=c,
                                      team_r=rt[ia,ib],benchmark_r=rb[ia,ib],difference=fisher['difference'],
                                      abs_difference=abs(fisher['difference']),fisher_z=fisher['z'],p_value=fisher['p_value'],
                                      team_n=len(x),benchmark_n=len(b),a_p=sa['p_value'],b_p=sb['p_value'],a_gap=sa['gap'],b_gap=sb['gap'],
                                      both_significant=sa['p_value']<=.05 and sb['p_value']<=.05,
                                      same_direction=sa['gap']*sb['gap']>0,
                                      strength_scores=sa['p_value']<=.05 and sb['p_value']<=.05 and sa['gap']>0 and sb['gap']>0,
                                      weakness_scores=sa['p_value']<=.05 and sb['p_value']<=.05 and sa['gap']<0 and sb['gap']<0))
    corr=pd.concat(frames,ignore_index=True);counts=pd.concat(counts,ignore_index=True)
    dist=pd.DataFrame(distributions);edge_dist=pd.DataFrame(edge_distributions);gates=pd.DataFrame(gates)
    for frame in [dist,edge_dist]:
        for index,b in enumerate(BIN_LABELS,1):frame[f'bin_{index}_percent']=100*frame[b]/frame.n
    totals=aggregate(counts,['dataset','threshold_exclusive'])
    bench=benchmark_diagnostics(repo)
    assert len(corr[corr.scope=='team_year'])==12870
    assert len(corr[corr.scope=='pooled_organization_year_diagnostic'])==1170
    assert len(counts)==495 and len(gates)==12870 and len(bench)==390
    # Reconcile fresh calculations with prior raw correlations and all official counts.
    prior_corr=pd.read_csv(ROOT/'data_generation/willowmere/candidates/varied_correlations_v3/analysis/correlations.csv')
    # CSV mixed years are string-normalized for the optional all-waves scope.
    old=prior_corr.copy();old['year']=old.year.astype(str);new=corr.copy();new['year']=new.year.astype(str)
    merged=new.merge(old,on=['dataset','scope','team_id','year','a','b'],suffixes=('_now','_prior'))
    assert len(merged)==len(corr)
    np.testing.assert_allclose(merged.r_now,merged.r_prior,atol=1e-14)
    prior_counts=pd.read_csv(ROOT/'analysis/statistical_detection_audit/all_contexts.csv')
    merged_counts=counts[counts.threshold_exclusive==.75].merge(prior_counts,on=['dataset','team_id','year'],suffixes=('_now','_prior'))
    assert len(merged_counts)==165
    for c in counts.columns:
        if c+'_now' in merged_counts and c+'_prior' in merged_counts and c not in {'team'}:
            assert np.array_equal(merged_counts[c+'_now'],merged_counts[c+'_prior']),c
    assert analytics.QUALIFICATION_POLICY.model_dump()==policy
    for (label,tid,year),g in gates.groupby(['dataset','team_id','year']):
        for threshold in [.7,.725,.75]:
            n=counts[(counts.dataset==label)&(counts.team_id==tid)&(counts.year==year)&(counts.threshold_exclusive==threshold)].iloc[0]
            assert n.raw_unique_relationship==int((g.p_value<=.05).sum())
            assert n.raw_connected_strength_pairs==int(((g.team_r>threshold)&g.strength_scores).sum())
            assert n.raw_connected_weakness_pairs==int(((g.team_r>threshold)&g.weakness_scores).sum())
            connected_edges=set()
            for kind,flag in [('strength','strength_scores'),('weakness','weakness_scores')]:
                edges={tuple(sorted([r.a,r.b])) for r in g[(g.team_r>threshold)&g[flag]].itertuples()}
                trios=[qs for qs in combinations(QUESTIONS,3) if all(e in edges for e in combinations(qs,2))]
                covered={e for qs in trios for e in combinations(qs,2)}
                assert n[f'raw_connected_{kind}_trios']==len(trios)
                assert n[f'displayed_connected_{kind}_trios']==len(trios)
                assert n[f'displayed_connected_{kind}_pairs']==len(edges-covered)
                connected_edges|=edges
            raw_unique={tuple(sorted([r.a,r.b])) for r in g[g.p_value<=.05].itertuples()}
            assert n.displayed_unique_relationship==len(raw_unique-connected_edges)
    if check_only:
        expected_outputs={'correlations.csv':corr,'correlation_distributions.csv':dist,
                          'displayed_edge_distributions.csv':edge_dist,'team_year_detection_counts.csv':counts,
                          'overall_detection_counts.csv':totals,'pair_gates.csv':gates,'benchmark_pooling_diagnostics.csv':bench}
        for name,frame in expected_outputs.items():
            if (out/name).exists():
                assert (out/name).read_text()==frame.to_csv(index=False,float_format='%.17g'),name
        assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in before.items())
        assert history_hashes(ROOT/'runtime/iq12.sqlite3')==hist
        assert not dbfile.exists() or hashlib.sha256(dbfile.read_bytes()).hexdigest()==dbhash
        assert analytics.QUALIFICATION_POLICY.model_dump()==policy
        print(json.dumps({'check_only':'PASS','contexts':len(counts),'within_team_coefficients':12870,
                          'annual_organization_coefficients':1170,'benchmark_team_coefficients':85800,
                          'official_contexts_reconciled':165,'CSV_reproduction':'7 files byte-identical',
                          'independent_pair_trio_suppression_checks':495,
                          'existing_source_and_docs_unchanged':len(before),'SQLite_history_tables_unchanged':len(hist),
                          'SQLite_database_bytes_unchanged':True,'production_policy_unchanged':True}))
        return
    out.mkdir(parents=True)
    outputs={'correlations.csv':corr,'correlation_distributions.csv':dist,'displayed_edge_distributions.csv':edge_dist,
             'team_year_detection_counts.csv':counts,'overall_detection_counts.csv':totals,'pair_gates.csv':gates,
             'benchmark_pooling_diagnostics.csv':bench}
    for name,frame in outputs.items():frame.to_csv(out/name,index=False,float_format='%.17g')
    write_report(report,dist,edge_dist,totals,counts,gates,bench)
    changed=[p for p,h in before.items() if hashlib.sha256((ROOT/p).read_bytes()).hexdigest()!=h]
    assert not changed,changed
    assert history_hashes(ROOT/'runtime/iq12.sqlite3')==hist
    assert not dbfile.exists() or hashlib.sha256(dbfile.read_bytes()).hexdigest()==dbhash
    evidence={'protected_existing_files_unchanged':len(before),'sqlite_non_session_tables_unchanged':len(hist),
              'sqlite_database_bytes_unchanged':True,'contexts_recomputed':495,'within_team_correlations':12870,
              'annual_organization_correlations':1170,'benchmark_team_correlations':85800,
              'official_counts_reconciled':165,'covariance_decomposition':'all five years passed',
              'production_policy_unchanged':policy,'source_hashes':before,'history_hashes':hist,
              'output_hashes':{name:hashlib.sha256((out/name).read_bytes()).hexdigest() for name in outputs}}
    (out/'verification.json').write_text(json.dumps(evidence,indent=2)+'\n')
    print(totals[['dataset','threshold_exclusive','displayed_score_difference','displayed_unique_relationship','displayed_connected_strength','displayed_connected_weakness','two_node_detections','three_node_detections','distinct_progress_items']].to_string(index=False))
    print('Created',report.relative_to(ROOT),'and 7 analysis CSVs; protected files/history unchanged.')


def write_report(path,dist,edge_dist,totals,counts,gates,bench):
    overall=dist[dist.scope=='all_55_contexts'].copy()
    pooled=dist[dist.scope=='organization_year_pooled'].copy()
    def bins_table(frame,index):
        rows=[]
        for _,r in frame.iterrows():
            rows.append({**{k:r[k] for k in index},'N pairs':int(r.n),
                         **{f'B{i+1}':f'{int(r[b])} ({100*r[b]/r.n:.2f}%)' for i,b in enumerate(BIN_LABELS)}})
        return md(pd.DataFrame(rows))
    def scope_table(frame):
        f=frame[['dataset','scope','year','n','minimum','median','mean','maximum','std_population','negative_count','percent_strict_040_085','percent_070_to_080']].copy()
        f=f.rename(columns={'percent_strict_040_085':'% .40<r<.85','percent_070_to_080':'% .70<=r<.80','std_population':'SD'})
        return md(f)
    comparison=[];gatecounts=[]
    for label,g in gates.groupby('dataset',sort=False):
        official=totals[(totals.dataset==label)&(totals.threshold_exclusive==.75)].iloc[0]
        sig=g[g.p_value<=.05]
        comparison.append(dict(dataset=label,raw_Unique=len(sig),displayed_Unique=int(official.displayed_unique_relationship),
                               suppressed_Unique=len(sig)-int(official.displayed_unique_relationship),
                               stronger=int((sig.difference>0).sum()),weaker=int((sig.difference<0).sum()),
                               median_abs_delta_all=g.abs_difference.median(),median_abs_delta_qualified=sig.abs_difference.median(),
                               abs_delta_lt_010=int((sig.abs_difference<.1).sum()),
                               abs_delta_010_020=int(((sig.abs_difference>=.1)&(sig.abs_difference<.2)).sum()),
                               abs_delta_ge_020=int((sig.abs_difference>=.2).sum())))
        gatecounts.append(dict(dataset=label,all_pairs=len(g),r_gt_075=int((g.team_r>.75).sum()),
                               both_Welch=int(g.both_significant.sum()),
                               same_direction_Welch=int((g.strength_scores|g.weakness_scores).sum()),
                               qualifying_Strength_pairs=int(((g.team_r>.75)&g.strength_scores).sum()),
                               qualifying_Weakness_pairs=int(((g.team_r>.75)&g.weakness_scores).sum())))
    comparison=pd.DataFrame(comparison)
    medbench=bench.groupby('year').agg(pooled_r_min=('pooled_r','min'),pooled_r_median=('pooled_r','median'),pooled_r_max=('pooled_r','max'),
                                     median_within_team_r=('median_team_r','median'),
                                     median_pooled_minus_mean_team_r=('pooled_minus_mean_team_r','median'),
                                     median_between_component_on_r_scale=('between_component_on_pooled_r_scale','median')).reset_index()
    ns=gates[(gates.dataset=='Original')&(gates.team=='Nursing')&(gates.year==2026)&(gates.p_value<=.05)]
    nex=ns.nlargest(5,'abs_difference').merge(bench.drop(columns='benchmark_n'),on=['year','a','b'])
    ns75=ns[ns.team_r>.75]
    raw75=totals[totals.threshold_exclusive==.75]
    threshold=totals[['dataset','threshold_exclusive','displayed_score_difference','displayed_unique_relationship',
                      'displayed_connected_strength','displayed_connected_weakness','two_node_detections',
                      'three_node_detections','retained_total','distinct_progress_items']].copy()
    threshold=threshold.rename(columns={'threshold_exclusive':'Connected r >','displayed_score_difference':'Score',
        'displayed_unique_relationship':'Unique','displayed_connected_strength':'Strength','displayed_connected_weakness':'Weakness',
        'two_node_detections':'2-node','three_node_detections':'3-node','retained_total':'Total displayed','distinct_progress_items':'Progress'})
    connected_sizes=totals[['dataset','threshold_exclusive','raw_connected_strength_pairs','raw_connected_strength_trios',
                           'displayed_connected_strength_pairs','displayed_connected_strength_trios',
                           'raw_connected_weakness_pairs','raw_connected_weakness_trios',
                           'displayed_connected_weakness_pairs','displayed_connected_weakness_trios']].copy()
    team_table=dist[dist.scope=='team_all_years'][['dataset','team','n','minimum','median','maximum','std_population','percent_strict_040_085','percent_070_to_080']]
    year_table=dist[dist.scope=='all_teams_one_year']
    # Drift is descriptive: same 78 pairs, adjacent years within each team.
    drifts=[]
    for (dataset,team),g in dist[dist.scope=='team_year'].groupby(['dataset','team']):
        drifts.append(dict(dataset=dataset,team=team,min_annual_median=g['median'].min(),max_annual_median=g['median'].max(),
                           median_range=g['median'].max()-g['median'].min(),
                           min_percent_in_range=g.percent_strict_040_085.min(),max_percent_in_range=g.percent_strict_040_085.max()))
    top_drift=pd.DataFrame(drifts).sort_values('median_range',ascending=False).head(9)
    percentages=raw75[['dataset','displayed_unique_relationship','displayed_connected_strength','displayed_connected_weakness']].copy()
    percentages['Connected']=percentages.displayed_connected_strength+percentages.displayed_connected_weakness
    percentages['Unique_share_of_displayed_relationships_percent']=100*percentages.displayed_unique_relationship/(percentages.displayed_unique_relationship+percentages.Connected)
    parts=[
    '# Reassessing synthetic data against the original correlation-diversity requirement\n\nAnalysis only. Original and inactive V2/V3 were recalculated from existing CSVs using the current unchanged detector. V4 was not generated or implemented.\n',
    '## 1. Direct assessment\n',
    '**The request has been partially met, not wholly missed.** V2 and V3 genuinely broaden correlation distributions within teams and in pooled organization data. V2 also improves absolute Connected counts and trio availability. Neither candidate achieves a balanced detection mix; V3 moves further toward Unique findings. A more elaborate four-factor model is not necessary to satisfy the original correlation-diversity request, and is not supported as the simplest next step.\n',
    '| Aspect of original request | Verified assessment |\n| --- | --- |\n| More varied within-team correlations | Met descriptively by V2/V3 relative to Original: SD rises .0844 → .1311/.1389; full bins and all 55 contexts below. This is not proof of greater realism. |\n| More varied organization correlations | Met descriptively: annual pooled spreads widen, with varying results by year. Neither candidate is required to hit exact .40/.85 extrema. |\n| More correlations inside .40–.85 | Not a literal improvement: Original already has 98.72% in that interval; V2 90.54%, V3 77.44%. Wider spread adds weak edges below .40. A high interval share and broad spread are different goals. |\n| More variety beyond Unique | V2 makes a measurable improvement: displayed Connected Strength+Weakness rise 50 → 68 and trios 5 → 24 at .75. Unique still dominates and trios concentrate in a few teams. V3 has 41 Connected and one trio; not an improvement on this aspect. |\n| Three-threshold results | Met by current read-only recalculation of all 495 dataset/team/year/scenario analyses. Alternative thresholds are counterfactuals only. |\n| Guarantee every team has a balanced demo | Neither the original request nor valid stochastic synthesis justifies forcing such an outcome. No numerical detection target is introduced. |\n',
    'The original request specifies no acceptable Connected share, equal mix or per-team minimum. Thus V2 cannot fairly be called a complete failure: Connected volume improves 36%, while Unique volume rises about 14.8%, and the Connected share of displayed relationships improves slightly. Whether that is sufficient for the intended demonstration is a stakeholder judgment, not a numerical acceptance rule already in the requirements.\n',
    'However, merely escaping .70–.80 is not enough: only **69.70% of V2’s distinct displayed edges** and **40.56% of V3’s** lie inside .40–.85, versus **94.88% in Original**. Much of the new selected variation is weaker than the intended interval. This is a concrete shortfall relative to the requested emphasis, even though wider dispersion itself was achieved. It argues against repeating an indiscriminate reduction of common dependence.\n',
    '**Recommendation:** pause the proposed four-factor V4. If a fresh candidate is approved, prefer a minimal hierarchy-free measurement revision of the original generator, using the original longitudinal framework and a transparent item-level signal/noise design. Do not promise fewer Unique findings; preserve the benchmark and statistical methodology. A dataset-only change cannot guarantee both wider correlations and a balanced detector mix.\n',
    '## 2. Scope, evidence and counting definitions\n\nPrimary requirement is the original “Data Synthesis — More Varied Correlations” text reproduced in the current reassessment request. `Goal Prompting/IQ12_Codex_Goal_Promp v2.docx` §§3, 4.1–4.8 and 5 remains authoritative for schema and statistics. Read alongside `docs/STATISTICAL_DETECTION_AUDIT.md` §§3–8; `docs/SYNTHETIC_DATA_VARIATION_CANDIDATE.md` §§1–5; `docs/SYNTHETIC_DATA_VARIATION_V3.md` §§3–14; and `docs/DATA_SYNTHESIS_V4_MODEL_SPECIFICATION.md` §§1, 4–9 and 12–15. Prior documents are not edited by this reassessment.\n\nCurrent code inspected: `data_generation/generator.py::generate` (especially factors/loadings/noise lines 42–54), `varied_correlations.py::generate_candidate`, `ordinal_v3.py::OrdinalV3Config` and `generate`; `backend/iq12/analytics.py::correlation_matrix`, `fisher`, `welch_from_summary`, `connected_qualifies`, `candidates`, `map_issues`; `data.py::benchmark_year`; `contracts.py::V2QualificationPolicy` and `DetectionPresentationContract`. The separate analysis helper `candidate_analysis.py::scenario_engine` privately loads the same analytics source for counterfactual thresholds. It never patches production globals.\n\nThere are 78 unordered Q00–Q12 pairs per team/year and **4,290 per dataset** across 55 contexts, each weighted equally as a coefficient, not by team size. Annual organization pooling gives **78 coefficients per year** from 1,000 employees, or 390 per dataset over five annual scopes. Pooling all five waves is an optional descriptive output only, not five times as many independent people or additional official detections. Team sample sizes are 45–220; each benchmark wave has 20,069 respondents.\n\nBins used throughout: **B1** r<.40; **B2** [.40,.50); **B3** [.50,.60); **B4** [.60,.70); **B5** [.70,.75); **B6** [.75,.80); **B7** [.80,.85]; **B8** r>.85. Negatives are included in B1 and separately counted, not added twice. Target share is strict .40<r<.85; no measured coefficient equals .40 or .85, so inclusive endpoints give the same results. SD is descriptive population SD across the selected coefficients, not a standard error.\n',
    '## 3. Full correlation distributions, not only detected relationships\n\n### All 55 team/year contexts, aggregate\n',
    bins_table(overall,['dataset']),
    '\n'+scope_table(overall),
    '\nThe initial premise referred to **detected relationships**, not every pair. We therefore separately inspected displayed-edge appearances (an edge can recur in overlapping trios) and distinct visible pair/context keys. Neither denominator should be substituted for the complete 4,290-pair distribution.\n',
    scope_table(edge_dist),
    '\n'+md(edge_dist[['dataset','scope','n','percent_070_to_080','percent_strict_040_085']]),
    '\n**The stakeholder observation was correct for the displayed subset:** Original has 79.05% of distinct displayed pair/context edges in .70–.80 (79.09% when counting repeated edge appearances). That is very different from 32.26% of **all** team/year correlations. V2 lowers the distinct displayed-edge concentration to 36.84%, V3 to 10.17%. Thus the correlation-diversity improvement is real even in the selected relationships; it must not be confused with producing more Connected classifications. The detected subset is selected by the rules, so it cannot describe the full survey covariance distribution.\n',
    '### Every annual pooled organization distribution\n',
    bins_table(pooled,['dataset','year']),
    '\n'+scope_table(pooled),
    '\nThese are correlations calculated from pooled individual Willowmere responses within each year, not means of team correlations and not official team detections. Differences in team means and covariance structures contribute to them.\n',
    '### Distribution differences between teams\n\nEach row aggregates 390 team/year coefficients (78×5), without pooling different waves into a single employee correlation.\n',
    md(team_table),
    '\n### Distribution differences between years across all teams\n\nEach row contains 858 separate team/year coefficients (11×78). This is distinct from the 78 organization-pooled coefficients above.\n',
    bins_table(year_table,['dataset','year']),
    '\n'+scope_table(year_table),
    '\nLargest observed ranges in a team’s annual median r (descriptive, not independent-wave inference):\n',
    md(top_drift),
    '\n### Every one of the 55 team/year distributions, for each dataset\n\nThe bin vector is [B1,…,B8], denominator 78 per row. Full-precision coefficients and bin percentages are available in the supporting CSVs. No zero/weak/negative pairs were omitted.\n'
    ]
    for label in ['Original','V2','V3']:
        f=dist[(dist.scope=='team_year')&(dist.dataset==label)].copy()
        f['[B1..B8]']=f.apply(lambda r:', '.join(str(int(r[b])) for b in BIN_LABELS),axis=1)
        parts += ['\n#### '+label+'\n',md(f[['team','year','minimum','median','maximum','std_population','negative_count','percent_strict_040_085','[B1..B8]']])]
    parts += [
    '\n## 4. Why Unique Relationships dominate\n\n### Statistical qualification, before display\n',
    md(comparison),
    '\nAll rows sum 4,290 pair tests per dataset. “Stronger/weaker” compares team r with benchmark r and does not mean good/bad. Practical-difference bins describe qualifying raw pairs, not new automatic gates. No correction is applied in production, as expressly required by v2 §4.6. Prior BH/Holm calculations remain diagnostic, not an approved remedy.\n',
    '### What changed between datasets\n\n- **V2:** raw Fisher-qualified Unique rises 1,072 → 1,251 (+179). Suppressed Unique rises 56 → 85 (+29), giving a displayed increase of 150. V2’s item/team/year category frequencies and score tests are unchanged; the changed joint response structure alone changes Fisher comparisons. More Connected suppression partly offsets, rather than causes, the Unique increase.\n- **V3:** raw Unique rises 1,072 → 1,582 (+510). Suppressed Unique falls 56 → 42, giving a displayed increase of 524. Its newly generated means/correlations and weaker average team associations change both score qualification and correlation contrasts. No threshold was applied to Unique r.\n\nThese arithmetic facts identify qualification versus presentation effects. They do not quantify the separate causal contribution of loading changes, ordinal attenuation, mean shifts and sampling error; those would require prespecified controlled simulations, not available in this read-only comparison.\n',
    '### Connected qualification is a different intersection of requirements\n',
    md(pd.DataFrame(gatecounts)),
    '\nBoth participating scores must pass two-sided Welch p≤.05 in the **same direction**, and team r must be strictly >.75. Every trio must pass all three edges and all three score gates. Many modest-to-strong or below-threshold correlations therefore cannot become Connected. A significant Fisher difference needs neither significant score differences nor high team r; a team r=.45 can be Unique versus a benchmark r=.65, but never Connected under .75. Spreading associations below .75 can improve covariance diversity while reducing Connected opportunities.\n\nOriginal Nursing 2026 illustrates the distinction: 41 Unique pairs, with modest differences (.078821–.165449), but only three team pairs >.75. Their score-direction/Welch failures prevent any Connected finding. That is not a deduplication error.\n',
    '### Pooled benchmark heterogeneity: measured decomposition\n\nBenchmark covariance was decomposed using all 220 teams in each year, with employee-size weights and population (ddof=0) covariances:\n\n```text\nCov_total = sum_g w_g Cov_g + sum_g w_g (mean_g−mean)(mean_g−mean)ᵀ\nr_pooled = (within covariance + between covariance) / total marginal SD product\n```\n\nBoth matrix identities were numerically verified in all five years. Average team correlations are diagnostic summaries, not the official reference and not interchangeable with pooled correlation. “Between component” below is covariance divided by pooled marginal SDs; it is not a standalone correlation.\n',
    md(medbench),
    '\nExamples: the five largest Original Nursing 2026 qualifying differences compared with the benchmark’s actual team distribution (220 teams per pair):\n',
    md(nex[['a','b','team_r','benchmark_r','difference','p_value','team_n','benchmark_n','median_team_r','q25_team_r','q75_team_r','within_component_on_pooled_r_scale','between_component_on_pooled_r_scale']]),
    '\n**Confirmed:** within-team and pooled reference covariance describe different mixtures; the decomposition exposes nonzero between-team contributions. **Reasonable inference:** separately drawn measurement/mean parameters and the pooled population comparison can make many pairs differ together. **Not established:** pooling always reduces correlations, that one mechanism caused all Unique findings, or that a different benchmark would remove them. Between-group covariance and marginal variance changes can raise or lower pooled r. No alternative benchmark is substituted or fitted.\n',
    '### Fisher significance and sample size\n\nCurrent Fisher z = [atanh(rt)−atanh(rb)] / sqrt[1/(nt−3)+1/(nb−3)]. Each year uses disjoint team/benchmark respondents, but the benchmark is reused across teams/pairs and employees repeat across years. The normal approximation treats individual rows as independent and has no cluster adjustment. Five-category items and heterogeneous populations limit its idealized assumptions. Large benchmark N does not remove the team’s sampling uncertainty; smaller teams need larger transformed differences.\n\nMagnitude r, difference Δr, Fisher p, benchmark-relative means and manager actionability are five different quantities. Unadjusted tests across many dependent pairs can produce a large exploratory inventory; none of these numbers alone counts independently verified business problems. More complex synthesis cannot cure an estimand, multiplicity or progress-semantics concern while leaving the detector unchanged.\n',
    '## 5. Three-threshold detection comparison\n\n**Only >.75 is production. >.70 and >.725 are diagnostic counterfactuals.** The same analytical source was loaded into private instances with only the Connected edge gate varied. All score/Fisher formulas, two-sided alpha=.05, score direction, trio all-edge rules, identities, pair/trio suppression and progress eligibility were retained and recomputed consistently.\n\nThese are **displayed** categories after current prioritization/deduplication, summed over 55 contexts:\n',
    md(threshold),
    '\nType counts and 2-/3-node counts overlap. Total displayed = Score + Unique + Strength + Weakness, or equivalently Score + 2-node + 3-node. Never add both classifications. Progress excludes covered Scores and hidden findings; it counts tracked findings, not independently proven managerial causes.\n\nRaw versus displayed Connected pairs/trios:\n',
    md(connected_sizes),
    '\nRaw Unique and Score qualification are invariant across the thresholds for each dataset. Unique **display** changes through Connected precedence; additional trios can suppress pairs, so retained totals need not increase monotonically. Each alternative changes only a counterfactual gate, not an official policy or dataset. All 495 context-level counts are provided in `team_year_detection_counts.csv`.\n',
    '## 6. Critical reassessment of four-factor V4\n\n**Not necessary for the original request.** More varied item signal/noise and exchangeable secondary loadings can broaden correlations without introducing hierarchy-based groups, new shock machinery, log-Cholesky team matrices or a satisfaction-factor hierarchy. Those may be useful research models, but require their own substantive justification.\n\nThe existing V4 specification assumes four dimensions centered at latent factor correlation .35, primary item loadings .65–.95, mostly simple structure and a separate weakly coupled Q00. At unit factor variances, λ=.80 gives same-dimension **latent item** r=.64, but different-dimension r=.224 at .35, or .32 at .50. These are central-case latent algebra illustrations, **not observed ordinal correlations** or tested alternatives. Fifty-two of 66 engagement-item pairs are between dimensions; adding Q00 gives 78 total pairs. Many could contrast strongly with the existing benchmark’s approximately .5–.7 pooled r values.\n\n**Therefore .35 can increase Unique prevalence; .50 is not established as the correct replacement either.** No empirical covariance/psychometric evidence in this repository identifies an optimal factor correlation. Increasing it to match the reference or reduce detections would be calibration against the outcome, not justification. The block model also structurally favors same-dimension groups; this must not be described as completely unstructured synthesis.\n\nGoal Prompt v2 §3 and §5.3 prohibit automatic hierarchy-to-factor mapping. The later V4 request allowed proposing such an exception, but Phase B was never approved. This reassessment recommends not pursuing that exception for the original task. The V4 proposal remains preserved and unimplemented; it is not deleted or rewritten. No empirical improvement or detector outcome can be claimed for it.\n',
    '## 7. Comparing the simplest defensible strategies\n\n| Criterion | A — minimal original-generator revision | B — improved V3 | C — proposed four-factor V4 |\n| --- | --- | --- | --- |\n| Correlation diversity | Vary item signal/noise and the existing exchangeable second factor; use common item anchors plus small team deviations. Can widen covariance without new dimensions; exact ordinal results unverified. | Already broad observed distribution; can simplify its loading/time assumptions. Wider spread alone has not improved Connected mix. | Block structure creates distinct within/between associations; may create too many weak cross-block edges for the stated objective. No generated evidence. |\n| Plausible ordinal responses | Retain fixed-threshold fresh ordinal generation, roster and documented noise; validate category support and tails. Not automatically empirically realistic. | Fresh responses already supported; new parameters still need justification and validation. | Coherent ordinal mechanism but no stronger empirical calibration; more assumptions. |\n| Teams / organization | Shared item anchors limit arbitrary measurement differences, small team departures retain heterogeneity. Pooling still matters; no benchmark matching. | Existing team scales/locations/loadings allow heterogeneity; can conflate measurement drift and substantive changes. | Rich hierarchical means/scales/correlations; complexity not necessary just for more spread. |\n| Longitudinal coherence | Preserve stable identities and existing original year effects; no need to add event/recovery machinery for a covariance request. Document current limitations. | Already models persistent traits plus AR changes; refinements possible without hierarchy groups. | Most explicit event/persistence model, but events and hyperparameters are unvalidated assumptions. |\n| Unique-volume risk | Unresolved. Any covariance change against a fixed reference can increase differences; cannot promise improvement. | Observed high risk: V3 has 1,540 displayed Unique versus 1,016 baseline. Improvement is not demonstrated. | Potentially higher: many between-factor contrasts against a stronger pooled benchmark. Unverified. |\n| Complexity / interpretability | Lowest: existing two-factor mechanism, bounded scope, identifiable parameter roles. | Moderate: three-factor angles/shared variance and annual perturbations. | Highest: four dimensions, covariance hierarchy, shocks, satisfaction coupling and extra stability parameters. |\n| Goal Prompt v2 | Compatible if hierarchy-free, fresh, independent, no targets and no official rule changes. Requires approval for generation. | Compatible while retaining hierarchy-free factors and preserving data. Requires approval for revisions. | Requires an explicit hierarchy-mapping exception; not needed for the original request. |\n\n**Recommend A as the simplest future experiment, not as an implemented or proven winner.** It should be a small independent revision of the original fresh-response model, not V2-style rearrangement and not benchmark calibration. B remains a viable alternative if the team prefers its existing explicit AR structure, but an additional factor/shock hierarchy is not demanded by the evidence.\n',
    '## 8. What to change conceptually — and what not to claim\n\nThe original latent model already has two exchangeable employee factors. For a stationary context a generic form is:\n\n```text\nZ_iq = location_q + lambda_qᵀ F_i + epsilon_iq\nCov(Zq,Zp) = lambda_qᵀ Sigma_F lambda_p\nVar(Zq) = lambda_qᵀ Sigma_F lambda_q + psi_q\nCorr(Zq,Zp) = Cov(Zq,Zp) / sqrt(Var(Zq) Var(Zp))\n```\n\nThis shows which parameters directly affect spread:\n\n| Parameter | Main effect | Guardrail |\n| --- | --- | --- |\n| Across-item loading variability / direction | Creates different shared signal strengths and secondary-factor associations | Exchangeable draws; no named pairs or hierarchy groups; document population-level assumptions |\n| Item residual variances relative to shared variance | Controls signal/noise; heterogeneous residuals can broaden associations | More noise often lowers correlations; do not simply increase noise globally and call it a balanced solution |\n| Relative common versus secondary variance | Determines how universal positive dependence is | Do not fix an arbitrary .35/.50 factor correlation or force endpoints |\n| Shared measurement anchors with small team perturbations | Makes items comparable across teams while allowing covariance differences | Not guaranteed to align with the unchanged benchmark; do not fit anchors to detector output |\n| Thresholds, item locations and team mixtures | Affect ordinal Pearson r through discretization and pooling as well as marginal ratings | Do not use means/intercepts as hidden correlation knobs or force desired benchmark directions |\n| Employee/year persistence | Mainly controls longitudinal dependence; pooling different years can alter descriptive covariance | Preserve appropriate persistent identity; do not treat annual responses as independent replication |\n\nA minimal design would retain the original roster, two-factor employee structure, separate Q00 residual, team/mean/time effects and ordinal mechanism; introduce stable exchangeable item measurement anchors with modest team deviations; and specify a transparent heterogeneous loading/residual variance budget. Original first-factor loadings on .8–1.2 with common residual SD .48 can yield similar signal/noise across items. Broadening item-level signal/noise, rather than uniformly shrinking every correlation, addresses spread more directly. Exact parameter values require a scientific rationale and preregistration; this audit does **not** identify a numerical optimum or authorize a new draw.\n\nSharing item anchors is already explored in V2, but A would generate new scores with fixed thresholds rather than preserve old empirical marginals. It is a simpler fresh-synthesis design, not an assertion that V2’s realization should be activated. It cannot guarantee the original mean trajectories or Score Differences either.\n\nParameter review should examine implied covariance, marginal probabilities and persistent versus annual variance **before** any response draw, independently of benchmark/detection targets. If population evidence is unavailable, label priors as simulation assumptions and acknowledge uncertainty. Freeze one justified configuration and seed before a future approved primary draw; retain the outcome even if findings are inconvenient. No optimization, post-hoc score adjustment or seed hunting.\n',
    'For A, treat **average shared-signal strength and between-item dispersion as separate design parameters**. Use the original model’s documented population assumptions as a reference for a defensible signal/noise budget, rather than lowering the signal center merely to obtain more low correlations. Broaden the item-to-item variation around the justified budget; examine the implied latent covariance analytically. This does not preserve old observed distributions, match the benchmark, guarantee an ordinal interval or predetermine findings. Numerical priors still need an explicit rationale before implementation.\n',
    '## 9. Correlation diversity is not detection diversity\n',
    md(percentages),
    '\nBroad spread concerns the full distribution of pairwise coefficients. Connected diversity concerns the intersection of high positive r, significant score direction, all-three-edge cliques and display suppression. Unique diversity concerns correlation contrasts to a different population. These cannot be made equivalent by a more complicated latent model.\n\nThere is a genuine tension in the original aim: more weak/moderate correlations can broaden the .40–.85 distribution while moving pairs below the official Connected gate. A large between-team range can also increase contrasts against the fixed pooled reference. V2 already demonstrates some improvement in non-Unique availability, but it does not establish an even manager workload. No scientifically valid generator guarantees an attractive mixture without making extra assumptions or conditioning on outcomes.\n\nIf the real unmet need is manageable review volume and meaningful priorities, that is a separate product/statistical-policy decision. Preserve all qualified evidence and existing progress decisions until the team approves any different prioritization or methodology. Do not covertly use a dataset to change that policy.\n',
    '## 10. Recommended next steps and approval boundary\n\n1. Accept the factual distinction: the covariance-diversity part is substantially achieved; the balanced non-Unique demonstration part is only partially achieved by V2 and not improved by V3. Do not label all prior work a failure.\n2. Set aside the four-factor V4 for this original task. It introduces unvalidated block structure and requires an unnecessary hierarchy exception. Keep its document for traceability.\n3. If a new fresh candidate remains useful, approve a narrowly scoped A specification: existing two-factor framework, hierarchy-free shared measurement with small team deviations, documented loading/noise variance budget and no targets. Select parameter assumptions before generation, not from preferred detections.\n4. Evaluate any approved candidate on marginals, full team/organization distributions and longitudinal plausibility first; run the unchanged detector only after freezing the data. Report every finding type, overlap and progress consequence honestly.\n5. Separately discuss whether managerial prioritization or the statistical estimand needs review. Such changes are not authorized here and must not be smuggled into synthesis.\n\n**No unique optimal generator or factor correlation is established by the available evidence.** A is recommended for scope and parsimony, not empirically certified superiority or predicted detection counts. Stop here for review; do not generate V4 or any replacement dataset.\n',
    '## 11. Reproducibility and preservation\n\nReproducible downstream source: `scripts/reassess_synthetic_requirement.py`. Run from the project root:\n\n```sh\nPYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B scripts/reassess_synthetic_requirement.py\n```\n\nIt refuses existing output/report destinations. It reads existing CSVs and privately loads counterfactual statistical modules; no generation function is executed, no production global is changed, no SQLite Store is initialized and no API is called. Existing protected files and SQLite history are verified before/after; the SQLite database bytes are also checked. Prior Original/V2/V3 correlations and all 165 official .75 context counts are reconciled with fresh calculations. Independent pair-gate checks cover all 495 scenarios and raw Unique invariance. The covariance decomposition is verified numerically for every benchmark year. No browser, AI or deployment validation is claimed for an analysis-only task.\n\nSupporting outputs under `analysis/data_synthesis_reassessment/`:\n\n- [All coefficients, including each context and annual organization](../analysis/data_synthesis_reassessment/correlations.csv).\n- [Every bin distribution and scope](../analysis/data_synthesis_reassessment/correlation_distributions.csv).\n- [Detected-edge selection diagnostics](../analysis/data_synthesis_reassessment/displayed_edge_distributions.csv).\n- [All 495 scenario/context detection counts](../analysis/data_synthesis_reassessment/team_year_detection_counts.csv).\n- [Nine overall dataset/threshold comparisons](../analysis/data_synthesis_reassessment/overall_detection_counts.csv).\n- [All 12,870 pair evidence/gate records](../analysis/data_synthesis_reassessment/pair_gates.csv).\n- [Benchmark pooling decomposition and 220-team distributions](../analysis/data_synthesis_reassessment/benchmark_pooling_diagnostics.csv).\n- [Verification and preservation evidence](../analysis/data_synthesis_reassessment/verification.json).\n\n**Only new analysis/report artifacts were created. All existing datasets, benchmark, statistical logic, frontend/backend behavior, history, AI/RAG configuration, previous documents and V4 proposal remain unchanged. No generation, activation, migration, Git operation, API call or deployment occurred.**\n'
    ]
    body='\n'.join(parts)
    body=body.replace('scripts/reassess_synthetic_requirement.py\n```',
                      'scripts/reassess_synthetic_requirement.py --check-only\n```')
    body=body.replace('It refuses existing output/report destinations.',
                      'The default run creates the report/CSVs once and refuses existing destinations. The shown --check-only command recalculates every result, verifies saved CSVs byte-for-byte and checks preservation without writing files.')
    path.write_text(body)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-only',action='store_true',help='Recompute and check saved CSVs without creating/modifying files')
    run(parser.parse_args().check_only)
