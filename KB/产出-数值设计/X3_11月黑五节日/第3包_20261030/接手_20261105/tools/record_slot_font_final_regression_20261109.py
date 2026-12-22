"""Fresh regression against the final UI assembly; capture waits for actual frame writes."""
from pathlib import Path
import sys,json,time,ast,hashlib
from PIL import Image
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');M=Path('C:/x3-project');raw=Path('C:/X3RecDrafts_20261109_slot_font_final');assert not raw.exists()
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools');from unity_bridge import Bridge
import x3_game_rec as rec,x3_review_rec as rr,x3_actv_shot as shots
t=ast.parse((R/'tools/slot_live_action_20261109.py').read_text(encoding='utf-8'));prefix=next(ast.literal_eval(n.value) for n in t.body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='prefix' for x in n.targets))
prefix+='''void Click(string ui,string path){var go=UIObject(ui).transform.Find(path).gameObject;if(!go.activeInHierarchy)throw new System.Exception("Inactive "+path);var p=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current);var rt=(UnityEngine.RectTransform)go.transform;p.position=UnityEngine.RectTransformUtility.WorldToScreenPoint(UI.WndMgr.UICamera,rt.TransformPoint(rt.rect.center));var e=go.GetComponent<TFW.EventTriggerListener>();if(e==null)throw new System.Exception("No listener");e.OnPointerDown(p);e.OnPointerUp(p);e.OnPointerClick(p);}
int ShopIndex(int eid){return ((System.Collections.Generic.List<int>)typeof(UI.UIActvExchange).GetField("mExchangeIDs",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).GetValue(FindUI("UISlotMachineShop"))).IndexOf(eid);}
void Focus(int eid){UIObject("UISlotMachineShop").transform.Find("Root/Animation/Page/List").GetComponent<UnityEngine.UI.LoopVerticalScrollRect>().ScrollToCell(ShopIndex(eid),0f);}
void Buy(int eid,string btn="btn_Claim"){var index=ShopIndex(eid);var cell=System.Linq.Enumerable.First(UIObject("UISlotMachineShop").GetComponentsInChildren<UI.LoopScrollItem>(),x=>x.index==index);var go=cell.transform.Find(btn).gameObject;if(!go.activeInHierarchy)throw new System.Exception("Inactive shop action");var rt=(UnityEngine.RectTransform)go.transform;var p=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current);p.position=UnityEngine.RectTransformUtility.WorldToScreenPoint(UI.WndMgr.UICamera,rt.TransformPoint(new UnityEngine.Vector3(rt.rect.center.x,rt.rect.yMin+20,0)));var e=go.GetComponent<TFW.EventTriggerListener>();e.OnPointerDown(p);e.OnPointerUp(p);e.OnPointerClick(p);}
'''
manifest=R/'界面接手实现_20261106/gui-evidence.json';g=json.loads(manifest.read_text(encoding='utf-8'));rel='client/Assets/Scripts/UI/Hero/UIHeroSupremeSetPop.cs';g['targets'][str(W/rel)]=''
for p in list(g['targets']):
 path=Path(p);rel=path.relative_to(W);assert path.read_bytes()==(M/rel).read_bytes(),('Live source not equal owned deliverable',str(rel));g['targets'][p]=hashlib.sha256(path.read_bytes()).hexdigest()
b=Bridge(port=6401,timeout=60);events=[];views={}
def run(code):
 r=b.send({'type':'execute_code','params':{'action':'execute','code':code,'compiler':'roslyn','safety_checks':False}});events.append(r);(D/'字号终验回归_桥回执.json').write_text(json.dumps(events,ensure_ascii=False,indent=2),encoding='utf-8')
 assert r.get('status')=='success' and r.get('result',{}).get('success') is True,str(r)[:1800]
 return r['result'].get('data',{}).get('result'),json.dumps(r)
shots.call=run
def act(c):return run(prefix+c)
def shot(name,view=None):
 p=D/name;assert not p.exists();act('UnityEngine.ScreenCapture.CaptureScreenshot(@"'+str(p)+'");return "SHOT_REQUESTED";');deadline=time.monotonic()+10
 while True:
  try:
   if p.is_file() and p.stat().st_size>0:
    with Image.open(p) as im:im.verify()
    break
  except OSError:pass
  assert time.monotonic()<deadline,('Capture did not finish',str(p));time.sleep(.1)
 if view:views[view]=str(p)
 return p
def click(ui,path,wait=2):act('Click('+json.dumps(ui)+','+json.dumps(path)+');return "NATIVE_CLICK";');time.sleep(wait)
def entry(iid):act('UI.WndMgr.ClearPushes();UI.UIHelper.OpenActivityPanel('+str(iid)+'L,false);return "REAL_ACTIVITY_ENTRY";');time.sleep(3)
def popup_sources(name):
 p=D/name;act('var root=UIObject("UIHeroSupremeSetPop");var j=new Newtonsoft.Json.Linq.JArray();foreach(var row in new[]{"Row_Skin","Row_Frame","Row_Title"})j.Add(root.transform.Find("Root/Animation/BG/SetRows/"+row+"/Txt_Source").GetComponent<TFW.UI.TFWText>().text);System.IO.File.WriteAllText(@"'+str(p)+'",j.ToString());return "SOURCE_LABELS_SAVED";');return json.loads(p.read_text(encoding='utf-8'))
