"""Continuous runtime check: genuine jackpot record, CG, six daily claims, item source, BP/cum."""
from pathlib import Path
import sys,json,ast,time
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';raw=Path('C:/X3RecDrafts_20261109_slot_remaining_ui');assert not raw.exists()
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools');from unity_bridge import Bridge
import x3_game_rec as rec,x3_review_rec as rr,x3_actv_shot as shots
t=ast.parse((R/'tools/slot_live_action_20261109.py').read_text(encoding='utf-8'));prefix=next(ast.literal_eval(n.value) for n in t.body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='prefix' for x in n.targets))
prefix+='''void Click(string ui,string path){var go=UIObject(ui).transform.Find(path).gameObject;if(!go.activeInHierarchy)throw new System.Exception("Inactive "+path);var p=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current);var rt=(UnityEngine.RectTransform)go.transform;p.position=UnityEngine.RectTransformUtility.WorldToScreenPoint(UI.WndMgr.UICamera,rt.TransformPoint(rt.rect.center));var e=go.GetComponent<TFW.EventTriggerListener>();if(e==null)throw new System.Exception("Listener missing");e.OnPointerDown(p);e.OnPointerUp(p);e.OnPointerClick(p);}
'''
b=Bridge(port=6401,timeout=60);events=[]
def run(code):
 r=b.send({'type':'execute_code','params':{'action':'execute','code':code,'compiler':'roslyn','safety_checks':False}});events.append(r);(D/'附属界面_桥回执.json').write_text(json.dumps(events,ensure_ascii=False,indent=2),encoding='utf-8')
 assert r.get('status')=='success' and r.get('result',{}).get('success') is True,str(r)[:1200]
 return r['result'].get('data',{}).get('result'),json.dumps(r)
shots.call=run
def act(c):return run(prefix+c)
def shot(name):act('UnityEngine.ScreenCapture.CaptureScreenshot(@"'+str(D/name)+'");return "SHOT";')
def state(name):act('var m=Logic.G.Player.GetMeta<Logic.ActivityMeta>();var j=new Newtonsoft.Json.Linq.JObject{["slot"]=Newtonsoft.Json.Linq.JToken.FromObject(m.GetSlotMachineData(7706001305701187585L)),["records"]=Newtonsoft.Json.Linq.JToken.FromObject(m.GetCraftingServerBestRecords(7706001305701187585L)),["medals"]=Logic.G.Player.GetMeta<Logic.StorageMeta>().GetItemNum(3791002)};System.IO.File.WriteAllText(@"'+str(D/(name+'.json'))+'",j.ToString());return "STATE_SAVED";')
started=False
try:
 act('UI.UIHelper.OpenActivityPanel(7706001305701187585L,false);return "NATIVE_MAIN_ENTRY";');time.sleep(2)
 print(rec.start(str(raw),30,540),flush=True);started=True;m=rr.Marker()
 m.mark('真实大奖记录','实际第76次QA抽奖命中三同勋章宝箱；不注入假记录');time.sleep(3)
 act('Click("UISlotMachine","Root/Animation/Middle/Log/BtnLogList");return "NATIVE_RECORD_POPUP";');time.sleep(3);shot('附属_01大奖记录.png');state('附属_01实际记录');act('Click("UISlotMachine","Root/Animation/Middle/Log/BtnLogList");return "RECORD_POPUP_CLOSED";')
 m.mark('至尊宣传CG','原生CG按钮，完整播放后返回老虎机')
 act('Click("UISlotMachine","Root/Animation/FeatureEntries/BtnPlayCG");return "NATIVE_CG_ENTRY";');time.sleep(3);shot('附属_02宣传CG.png');time.sleep(12)
 act('UI.UIHelper.OpenActivityPanel(7706001305701187587L,false);return "NATIVE_DAILY_ENTRY";');time.sleep(2);m.mark('每日任务独立入口','真实抽奖形成六档进度；按前置顺序领取');shot('附属_03每日领取前.png');state('附属_03每日领取前')
 for i in range(6):
  act('Click("UISlotMachineDaily","Root/DailyPanel/Row'+str(i)+'/Claim");return "NATIVE_DAILY_CLAIM_SENT";');time.sleep(1.5);act('UI.WndMgr.Hide(typeof(UI.UIItemReceive));return "NATIVE_REWARD_POPUP_CLOSED";')
 state('附属_04每日领取后');shot('附属_04六档已领取.png');time.sleep(3)
 act('UI.UIHelper.OpenActivityPanel(7706001305701187588L,false);return "NATIVE_EXCHANGE_ENTRY";');time.sleep(2)
 act('var u=FindUI("UISlotMachineShop");var ids=(System.Collections.Generic.List<int>)typeof(UI.UIActvExchange).GetField("mExchangeIDs",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).GetValue(u);UIObject("UISlotMachineShop").transform.Find("Root/Animation/Page/List").GetComponent<UnityEngine.UI.LoopVerticalScrollRect>().ScrollToCell(ids.IndexOf(3791018),0f);return "CARD_ROW_FOCUSED";');time.sleep(2)
 m.mark('返场卡道具获取提示','点击真实货架卡片图标，复用背包道具详情组件')
 act('var u=FindUI("UISlotMachineShop");var ids=(System.Collections.Generic.List<int>)typeof(UI.UIActvExchange).GetField("mExchangeIDs",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).GetValue(u);var index=ids.IndexOf(3791018);var cell=System.Linq.Enumerable.First(UIObject("UISlotMachineShop").GetComponentsInChildren<UI.LoopScrollItem>(),x=>x.index==index);var go=cell.transform.Find("GoodsItem/UIItemTemplate").gameObject;var rt=(UnityEngine.RectTransform)go.transform;var p=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current);p.position=UnityEngine.RectTransformUtility.WorldToScreenPoint(UI.WndMgr.UICamera,rt.TransformPoint(rt.rect.center));var e=go.GetComponent<TFW.EventTriggerListener>();e.OnPointerDown(p);e.OnPointerUp(p);e.OnPointerClick(p);return "NATIVE_ITEM_INFO_CLICKED";');time.sleep(3);shot('附属_05道具详情获取提示.png')
 # Open two real sibling activities; never creates mock products or paid receipts.
 act('UI.UIHelper.OpenActivityPanel(7706000254224564224L,false);return "NATIVE_BP_ENTRY";');time.sleep(4);m.mark('老虎机通行证','仅验证真实页面、免费/付费轨道和返回路径；不模拟付费');shot('附属_06通行证.png');time.sleep(3)
 act('UI.UIHelper.OpenActivityPanel(7706000267109466112L,false);return "NATIVE_CUMULATIVE_ENTRY";');time.sleep(4);m.mark('老虎机专属累充','真实同组活动入口，档位沿用已确认数值');shot('附属_07累充.png');time.sleep(3)
finally:
 if started:print(rec.stop(),flush=True);(D/'附属界面_时间点.json').write_text(json.dumps(m.steps,ensure_ascii=False,indent=2),encoding='utf-8')
 b.close()
rawmp4=D/'04_记录CG每日兑换与BP累充_raw.mp4';out=D/'04_记录CG每日兑换与BP累充_验收.mp4'
print(rec.build(str(raw),str(rawmp4)),flush=True);print(rr.compose(str(rawmp4),m.steps,str(out),title='老虎机｜真实记录、每日与配套活动',rules=['本地3080 QA32584，活动实例均真实','大奖来自实际服务端SReward记录','BP/累充仅页面验收，不伪造支付']),flush=True)
