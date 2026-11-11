"""Disposable browser-test backend. Never uses the user's DB, credential or Azure.

Run from the workspace: .venv/bin/python -B scripts/serve_test_app.py
"""
import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'backend'),str(ROOT)]


@contextmanager
def isolated_app(port=8076):
    import iq12.main as main
    import iq12.ai.client as client
    import iq12.ai.service as service
    import iq12.ai.rag as rag
    import iq12.ai.reports as report_ai
    from iq12.ai.client import AIUnavailable
    from iq12.config import RUNTIME
    from iq12.storage import Store
    from fastapi.routing import APIRoute
    originals=(main.store,client.credential,client.azure_client,service.azure_client,rag.azure_client,report_ai.azure_client)
    old_origin=os.environ.get('APP_ORIGIN')
    def forbidden(*args,**kwargs):
        raise AIUnavailable('Live Azure is disabled in this disposable test server.')
    # V2 Store permits SQLite files only below its isolated runtime root.
    # This temporary subdirectory is removed when the test server stops.
    RUNTIME.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='iq12-browser-',dir=RUNTIME) as folder:
        store=Store(Path(folder)/'test.sqlite3')
        main.store=lambda:store
        client.credential=lambda:None
        client.azure_client=service.azure_client=rag.azure_client=report_ai.azure_client=forbidden
        main.reports.cache_clear()
        main.ai.cache_clear()
        main.daily_tips.cache_clear()
        os.environ['APP_ORIGIN']=f'http://127.0.0.1:{port}'
        identity=APIRoute('/api/test-identity',lambda:{'purpose':'IQ12 disposable browser tests','pid':os.getpid(),'live_ai_disabled':True,'temporary_database':True},methods=['GET'])
        main.app.router.routes.insert(0,identity)
        try:
            yield main.app
        finally:
            main.app.router.routes.remove(identity)
            main.store,client.credential,client.azure_client,service.azure_client,rag.azure_client,report_ai.azure_client=originals
            main.reports.cache_clear()
            main.ai.cache_clear()
            main.daily_tips.cache_clear()
            if old_origin is None:os.environ.pop('APP_ORIGIN',None)
            else:os.environ['APP_ORIGIN']=old_origin


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,default=8076)
    args=parser.parse_args()
    if not 1<=args.port<=65535:parser.error('Port must be between 1 and 65535')
    import uvicorn
    with isolated_app(args.port) as app:
        print(f'Disposable test server on port {args.port}; live AI disabled.',flush=True)
        uvicorn.run(app,host='127.0.0.1',port=args.port,log_level='warning',access_log=False)
