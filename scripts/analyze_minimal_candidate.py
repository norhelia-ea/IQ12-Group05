"""Analyze the one frozen minimal candidate; never activates or tunes it."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'backend'),str(ROOT)]

import numpy as np
import pandas as pd
import scipy
from iq12 import analytics
from iq12.config import QUESTIONS
from iq12.data import DataRepository
from data_generation.minimal_model import CONFIG,derive_parameters
from data_generation.varied_correlations import load_tables
from data_generation.candidate_analysis import analyze_dataset,aggregate,correlation_rows,descriptive_tables,distribution,BIN_LABELS
from data_generation.v3_analysis import correlation_summaries,engagement_realism,concentration,trio_overlap,history_hashes
from scripts.reassess_synthetic_requirement import md
from scripts.audit_statistical_detection import validate_mapping

DEST=ROOT/'data_generation/willowmere/candidates/minimal_correlation_diversity'


def hash_file(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def protect():
    ledger=json.loads((DEST/'PROTECTED_BEFORE.json').read_text())['protected_files_sha256']
    changed=[name for name,digest in ledger.items() if not (ROOT/name).exists() or hash_file(ROOT/name)!=digest]
    if changed:raise RuntimeError(f'Protected file changed: {changed}')
    return ledger


def latent_checks():
    model=json.loads((DEST/'REALIZED_MODEL.json').read_text());d=model['derived']
    moments=[];lags=[];covariances=[]
    with np.load(DEST/'validation/latent_processes.npz',allow_pickle=False) as a:
        assert a['factors'].shape==(5,1000,2) and a['item_residuals'].shape==(5,1000,13)
        np.testing.assert_allclose(a['factors'],(.82*a['stable_factors'][None,:,:]+.38*a['annual_factors'])/d['factor_normalizer'],atol=1e-14)
        chi=d['stable_item_fraction']
        np.testing.assert_allclose(a['item_residuals'],np.sqrt(chi)*a['stable_items'][None,:,:]+np.sqrt(1-chi)*a['annual_items'],atol=1e-14)
        for kind,key,expected in [('factor','factors',d['factor_cross_year_correlation']),('item_residual','item_residuals',chi)]:
            vals=a[key]
            for y in range(5):
                for j in range(vals.shape[2]):
                    moments.append(dict(process=kind,component=j,year=2022+y,n=1000,
                                        mean=float(vals[y,:,j].mean()),variance=float(vals[y,:,j].var(ddof=1)),
                                        theoretical_mean=0,theoretical_variance=1))
            for y in range(5):
                for z in range(y+1,5):
                    for j in range(vals.shape[2]):
                        lags.append(dict(process=kind,component=j,from_year=2022+y,to_year=2022+z,lag=z-y,
                                         r=float(np.corrcoef(vals[y,:,j],vals[z,:,j])[0,1]),theoretical_r=expected))
        start=0
        for t in model['teams']:
            n=int(np.char.startswith(a['respondent_ids'],t['team_id']+'-').sum())
            lam=np.array(t['primary_loadings']);b=np.array(t['secondary_loadings']);p=np.array(t['residual_variances'])
            cov=np.outer(lam,lam)+np.outer(b,b)+np.diag(p)
            assert p.min()>0 and np.linalg.eigvalsh(cov).min()>0
            np.testing.assert_allclose(cov.diagonal(),1,atol=1e-14)
            z=np.array(t['annual_means'])[:,None,:]+a['factors'][:,start:start+n,0,None]*lam+a['factors'][:,start:start+n,1,None]*b+a['item_residuals'][:,start:start+n]*np.sqrt(p)
            np.testing.assert_allclose(z,a['latent_scores'][:,start:start+n],atol=1e-14)
            off=cov[np.triu_indices(13,1)]
            for year in range(2022,2027):covariances.append(dict(team_id=t['team_id'],year=year,minimum_residual=float(p.min()),
                minimum_eigenvalue=float(np.linalg.eigvalsh(cov).min()),latent_pair_mean=float(off.mean()),latent_pair_sd=float(off.std()),
                expected_mean_item_persistence=float(((lam*lam+b*b)*d['factor_cross_year_correlation']+p*chi).mean())))
            start+=n
        assert start==1000
    return pd.DataFrame(moments),pd.DataFrame(lags),pd.DataFrame(covariances)


def distributions(rows):
    results=correlation_summaries(rows)
    for i,r in results.iterrows():
        f=rows[rows.dataset==r.dataset]
        if r.scope=='all_55_team_year_contexts':f=f[f.scope=='team_year']
        else:f=f[(f.scope==r.scope)&(f.team_id==r.team_id)&(f.year.astype(str)==str(r.year))]
        assert len(f)==r.n
        for q in [.05,.25,.75,.95]:results.loc[i,f'q{int(q*100):02d}']=float(f.r.quantile(q))
    for i,b in enumerate(BIN_LABELS,1):results[f'bin_{i}_percent']=100*results[b]/results.n
    return results


def run():
    out=DEST/'analysis'
    if out.exists():raise FileExistsError('Analysis already exists; use --verify, never overwrite')
    ledger=protect();history=history_hashes(ROOT/'runtime/iq12.sqlite3')
    manifest=json.loads((DEST/'METHODOLOGY.json').read_text())
    for name,digest in manifest['csv_sha256'].items():assert hash_file(DEST/'outputs'/name)==digest
    moments,lags,covs=latent_checks()
    # Frozen/structurally validated before benchmark and old answers are loaded.
    repo=DataRepository()
    datasets={'Original':repo.tables['willowmere'],
              'V2':load_tables(ROOT/'data_generation/willowmere/candidates/varied_correlations_v2/outputs'),
              'V3':load_tables(ROOT/'data_generation/willowmere/candidates/varied_correlations_v3/outputs'),
              'Minimal':load_tables(DEST/'outputs')}
    count_parts=[];corr_parts=[];finding_parts=[];trio_parts=[];qparts=[];level_parts=[];score_parts=[];persistence_parts=[];quality=[];edge_stats=[]
    for label,tables in datasets.items():
        count,findings,trios=analyze_dataset(label,tables,repo.benchmark)
        count_parts.append(count);finding_parts.extend(findings);trio_parts.append(trios)
        corr_parts.append(correlation_rows(label,tables))
        q,levels=descriptive_tables(label,tables);qparts.append(q);level_parts.append(levels)
        scores,persistence,qual=engagement_realism(label,tables)
        score_parts.append(scores);persistence_parts.append(persistence);quality.append(qual)
        edges=[]
        for i in findings:
            if i['threshold_exclusive']==.75 and i['displayed']:
                for e in i['edges']:edges.append(dict(team=i['team_id'],year=i['year'],a=e['a'],b=e['b'],r=e['team_r']))
        ef=pd.DataFrame(edges)
        for scope,f in [('edge_appearances',ef),('distinct_pair_context',ef.drop_duplicates(['team','year','a','b']))]:
            d=distribution(f.r);bins=d.pop('bins');edge_stats.append(dict(dataset=label,scope=scope,**d,**bins))
    counts=pd.concat(count_parts,ignore_index=True);correlations=pd.concat(corr_parts,ignore_index=True)
    assert len(counts)==660
    # Validate all display inventories independently of their production mapping.
    groups={}
    for i in finding_parts:groups.setdefault((i['dataset'],i['threshold_exclusive'],i['team_id'],i['year']),[]).append(i)
    for inv in groups.values():validate_mapping(inv)
    for (_,_,_),g in counts.groupby(['dataset','team_id','year']):
        assert g.raw_score_difference.nunique()==1 and g.raw_unique_relationship.nunique()==1
    # Reconcile existing three-dataset analyses, not just narrative summaries.
    old=pd.read_csv(ROOT/'analysis/data_synthesis_reassessment/team_year_detection_counts.csv',float_precision='round_trip')
    merged=counts[counts.dataset!='Minimal'].merge(old,on=['dataset','threshold_exclusive','team_id','year'],suffixes=('_now','_old'))
    assert len(merged)==495
    for k in counts.columns:
        if k not in ['team'] and k+'_now' in merged:assert np.array_equal(merged[k+'_now'],merged[k+'_old']),k
    totals=aggregate(counts,['dataset','threshold_exclusive']);dist=distributions(correlations)
    qs=pd.concat(qparts,ignore_index=True);levels=pd.concat(level_parts,ignore_index=True)
    employees=pd.concat(score_parts,ignore_index=True);persistence=pd.concat(persistence_parts,ignore_index=True)
    suppressions=pd.DataFrame([dict(dataset=i['dataset'],threshold=i['threshold_exclusive'],type=i['type'],reason=i['suppression_reason'] or 'displayed') for i in finding_parts]).groupby(['dataset','threshold','type','reason'],as_index=False).size()
    out.mkdir()
    outputs={'team_year_counts':counts,'overall_counts':totals,'team_counts':aggregate(counts,['dataset','threshold_exclusive','team']),
             'year_counts':aggregate(counts,['dataset','threshold_exclusive','year']),
             'correlations':correlations,'correlation_distributions':dist,'displayed_edge_distributions':pd.DataFrame(edge_stats),
             'question_summaries':qs,'engagement_levels':levels,'employee_engagement_scores':employees,'employee_persistence':persistence,
             'displayed_trios':pd.concat(trio_parts,ignore_index=True),'trio_concentration':concentration(counts),
             'trio_overlap':trio_overlap(finding_parts),'suppression_counts':suppressions,
             'latent_process_moments':moments,'latent_process_lags':lags,'latent_covariances':covs}
    for name,frame in outputs.items():frame.to_csv(out/f'{name}.csv',index=False,float_format='%.17g')
    with (out/'qualifying_findings.jsonl').open('w') as f:
        for finding in finding_parts:f.write(json.dumps(finding)+'\n')
    summary={'candidate':'Minimal','seed':CONFIG.seed,'active':False,'config':manifest['config'],'derived':derive_parameters(),
             'structural':'PASS','latent_equations':'PASS','realism':quality,'existing_contexts_reconciled':495,
             'all_contexts':660,'display_progress_inventory_checks':len(groups),'history_before':history,
             'official_alpha':.05,'official_r_exclusive':.75,'api_requests':0,
             'software':{'numpy':np.__version__,'pandas':pd.__version__,'scipy':scipy.__version__},
             'source_hashes':{name:hash_file(ROOT/name) for name in ['data_generation/minimal_model.py','scripts/analyze_minimal_candidate.py','tests/test_minimal_candidate.py']}}
    protect();assert history_hashes(ROOT/'runtime/iq12.sqlite3')==history
    assert analytics.ALPHA==.05 and analytics.QUALIFICATION_POLICY.connected_r_min_exclusive==.75
    summary['protected_files_unchanged']=len(ledger)
    (out/'SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')
    report_data(outputs,summary)
    print(totals[['dataset','threshold_exclusive','displayed_score_difference','displayed_unique_relationship','displayed_connected_strength','displayed_connected_weakness','two_node_detections','three_node_detections','distinct_progress_items']].to_string(index=False))
    print(dist[dist.scope=='all_55_team_year_contexts'][['dataset','mean','std_population','percent_040_to_085']].to_string(index=False))


def report_data(o,s):
    """Candidate-local appendix; the reviewed final report is a separate doc."""
    chunks=['# Minimal candidate — complete analysis appendix','Inactive. Seed 20261109. No seed/parameter selection from results.',
            '## All dataset/threshold totals',md(o['overall_counts']),
            '## Team totals, all scenarios',md(o['team_counts']),
            '## Every dataset/team/year/scenario',md(o['team_year_counts']),
            '## All correlation-distribution scopes',md(o['correlation_distributions']),
            '## Displayed trios and statistical evidence',md(o['displayed_trios']),
            '## Trio concentration',md(o['trio_concentration']),
            '## Overlap and complete groups',md(o['trio_overlap'])]
    (DEST/'analysis/RESULTS.md').write_text('\n\n'.join(chunks)+'\n')


def verify():
    protect()
    for name,digest in json.loads((DEST/'METHODOLOGY.json').read_text())['csv_sha256'].items():assert hash_file(DEST/'outputs'/name)==digest
    latent_checks()
    print('PASS: original protected files, frozen CSVs and exact saved latent equations/covariances unchanged.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--verify',action='store_true')
    verify() if p.parse_args().verify else run()
