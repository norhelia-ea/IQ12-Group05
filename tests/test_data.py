import pandas as pd
import pytest
from data_generation.generator import generate, validate
from iq12.data import DataRepository
from iq12.config import QUESTIONS

def test_generated_dataset_contracts_and_independence():
    repo=DataRepository()
    assert len(repo.survey)==5000
    assert repo.survey.respondent_id.nunique()==1000
    assert repo.benchmark.organization_id.nunique()==20
    assert repo.benchmark.respondent_id.nunique() in range(16000,24001)
    assert not set(repo.survey.respondent_id)&set(repo.benchmark.respondent_id)
    assert 'age' not in repo.survey and 'age' in repo.benchmark
    assert all(repo.survey.groupby('respondent_id').size()==5)

def test_reproducibility_and_no_silent_imputation():
    a=generate('willowmere');b=generate('willowmere')
    for key in a:
        pd.testing.assert_frame_equal(a[key],b[key])
    a['synthetic_engagement'].loc[0,'Q00']=float('nan')
    with pytest.raises(AssertionError):validate(a,'willowmere')

def test_overall_excludes_q00_and_reference_has_twenty_equal_units():
    repo=DataRepository();selected=repo.selected('WH-O01-T01',2026)
    summary=repo.score_summary('WH-O01-T01',2026)
    assert summary['overall']==pytest.approx(selected[QUESTIONS[1:]].mean(axis=1).mean())
    assert all(0<=s['percentile']<=100 for s in summary['questions'].values())
    assert len(repo.benchmark_year(2026).organization_id.unique())==20

@pytest.mark.parametrize('kind',['willowmere','benchmark'])
def test_generation_notebook_is_standalone_and_exports_exactly_four_csvs(kind,tmp_path,monkeypatch):
    import contextlib,io,json
    from pathlib import Path
    from iq12.config import ROOT
    notebook=json.loads((ROOT/'data_generation'/kind/'generate.ipynb').read_text())
    headings=[''.join(c['source']) for c in notebook['cells'] if c['cell_type']=='markdown']
    assert sum(h.startswith('## ') for h in headings)==11
    monkeypatch.chdir(tmp_path)
    namespace={'display':lambda *args:None,'__name__':'notebook_test'}
    with contextlib.redirect_stdout(io.StringIO()):
        for cell in notebook['cells']:
            if cell['cell_type']=='code':
                source=''.join(cell['source'])
                assert 'from iq12' not in source
                exec(compile(source,'standalone_generation_notebook','exec'),namespace)
    assert {p.name for p in (tmp_path/'outputs').iterdir()}=={'organizations.csv','teams.csv','questions.csv','synthetic_engagement.csv'}
    for path in (tmp_path/'outputs').glob('*.csv'):
        assert path.read_bytes()==(ROOT/'data_generation'/kind/'outputs'/path.name).read_bytes()