started=False
try:
 entry(7706001305701187585);print(rec.start(str(raw),30,540),flush=True);started=True;m=rr.Marker()
 m.mark('最终主界面与累计奖励','本轮实际编译0错；九档、六图案、正式物品图标');shot('字号终验_01主界面.png','主界面与九档累计奖励')
 act('UIObject("UISlotMachine").transform.Find("Root/StageBar/Viewport").GetComponent<UnityEngine.UI.ScrollRect>().horizontalNormalizedPosition=1;return "NATIVE_SCROLL_END";');time.sleep(2);shot('字号终验_02累计末档.png')
 click('UISlotMachine','Root/Animation/FeatureEntries/SetEntry');m.mark('老虎机套装来源修正','皮肤与头衔：排行榜；头像框：兑换商店');sources=popup_sources('字号终验_03老虎机套装来源.json');assert sources==['排行榜获取','兑换商店','排行榜获取'],sources;shot('字号终验_03套装修正.png','传说至尊切换与套装CG');click('UIHeroSupremeSetPop','Root/Animation/BG/BtnClose')
 act('UI.UIHeroSupremeSetPop.Open(101402);return "EXISTING_FUXIANG_CALLER_OPENED_WITH_DEFAULTS";');time.sleep(2);fallback=popup_sources('字号终验_04旧福箱默认来源.json');assert fallback==['排行榜获取','福箱抽奖','福箱抽奖'],fallback;shot('字号终验_04旧福箱回归.png');click('UIHeroSupremeSetPop','Root/Animation/BG/BtnClose')
 click('UISlotMachine','Root/Animation/FeatureEntries/SetEntry');assert popup_sources('字号终验_05缓存复用后老虎机来源.json')==sources;click('UIHeroSupremeSetPop','Root/Animation/BG/BtnClose')
 click('UISlotMachine','Root/Animation/Top/ActvRank/BtnRank');shot('字号终验_05排行.png');click('UIWorldTrendRank','Root/Animation/ReturnBtn')
 click('UISlotMachine','Root/Animation/Middle/Log/BtnLogList');m.mark('真实大奖记录回归','服务器三同宝箱记录；本轮重新进入确认');shot('字号终验_06大奖记录.png','排行榜与大奖记录');click('UISlotMachine','Root/Animation/Middle/Log/BtnLogList')
 entry(7706001305701187587);m.mark('每日独立入口与已领取态','六档已由真实请求领取，重新进入核对');shot('字号终验_07每日已领取.png','每日兑换独立入口')
 entry(7706001305701187588);act('Focus(3791018);return "UNMAX_ROW_FOCUSED";');time.sleep(2);act('Buy(3791018);return "NATIVE_UNMAX_CONFIRM_OPENED";');time.sleep(2);shot('字号终验_08未满级单卡确认.png','未满级单卡兑换');click('UIItemShopPop','Root/UITitle/Return')
 act('Focus(3791017);return "MAX_ROW_FOCUSED";');time.sleep(2);shot('字号终验_09满级卡.png','已满级置灰与服务端拒绝');act('Buy(3791017,"btn_locked");return "NATIVE_LOCKED_CARD_CLICK";');time.sleep(2)
 shot('字号终验_10五张返场卡.png','五行返场纪念卡标识')
 act('Focus(3791016);return "UNLIMITED_ROW_FOCUSED";');time.sleep(2);act('Buy(3791016);return "NATIVE_UNLIMITED_CONFIRM";');time.sleep(2);shot('字号终验_11无限加速确认.png','普通商品与无限加速回归');click('UIItemShopPop','Root/UITitle/Return')
 # Same native source entry used by inventory; no fabricated item or acquisition text.
 m.mark('道具获取提示与纪念卡册','背包共用ShowItemObtain入口；16语已另附逐语语言包及实机证据')
 result=act('return UI.UIHelper.ShowItemObtain(180080L,1L);')[0];time.sleep(2);shot('字号终验_12背包获取提示.png')
 (D/'字号终验_背包获取入口.json').write_text(json.dumps({'native_ShowItemObtain_return':result,'item':180080,'need':1,'screenshot':str(D/'字号终验_12背包获取提示.png')},ensure_ascii=False,indent=2),encoding='utf-8')
 act('UI.WndMgr.Show<UI.UIMemoryList>(new UI.UIMemoryList.UIMemoryListData{showType=UI.UIMemoryList.UIMemoryListType.Memorial});return "REAL_CARD_BOOK";');time.sleep(3)
 act('var u=FindUI("UIMemoryList");var ids=(System.Collections.Generic.List<int>)typeof(UI.UIMemoryList).GetField("mMemorialIDs",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).GetValue(u);UIObject("UIMemoryList").transform.Find("Root/Animation/Page_card/List").GetComponent<UnityEngine.UI.LoopVerticalScrollRect>().ScrollToCell(ids.IndexOf(80),0f);return "CARD_FOCUSED";');time.sleep(2);shot('字号终验_13卡册获取提示.png','卡册与背包获取提示16语')
finally:
 if started:print(rec.stop(),flush=True);(D/'字号终验回归_时间点.json').write_text(json.dumps(m.steps,ensure_ascii=False,indent=2),encoding='utf-8')
 b.close()
(D/'字号终验回归_源与画面映射.json').write_text(json.dumps({'targets':g['targets'],'views':views,'actual_assembly':str(D/'套装来源修正_实际编译.json'),'same_unchanged_exchange_code_real_transactions':str(D/'兑换流程_真实ACK.jsonl'),'visual_review_pending':True},ensure_ascii=False,indent=2),encoding='utf-8')
rawmp4=D/'06_卡册字号修复后全页回归_raw.mp4';out=D/'06_卡册字号修复后全页回归_验收.mp4'
print(rec.build(str(raw),str(rawmp4)),flush=True);print(rr.compose(str(rawmp4),m.steps,str(out),title='老虎机｜最终源码与界面回归',rules=['实际编译MVID已留档，源码等于交付WT','源未改的交易与16语完整验收另附视频','只在本地QA验证，未合并未发版']),flush=True)
