"""V2 browser regression server: disposable state only, all GWU access forbidden."""
from pathlib import Path
import os,sys,tempfile
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'backend'),str(ROOT)]
os.environ['IQ12_LOCAL_PROFILE']='validated-v2'
os.environ['IQ12_DISABLE_LIVE_AI']='1'
os.environ['APP_ORIGIN']='http://127.0.0.1:8079'
with tempfile.TemporaryDirectory(prefix='iq12-a11y-') as directory:
    from iq12 import config
    config.RUNTIME=Path(directory)
    import iq12.main as main
    import iq12.ai.client as client
    from fastapi.routing import APIRoute
    client.credential=lambda:None
    def forbidden(*args,**kwargs):raise client.AIUnavailable('Live GWU is disabled in disposable accessibility tests.')
    client.azure_client=forbidden
    import iq12.ai.service as service
    import iq12.ai.rag as rag
    service.azure_client=rag.azure_client=forbidden
    main.app.router.routes.insert(0,APIRoute('/api/test-identity',lambda:{'purpose':'IQ12 disposable browser tests','pid':os.getpid(),'live_ai_disabled':True,'temporary_database':True},methods=['GET']))
    import uvicorn
    uvicorn.run(main.app,host='127.0.0.1',port=8079,access_log=False,log_level='warning')
