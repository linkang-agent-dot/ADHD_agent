"""Use the live owner's persistent bridge connection; no parallel socket clients."""
from pathlib import Path
import time,json,sys
ROOT=Path(__file__).parent
QUEUE=ROOT/'bridge_queue'
def call(code,timeout=180):
 ident='rec_'+str(time.time_ns());request=QUEUE/('request_'+ident+'.json');response=QUEUE/('response_'+ident+'.json')
 tmp=request.with_suffix('.writing');tmp.write_text(json.dumps({'id':ident,'payload':{'type':'execute_code','params':{'action':'execute','code':code,'safety_checks':False}}},ensure_ascii=False),encoding='utf-8');tmp.rename(request)
 deadline=time.monotonic()+timeout
 while time.monotonic()<deadline:
  if response.exists():
   data=json.loads(response.read_text(encoding='utf-8-sig'));result=data.get('result',{})
   if data.get('status')!='success' or not result.get('success'):raise RuntimeError(json.dumps(data,ensure_ascii=False))
   return result.get('data',{}).get('result'),json.dumps(data,ensure_ascii=False)
  time.sleep(.25)
 raise TimeoutError('Bridge response not ready: '+ident)
if __name__=='__main__':
 code=Path(sys.argv[1]).read_text(encoding='utf-8-sig') if len(sys.argv)>1 else 'return new { playing=UnityEditor.EditorApplication.isPlaying,compiling=UnityEditor.EditorApplication.isCompiling,player=Logic.G.PlayerID };'
 print(json.dumps(call(code)[0],ensure_ascii=False,indent=2),flush=True)
