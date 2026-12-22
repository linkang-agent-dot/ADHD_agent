"""Populate record UI only from real QA spins; never inject fake records."""
from pathlib import Path
import sys,json,ast,time
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools');from unity_bridge import Bridge
t=ast.parse((R/'tools/slot_live_action_20261109.py').read_text(encoding='utf-8'));prefix=next(ast.literal_eval(n.value) for n in t.body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='prefix' for x in n.targets))
b=Bridge(port=6401,timeout=60);events=[]
def act(code):
 r=b.send({'type':'execute_code','params':{'action':'execute','code':prefix+code,'compiler':'roslyn','safety_checks':False}})
 assert r.get('status')=='success' and r.get('result',{}).get('success') is True,str(r)[:1000]
 return r['result'].get('data',{}).get('result')
try:
 act('UI.WndMgr.Hide(typeof(UI.UIMemoryList));UI.UIHelper.OpenActivityPanel(7706001305701187585L,false);return "REAL_MAIN_ENTRY";');time.sleep(4)
 for i in range(60):
  code='''var meta=Logic.G.Player.GetMeta<Logic.ActivityMeta>();var old=meta.LastSlotMachineSpinAck?.requestId??0;var error=meta.ReqSlotMachineSpin(7706001305701187585L,10);return error.ToString();'''
  ret=act(code);time.sleep(.8)
  payload=act('var ack=Logic.G.Player.GetMeta<Logic.ActivityMeta>().LastSlotMachineSpinAck;return Newtonsoft.Json.JsonConvert.SerializeObject(ack);')
  ack=json.loads(payload);events.append({'i':i+1,'request_result':ret,'ack':ack});(D/'大奖记录_真实抽奖序列.json').write_text(json.dumps(events,ensure_ascii=False,indent=2),encoding='utf-8')
  act('UI.WndMgr.Hide(typeof(UI.UISlotMachineResult));return "RESULT_NATIVE_CLOSED";')
  symbols=ack.get('symbols',[])
  if len(symbols)==3 and len(set(symbols))==1 and symbols[0] in [1,2,3,5]:
   print('REAL_THREE_SAME',i+1,symbols,'request',ack.get('requestId'),flush=True);break
  if (i+1)%10==0:print('REAL_SPINS',i+1,flush=True)
 act('Logic.G.Player.GetMeta<Logic.ActivityMeta>().ReqPullServerActivityCraftingBestRecords(7706001305701187585L);return "REAL_RECORDS_PULL_REQUESTED";');time.sleep(3)
 count=act('return Logic.G.Player.GetMeta<Logic.ActivityMeta>().GetCraftingServerBestRecords(7706001305701187585L)?.Count??0;')
 (D/'大奖记录_实测前置.json').write_text(json.dumps({'real_spins':len(events),'spent_coins':len(events)*10,'record_count':count,'fake_records_injected':False},indent=2),encoding='utf-8');print('REAL_RECORD_COUNT',count,flush=True)
finally:b.close()
