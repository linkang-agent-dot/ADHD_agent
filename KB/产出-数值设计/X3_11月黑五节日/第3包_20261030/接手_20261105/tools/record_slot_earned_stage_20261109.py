from pathlib import Path
import sys,json,ast,time
from PIL import Image
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';raw=Path('C:/X3RecDrafts_20261109_slot_stage');assert not raw.exists()
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools');from unity_bridge import Bridge
import x3_game_rec as rec,x3_review_rec as rr,x3_actv_shot as shots
t=ast.parse((R/'tools/slot_live_action_20261109.py').read_text(encoding='utf-8'));prefix=next(ast.literal_eval(n.value) for n in t.body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='prefix' for x in n.targets))
prefix+='''void Click(string ui,string path){var go=UIObject(ui).transform.Find(path).gameObject;if(!go.activeInHierarchy)throw new System.Exception("Inactive "+path);var p=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current);var rt=(UnityEngine.RectTransform)go.transform;p.position=UnityEngine.RectTransformUtility.WorldToScreenPoint(UI.WndMgr.UICamera,rt.TransformPoint(rt.rect.center));var e=go.GetComponent<TFW.EventTriggerListener>();e.OnPointerDown(p);e.OnPointerUp(p);e.OnPointerClick(p);}
'''
b=Bridge(port=6401,timeout=60);events=[];started=False
def run(code):
 r=b.send({'type':'execute_code','params':{'action':'execute','code':code,'compiler':'roslyn','safety_checks':False}});events.append(r);(D/'累计奖励_领取桥回执.json').write_text(json.dumps(events,ensure_ascii=False,indent=2),encoding='utf-8');assert r.get('result',{}).get('success') is True,str(r)[:1400];return r['result'].get('data',{}).get('result'),json.dumps(r)
shots.call=run
def act(c):return run(prefix+c)
def shot(name):
 p=D/name;assert not p.exists();act('UnityEngine.ScreenCapture.CaptureScreenshot(@"'+str(p)+'");return "SHOT";');end=time.monotonic()+10
 while not p.exists() or p.stat().st_size==0:
  assert time.monotonic()<end;time.sleep(.1)
 with Image.open(p) as im:im.verify()
try:
 act('UI.WndMgr.Hide(typeof(UI.UIMemoryList));UI.UIHelper.OpenActivityPanel(7706001305701187585L,false);return "REAL_MAIN_ENTRY";');time.sleep(3)
 before=act('return Logic.G.Player.GetMeta<Logic.StorageMeta>().GetItemNum(3791002);')[0]
 print(rec.start(str(raw),30,540),flush=True);started=True;m=rr.Marker();m.mark('真实累计25档领取','QA实际消耗771币；不用GM伪造门槛，只领已满足的第一档')
 act('UIObject("UISlotMachine").transform.Find("Root/StageBar/Viewport").GetComponent<UnityEngine.UI.ScrollRect>().horizontalNormalizedPosition=0;return "SCROLLED_START";');time.sleep(2);act('Click("UISlotMachine","Root/StageBar/Viewport/Content/Stage0");return "NATIVE_STAGE_CLAIM";');time.sleep(4);shot('累计_01领取100勋章.png')
 act('var root=UIObject("UIItemReceive");foreach(var path in new[]{"Root/Btn/CollectBtn","Root/Btn/UIBtnCommon"}){var t=root.transform.Find(path);if(t!=null&&t.gameObject.activeInHierarchy){Click("UIItemReceive",path);return "NATIVE_RECEIPT_CONFIRM";}}throw new System.Exception("No active receipt confirm");');time.sleep(3)
 after=act('return Logic.G.Player.GetMeta<Logic.StorageMeta>().GetItemNum(3791002);')[0];assert int(after)-int(before)==100,(before,after);m.mark('到账与已领取态','勋章实增100，返回原活动，第一格呈已领取底色');shot('累计_02领取后返回.png');time.sleep(3)
 (D/'累计奖励_真实到账.json').write_text(json.dumps({'before_medal':before,'after_medal':after,'delta':int(after)-int(before),'stage_gate':25,'real_total_cost':771,'GM_progress_injection':False},indent=2),encoding='utf-8')
finally:
 if started:print(rec.stop(),flush=True)
 b.close()
rawmp4=D/'08_累计奖励真实领取_raw.mp4';out=D/'08_累计奖励真实领取_验收.mp4';print(rec.build(str(raw),str(rawmp4)),flush=True);print(rr.compose(str(rawmp4),m.steps,str(out),title='老虎机累计奖励｜真实领取回归',rules=['本地3080 QA32584','第一档已由真实抽奖满足','核对100勋章到账、关闭与返回']),flush=True)
