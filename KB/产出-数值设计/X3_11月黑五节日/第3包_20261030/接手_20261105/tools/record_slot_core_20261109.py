"""One continuous native Game View recording of the slot core UI and real spin ACKs."""
from pathlib import Path
import sys,json,time,datetime,hashlib
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';raw=Path('C:/X3RecDrafts_20261109_slot_core');assert not raw.exists(),'Use a new raw directory'
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools')
from unity_bridge import Bridge
import x3_game_rec as rec,x3_review_rec as rr,x3_actv_shot as shots
b=Bridge(port=6401,timeout=60);events=[]
def run(code):
 r=b.send({'type':'execute_code','params':{'action':'execute','code':code,'compiler':'roslyn','safety_checks':False}})
 events.append(r);(D/'核心流程_操作桥回执.json').write_text(json.dumps(events,ensure_ascii=False,indent=2),encoding='utf-8')
 assert r.get('status')=='success' and r.get('result',{}).get('success') is True,str(r)[:1200]
 return r['result'].get('data',{}).get('result'),json.dumps(r)
shots.call=run
prefix='''if(Logic.G.PlayerID!=32584L||Logic.G.ServerID!=3080)throw new System.Exception("Wrong QA");var gp=typeof(UI.UIBase).GetProperty("GameObject",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic);
UI.UIBase FindUI(string name){foreach(var u in UI.WndMgr.GetLayerUIs(UI.UILayer.Window))if(u.GetType().Name==name)return u;throw new System.Exception("UI missing "+name);}
void Click(string ui,string path){var go=((UnityEngine.GameObject)gp.GetValue(FindUI(ui))).transform.Find(path).gameObject;if(!go.activeInHierarchy)throw new System.Exception("Inactive "+path);var e=go.GetComponent<TFW.EventTriggerListener>();if(e==null)throw new System.Exception("No listener "+path);var p=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current);p.position=new UnityEngine.Vector2(-100,-100);e.OnPointerClick(p);}
'''
def action(code):return run(prefix+code)
def click(path):return action('Click("UISlotMachine",'+json.dumps(path)+');return "CLICKED";')
def shot(name):action('UnityEngine.ScreenCapture.CaptureScreenshot(@"'+str(D/name)+'");return "SHOT";')
def mark(title,note='',wait=3):m.mark(title,note);time.sleep(wait)
started=False
try:
 action('return "QA_GUARD_OK";')
 print(rec.start(str(raw),fps=30,width=540),flush=True);started=True;m=rr.Marker()
 mark('普通皮展示','真实入口；3000/5000累计门槛，九档横向奖励',4);shot('核心_01普通皮.png')
 click('Root/Animation/FeatureEntries/AdvanceTab/Advance');mark('切换至尊展示','选中态、原生SBS与完整人物画幅',4);shot('核心_02至尊.png')
 action('var root=(UnityEngine.GameObject)gp.GetValue(FindUI("UISlotMachine"));root.transform.Find("Root/StageBar/Viewport").GetComponent<UnityEngine.UI.ScrollRect>().horizontalNormalizedPosition=1;return "NATIVE_SCROLL_END";')
 mark('累计奖励末档','横向查看4000/5000档；未达到状态',3);shot('核心_03末档.png')
 click('Root/Animation/FeatureEntries/SetEntry');mark('至尊套装入口','点击原生套装按钮；返回后继续抽奖',4);shot('核心_04套装.png')
 action('UI.WndMgr.Hide(typeof(UI.UIHeroSupremeSetPop));return "NATIVE_CLOSE_SET";');time.sleep(2)
 click('Root/SlotPanel/Spin');mark('真实单抽','服务器扣1枚币并回传三轴结果及到账奖励',3);shot('核心_05单抽结果.png')
 action('Click("UISlotMachineResult","Root/ResultPanel/Close");return "RESULT_CLOSED";');time.sleep(1)
 click('Root/SlotPanel/Bet');time.sleep(.5);click('Root/SlotPanel/Bet');mark('切换十倍','原生倍率按钮切换1→5→10',2)
 click('Root/SlotPanel/Spin');mark('真实十倍抽奖','本次扣10币；只按服务端总奖励展示一次',3);shot('核心_06十倍结果.png')
 action('Click("UISlotMachineResult","Root/ResultPanel/Close");return "RESULT_CLOSED";');time.sleep(2)
 click('Root/Animation/Top/ActvRank/BtnRank');mark('排行入口','本地单组QA仅验证榜单显示，不代表跨组结算',4);shot('核心_07排行.png')
finally:
 if started:
  print(rec.stop(),flush=True)
  if 'm' in globals():(D/'核心流程_时间点.json').write_text(json.dumps(m.steps,ensure_ascii=False,indent=2),encoding='utf-8')
 b.close()
rawmp4=D/'01_老虎机主界面与真实抽奖_raw.mp4';out=D/'01_老虎机主界面与真实抽奖_验收.mp4'
print(rec.build(str(raw),str(rawmp4)),flush=True)
print(rr.compose(str(rawmp4),m.steps,str(out),title='星璃老虎机｜主界面与真实抽奖',rules=['本地3080 / QA32584 / 协议2655','连续Game View录屏；无桌面操作','数值沿用已确认版本；未合并、未发版']),flush=True)
