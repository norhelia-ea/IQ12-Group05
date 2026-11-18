"""Offline analyst-report contract, Word export, and data-preservation checks."""
import json
from io import BytesIO
from types import SimpleNamespace
from zipfile import ZipFile

import pytest
from test_api import client, login
import iq12.main as main
import iq12.ai.reports as reports_module
from iq12.ai.reports import ReportService
from iq12.report_design import display, status

CONTENT=['descriptive','relationships','details','questions','feedback']


@pytest.fixture
def analyst(client, monkeypatch):
    login(client)
    service=ReportService();calls=[]
    service.retriever.loaded=True;service.retriever.fingerprint='offline-redesign-corpus'
    source={'id':'research-p1-c0','source_id':'research','page':1,'title':'Gallup: Engagement',
            'text':'Teams discuss survey results and agree on actions together.'}
    monkeypatch.setattr(service.retriever,'retrieve',lambda *a,**k:[source])
    def create(**kw):
        calls.append(kw);seed=json.loads(kw['input'])['team_report_evidence']
        result={'summary':['The team has areas worth discussing. Engagement patterns warrant a focused conversation.',
                           'Survey results point to a main gap and several strengths. The team can discuss its next steps.'],
                'findings':[{'title':'A finding worth discussing','paragraph':'This result describes a supported survey pattern. Employees can help interpret their experiences.'} for _ in seed['focus']],
                'themes':[{'title':'A distinct association','paragraph':'The team association differs from the healthcare benchmark. It does not establish a cause.'} for _ in seed['themes']],
                'trend':'Engagement varied modestly across the available survey years.',
                'item_change':'Several item ratings changed from the previous survey.',
                'actions':[{'option':'Ask the team which experiences to explore.','timing':'Next quarter'} for _ in seed['focus']],
                'questions':['When do you feel supported at work?','Which daily conditions help you do your work?',
                             'What would you like the team to maintain?','What should the team explore together?'],
                'feedback_summary':[]}
        return SimpleNamespace(status='completed',output_text=json.dumps(result))
    monkeypatch.setattr(reports_module,'azure_client',lambda:SimpleNamespace(responses=SimpleNamespace(create=create),close=lambda:None))
    monkeypatch.setattr(main,'reports',lambda:service)
    return client,service,calls


def request(client,pages=2,team='WH-O01-T01',audience='myself'):
    return client.post(f'/api/ai/report?team_id={team}&year=2026',
                       json={'pages':pages,'audience':audience,'content':CONTENT,'layout':'analyst'})


def test_fixed_structure_and_word_export_are_scoped_and_read_only(analyst):
    client,service,calls=analyst
    before=main.store().path.read_bytes()
    response=request(client)
    assert response.status_code==200,response.json()
    report=response.json();document=report['document']
    assert [s['title'] for s in document['sections']]==[
        'Summary','Results at a glance','Scores compared with the benchmark',
        'Key findings','Recommended next steps','Questions for the team conversation','Follow-up']
    assert report['model'] and report['report_id'] and len(calls)==1
    assert all(x.startswith('data:image/png;base64,') for x in document['charts'].values())
    assert main.store().path.read_bytes()==before
    export=client.post('/api/ai/report/docx?team_id=WH-O01-T01&year=2026',json={'report_id':report['report_id']})
    assert export.status_code==200 and export.content[:2]==b'PK'
    with ZipFile(BytesIO(export.content)) as z:
        text=z.read('word/document.xml').decode()
        assert 'Nursing Team Engagement Report' in text
        assert 'Results at a glance' in text
        assert 'Additional supported relationships remain' not in text
    assert len(calls)==1 and main.store().path.read_bytes()==before
    assert client.post('/api/ai/report/docx?team_id=WH-O01-T02&year=2026',json={'report_id':report['report_id']}).status_code==503


def test_five_page_structure_and_audience_limits(analyst):
    client,_,_=analyst
    document=request(client,pages=5).json()['document']
    titles=[s['title'] for s in document['sections']]
    assert 'Five-year trend' in titles and 'Detailed results by item' in titles
    assert 'Appendix A · How to read this report' in titles
    assert 'Appendix B · Relationship statistics' in titles
    employee=request(client,pages=5,audience='employees').json()['document']
    assert not any(s['title'].startswith('Appendix') for s in employee['sections'])
    assert not any(s['title']=='Follow-up' for s in employee['sections'])


def test_numbers_and_status_are_code_owned():
    assert display(2.25)=='2.3' and display(4.05)=='4.0'
    assert status(.1999)=='In line' and status(.2)=='Above'
    assert status(-.2)=='Below' and status(.1,True)=='Above'


@pytest.mark.parametrize('pages',[2,5])
def test_all_eleven_teams_keep_fixed_structure_and_export(analyst,pages):
    client,_,calls=analyst
    for team in main.repository().teams:
        result=request(client,pages=pages,team=team['team_id'])
        assert result.status_code==200,(team['team_name'],pages,result.json())
        report=result.json();document=report['document']
        assert document['scope']['team_name']==team['team_name']
        assert document['pages']==pages
        assert document['sections'][0]['title']=='Summary'
        assert document['sections'][2]['kind']=='gap_chart'
        assert all(section.get('paragraphs') or section.get('rows') or section.get('items') or section.get('questions')
                   for section in document['sections'])
        if pages==5:
            appendix=next((s for s in document['sections'] if s['title']=='Appendix B · Relationship statistics'),None)
            if appendix:
                expected={tuple(sorted((edge['a'],edge['b']))) for finding in report['figures']['details']
                          for edge in finding.get('edges',[])}
                pair_cells=[cell for row in appendix['rows'] for cell in row if cell]
                assert len(pair_cells)==len(expected)
                assert all(len(row)==2 for row in appendix['rows'])
        export=client.post(f"/api/ai/report/docx?team_id={team['team_id']}&year=2026",
                           json={'report_id':report['report_id']})
        assert export.status_code==200,(team['team_name'],pages,export.json())
        with ZipFile(BytesIO(export.content)) as word:
            assert word.testzip() is None
            assert team['team_name'] in word.read('word/document.xml').decode()
    assert len(calls)==11
