import json
import pytest

from iq12.data import DataRepository
from iq12.config import QUESTIONS
from scripts.coverage_report import build_report, write_report


def test_all_55_fixed_policy_runs_have_reconciled_coverage():
    repo = DataRepository()
    report = build_report(repo)
    assert report['coverage_target'] is None and report['data_regenerated'] is False
    assert report['summary']['team_years'] == 55
    assert report['summary']['question_team_year_cells'] == 715
    assert sum(report['summary']['question_count_distribution'].values()) == 715
    assert report['summary']['raw_detection_records'] == sum(report['summary']['types'].values())
    for run in report['runs']:
        a = repo.analysis(run['team_id'], run['year'])
        assert run['alpha'] == .05 and a['coverage_shortfall'] is None
        assert len(a['ladder']) == 1
        assert set(run['counts_by_question_and_type']) == set(QUESTIONS)
        assert run['raw_detection_records'] == sum(run['types'].values())
        assert run['current_display_records'] <= run['raw_detection_records']
        assert run['distinct_progress_items'] <= run['raw_detection_records']
        for q, types in run['counts_by_question_and_type'].items():
            assert sum(types.values()) == run['counts'][q]
        assert run['zero_detection_questions'] == [q for q,n in run['counts'].items() if n == 0]
        for item in a['inventory']:
            if item['type'].startswith('Connected'):
                assert all(s['p_value'] is not None and s['p_value'] <= .05 for s in item['scores'].values())
                assert all(e['team_r'] > .75 for e in item['edges'])
            else:
                assert item['p_value'] <= .05


def test_coverage_output_never_overwrites_previous_evidence(tmp_path):
    output = tmp_path / 'report.json'
    write_report({'coverage_target':None}, output)
    original = output.read_bytes()
    assert json.loads(original) == {'coverage_target':None}
    with pytest.raises(FileExistsError):
        write_report({'replacement':True}, output)
    assert output.read_bytes() == original
