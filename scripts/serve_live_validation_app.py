"""Local-only live validation harness. Delegates to the real configured GWU client."""
import argparse,json,logging,sys,sqlite3,os
from datetime import datetime,timezone,timedelta
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'backend'),str(ROOT)]
p=argparse.ArgumentParser();p.add_argument('--run',action='store_true',help='Explicit approval to enable live GWU validation');p.add_argument('--port',type=int,required=True);p.add_argument('--copy',action='store_true');args=p.parse_args()
if not args.run:p.error('Live validation requires explicit --run authorization; no server or requests started.')
logging.disable(logging.CRITICAL)
import iq12.main as main
import iq12.ai.client as provider
import iq12.ai.rag as rag
import iq12.ai.service as service
from iq12.ai.daily_tip import DailyTips,CALENDAR
from iq12.storage import Store
from fastapi import HTTPException
import uvicorn
trace=[]; control={'fail_next':False,'offset':timedelta(0)}
report=ROOT/f'runtime/daily-tip-live-trace-{args.port}.json'
if report.exists():trace=json.loads(report.read_text())
def write_trace():report.write_text(json.dumps(trace,indent=2))
original=provider.azure_client
class Operation:
 def __init__(self,target,kind):self.target=target;self.kind=kind
 def create(self,**kw):
  if control['fail_next']:
   control['fail_next']=False
   trace.append({'operation':self.kind,'injected_failure':True,'network_request':False});write_trace()
   raise provider.AIUnavailable('Controlled local failure for retry validation')
  entry={'operation':self.kind,'model':kw.get('model'),'resource':'gw-sb-05','network_request':True,'started_at':datetime.now(timezone.utc).isoformat()}
  trace.append(entry);write_trace()
  try:
   result=self.target.create(**kw)
   entry.update(success=True,status=getattr(result,'status','completed'))
   usage=getattr(result,'usage',None)
   if usage:entry['usage']=usage.model_dump()
   write_trace();return result
  except Exception as exc:
   entry.update(success=False,exception_class=type(exc).__name__,http_status=getattr(exc,'status_code',None));write_trace();raise
class Client:
 def __init__(self):
  self.real=original()
  if self.real.base_url.host!='gw-sb-05.openai.azure.com':
   self.real.close();raise provider.AIUnavailable('Unexpected Azure resource blocked')
  self.embeddings=Operation(self.real.embeddings,'embedding');self.responses=Operation(self.real.responses,'responses')
 def close(self):self.real.close()
provider.azure_client=rag.azure_client=service.azure_client=Client
if args.copy:
 path=ROOT/'runtime/daily-tip-validation.sqlite3'
 with sqlite3.connect(ROOT/'runtime/iq12.sqlite3') as src, sqlite3.connect(path) as dst:src.backup(dst)
 os.chmod(path,0o600)
 main.store=lambda:Store(path)
 main.ai.cache_clear();main.daily_tips.cache_clear()
 tips=DailyTips(main.store(),clock=lambda:datetime.now(timezone.utc)+control['offset'])
 main.daily_tips=lambda:tips
 os.environ['APP_ORIGIN']=f'http://127.0.0.1:{args.port}'

def trace_status():return {'copy':args.copy,'calls':trace}
def change_control(body:dict):
 if not args.copy:raise HTTPException(403,'Only allowed in validation database copy')
 if 'advance_seconds' in body:control['offset']+=timedelta(seconds=int(body['advance_seconds']))
 if 'fail_next' in body:control['fail_next']=bool(body['fail_next'])
 if body.get('prepare_failed_today'):
  day=tips.clock().astimezone(CALENDAR).date().isoformat()
  with main.store().db() as db:db.execute('DELETE FROM daily_tips WHERE day=?',(day,))
 return {'copy':True,'offset_seconds':control['offset'].total_seconds()}
from fastapi.routing import APIRoute
main.app.router.routes.insert(0,APIRoute('/api/local-validation/trace',trace_status,methods=['GET']))
main.app.router.routes.insert(0,APIRoute('/api/local-validation/control',change_control,methods=['POST']))
write_trace()
uvicorn.run(main.app,host='127.0.0.1',port=args.port,log_level='warning',access_log=False)
