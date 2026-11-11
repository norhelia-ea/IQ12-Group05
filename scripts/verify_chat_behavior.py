"""Opt-in live GWU chat check: three replies, at most five provider requests, no retries.

Uses a temporary conversation database and the existing local RAG index. Never
prints credentials, provider response bodies, prompts, or full conversation text.
"""
import argparse
import json
import logging
import re
import sys
import tempfile
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', action='store_true')
    if not parser.parse_args().run:
        parser.error('No requests made. Supply --run only when live testing is authorized.')
    logging.disable(logging.CRITICAL)
    sys.path[:0] = [str(ROOT / 'backend'), str(ROOT)]
    from openai import DefaultHttpxClient
    from iq12.ai.service import AIService
    from iq12.ai.model import GENERATION_MODEL
    from iq12.data import DataRepository
    from iq12.storage import Store

    calls = []
    original_send = DefaultHttpxClient.send
    def bounded_send(client, request, *args, **kwargs):
        if request.url.host != 'gw-sb-05.openai.azure.com' or len(calls) >= 5:
            raise RuntimeError('Live verification request boundary reached')
        record = {'operation':request.url.path.rsplit('/',1)[-1], 'http_status':None}
        calls.append(record)
        response = original_send(client, request, *args, **kwargs)
        record['http_status'] = response.status_code
        return response

    report = {'resource':'gw-sb-05', 'model':GENERATION_MODEL, 'automatic_retries':False,
              'temporary_conversation':True, 'checks':{}, 'provider_requests':calls}
    DefaultHttpxClient.send = bounded_send
    phase = 'data_preflight'
    try:
        repository = DataRepository()
        item = next(i for i in repository.analysis('WH-O01-T01',2026)['inventory']
                    if i['type'] == 'Score Difference' and i['questions'] == ['Q00'])
        item = {**item, 'team_name':'Nursing', 'selected_question':'Q00'}
        with tempfile.TemporaryDirectory(prefix='iq12-live-chat-') as folder:
            service = AIService(Store(Path(folder)/'conversation.sqlite3'))
            phase = 'greeting_request'
            greeting = service.chat(item,'','hi')
            phase = 'greeting_validation'
            # "IQ12" is the assistant's name, not a statistical number.
            greeting_text = re.sub(r'\biq12\b','IQ',greeting['answer'],flags=re.I)
            numeric_finding = bool(re.search(r'\bQ\d{2}\b|\d+\.\d+|p[- ]?value',greeting_text,re.I))
            greeting_check = {'words':len(greeting['answer'].split()), 'citations':len(greeting['citations']),
                              'contains_numeric_finding':numeric_finding}
            report['checks']['greeting'] = greeting_check
            assert greeting_check['words'] <= 45
            assert re.search(r'\b(hi|hello|hey)\b',greeting['answer'],re.I)
            assert not numeric_finding
            assert greeting['citations'] == [] and len(calls) == 1
            report['checks']['greeting']['status'] = 'passed'
            print(json.dumps({'greeting':report['checks']['greeting']}),flush=True)

            question = 'What are our Q00 score and benchmark (give both means to two decimal places), what does the difference mean, and how can I discuss it without assuming a cause? Briefly use a relevant reference for the conversation advice.'
            phase = 'statistical_request'
            explanation = service.chat(item,'',question)
            phase = 'statistical_validation'
            score = item['scores']['Q00']
            assert all(f"{score[k]:.2f}" in explanation['answer'] for k in ['team_mean','benchmark_mean'])
            assert explanation['citations']
            assert len(explanation['answer'].split()) <= 160
            report['checks']['statistical_question'] = {'status':'passed', 'matches_supplied_scores':True,
                'words':len(explanation['answer'].split()), 'citations':len(explanation['citations'])}
            print(json.dumps({'statistical_question':report['checks']['statistical_question']}),flush=True)

            phase = 'followup_request'
            followup = service.chat(item,'','Turn your advice into just one short opening question I can ask my team, without repeating the scores.')
            phase = 'followup_validation'
            assert followup['answer'].count('?') == 1 and len(followup['answer'].split()) <= 70
            assert f"{score['team_mean']:.2f}" not in followup['answer']
            history = service.store.history(item['team_id'],item['year'],item['id'])
            assert [m['role'] for m in history] == ['user','assistant'] * 3
            report['checks']['followup'] = {'status':'passed', 'words':len(followup['answer'].split()),
                'one_opening_question':True, 'saved_messages':len(history)}
            report['result'] = 'passed'
    except Exception as exc:
        report['result'] = 'failed'
        report['failure_class'] = type(exc).__name__
        report['failure_phase'] = phase
        report['failure_location'] = [{'file':Path(frame.filename).name, 'line':frame.lineno, 'function':frame.name}
                                      for frame in traceback.extract_tb(exc.__traceback__)]
        # Never expose raw provider errors, HTTP headers or request/response bodies.
    finally:
        DefaultHttpxClient.send = original_send
        (ROOT/'runtime').mkdir(exist_ok=True)
        (ROOT/'runtime/chat-behavior-verification.json').write_text(json.dumps(report,indent=2))
        print(json.dumps(report,indent=2),flush=True)
    return 0 if report.get('result') == 'passed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
