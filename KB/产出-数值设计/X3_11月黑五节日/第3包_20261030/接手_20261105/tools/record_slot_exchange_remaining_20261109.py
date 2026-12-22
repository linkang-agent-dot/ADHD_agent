"""Real native exchange, max-card denial, and unlimited-item regression."""
from pathlib import Path
import sys,json,time,ast
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';raw=Path('C:/X3RecDrafts_20261109_slot_exchange_remaining_v2');assert not raw.exists()
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools');from unity_bridge import Bridge
from x3_gm import send_cmds
import x3_game_rec as rec,x3_review_rec as rr,x3_actv_shot as shots
tree=ast.parse((R/'tools/slot_live_action_20261109.py').read_text(encoding='utf-8'));prefix=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='prefix' for t in n.targets))
prefix+='''
void Click(string ui,string path){var go=UIObject(ui).transform.Find(path).gameObject;if(!go.activeInHierarchy)throw new System.Exception("Inactive "+path);var p=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current);p.position=new UnityEngine.Vector2(-100,-100);var listener=go.GetComponent<TFW.EventTriggerListener>();listener.OnPointerDown(p);listener.OnPointerUp(p);listener.OnPointerClick(p);}
int ShopIndex(int eid){return ((System.Collections.Generic.List<int>)typeof(UI.UIActvExchange).GetField("mExchangeIDs",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).GetValue(FindUI("UISlotMachineShop"))).IndexOf(eid);}
void Focus(int eid){UIObject("UISlotMachineShop").transform.Find("Root/Animation/Page/List").GetComponent<UnityEngine.UI.LoopVerticalScrollRect>().ScrollToCell(ShopIndex(eid),0f);}
void Buy(int eid,string btn="btn_Claim"){var index=ShopIndex(eid);var cell=System.Linq.Enumerable.First(UIObject("UISlotMachineShop").GetComponentsInChildren<UI.LoopScrollItem>(),x=>x.index==index);var go=cell.transform.Find(btn).gameObject;if(!go.activeInHierarchy)throw new System.Exception("Inactive exchange button");var p=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current);var rt=(UnityEngine.RectTransform)go.transform;p.position=UnityEngine.RectTransformUtility.WorldToScreenPoint(UI.WndMgr.UICamera,rt.TransformPoint(new UnityEngine.Vector3(rt.rect.center.x,rt.rect.yMin+20,0)));var listener=go.GetComponent<TFW.EventTriggerListener>();listener.OnPointerDown(p);listener.OnPointerUp(p);listener.OnPointerClick(p);}
void CloseAdded(){var before=(System.Collections.Generic.HashSet<System.Type>)System.AppDomain.CurrentDomain.GetData("SlotQA.BeforeShopWindows");foreach(var u in new System.Collections.Generic.List<UI.UIBase>(UI.WndMgr.GetLayerUIs(UI.UILayer.Window)))if(!before.Contains(u.GetType()))UI.WndMgr.Hide(u.GetType());}
'''
b=Bridge(port=6401,timeout=60);events=[]
def run(code):
 r=b.send({'type':'execute_code','params':{'action':'execute','code':code,'compiler':'roslyn','safety_checks':False}});events.append(r)
 (D/'兑换流程_桥回执.json').write_text(json.dumps(events,ensure_ascii=False,indent=2),encoding='utf-8')
 assert r.get('status')=='success' and r.get('result',{}).get('success') is True,str(r)[:1200]
 return r['result'].get('data',{}).get('result'),json.dumps(r)
shots.call=run
def act(c):return run(prefix+c)
def shot(name):act('UnityEngine.ScreenCapture.CaptureScreenshot(@"'+str(D/name)+'");return "SHOT";')
def snap(name):
 code='''var m=Logic.G.Player.GetMeta<Logic.ActivityMeta>();var j=new Newtonsoft.Json.Linq.JObject{["medal"]=Logic.G.Player.GetMeta<Logic.StorageMeta>().GetItemNum(3791002),["book"]=Logic.G.Player.GetMeta<Logic.StorageMeta>().GetItemNum(19003),["speed1m"]=Logic.G.Player.GetMeta<Logic.StorageMeta>().GetItemNum(11001),["cardMax"]=m.IsExchangeMemorialCardMaxLevel(3791017),["cardBought"]=m.GetActivityExchangeNum(7706001305701187588L,3791017),["bookBought"]=m.GetActivityExchangeNum(7706001305701187588L,3791009),["speedBought"]=m.GetActivityExchangeNum(7706001305701187588L,3791016)};var cards=new Newtonsoft.Json.Linq.JArray();foreach(var id in GameCommon.Cfg.CItem.I(180079).UseParameter)if(Logic.G.Player.GetMeta<Logic.MemorialCardMeta>().GetMemorialCard(id,out var c))cards.Add(Newtonsoft.Json.Linq.JToken.FromObject(c));j["cards"]=cards;System.IO.File.WriteAllText(@"OUT",j.ToString());return "SNAPSHOT_SAVED";'''.replace('OUT',(D/(name+'.json')).as_posix())
 act(code)
started=False;wrapped=False
try:
 act('System.AppDomain.CurrentDomain.SetData("SlotQA.BeforeShopWindows",new System.Collections.Generic.HashSet<System.Type>(System.Linq.Enumerable.Select(UI.WndMgr.GetLayerUIs(UI.UILayer.Window),u=>u.GetType())));return "ORIGINAL_WINDOWS_CAPTURED";')
 # Observe the real ACK while preserving and calling the original business handler.
 act('''var f=typeof(Network.NetManager).GetField("sMsgHandlers",System.Reflection.BindingFlags.Static|System.Reflection.BindingFlags.NonPublic);var map=(System.Collections.Generic.Dictionary<System.Type,Network.MessageHandler>)f.GetValue(null);var old=map[typeof(cspb.EntityMessageNtf)];System.AppDomain.CurrentDomain.SetData("SlotQA.ExchangeOriginalHandler",old);map[typeof(cspb.EntityMessageNtf)]=new Network.MessageHandler{callback=msg=>{var nt=(cspb.EntityMessageNtf)msg;if((nt.ID==32584L||nt.ID==0)&&GameCommon.ProtoUtility.TryBytesToMsg(nt.msgData,out var inner,out var id)&&(inner is cspb.ActivityExchangeAck||inner is cspb.UpgradeAllMemorialCardAck))System.IO.File.AppendAllText(@"ACK",Newtonsoft.Json.JsonConvert.SerializeObject(inner)+System.Environment.NewLine);old.callback(msg);}};return "PASSIVE_ACK_OBSERVER_INSTALLED";'''.replace('ACK',(D/'兑换流程_真实ACK.jsonl').as_posix()));wrapped=True
 snap('兑换_00起始');print(rec.start(str(raw),30,540),flush=True);started=True;m=rr.Marker()
 m.mark('满级拦截与普通商品回归','未满级真实兑换已单独录制，本段继续验证服务端拦截');time.sleep(3)
 m.mark('构造满级测试前置','仅本QA：GM补卡，再走真实一键升级请求',verdict='warn')
 count=int(act('var max=GameCommon.MemorialCard.MemorialCardUtils.GetMemorialCardMaxLevel(79);return System.Linq.Enumerable.Sum(System.Linq.Enumerable.Range(2,max-1),lv=>GameCommon.MemorialCard.MemorialCardUtils.GetMemorialCardLevelUpgradeCost(79,lv));')[0])
 assert count>100 and count<10000,count
 gm=send_cmds(['!gm @32584 GMAddItem 180079 '+str(count)],wait=10,port=26080);(D/'兑换_满级前置GM_按当前表.txt').write_text(gm,encoding='utf-8');assert 'errCode=0' in gm,gm[-1000:]
 time.sleep(3);act('var req=new cspb.UpgradeAllMemorialCardReq();req.memorialCardIds.Add(79);Logic.G.Player.SendGameMsg(req);return "REAL_SINGLE_CARD_UPGRADE_REQUEST";');time.sleep(3);snap('兑换_04满级前置')
 j=json.loads((D/'兑换_04满级前置.json').read_text(encoding='utf-8'));assert j['cardMax'] is True,j
 act('CloseAdded();UI.UIHelper.OpenActivityPanel(7706001305701187587L,false);return "REAL_DAILY_ENTRY";');time.sleep(2)
 act('UI.UIHelper.OpenActivityPanel(7706001305701187588L,false);return "REAL_EXCHANGE_ENTRY";');time.sleep(2);act('Focus(3791017);return "FOCUSED";');time.sleep(2)
 m.mark('已满级置灰','同卡仍有兑换次数；按钮置灰并显示已满级');shot('兑换_05已满级置灰.png');time.sleep(3)
 act('Buy(3791017,"btn_locked");return "LOCKED_BUTTON_CLICKED";');time.sleep(2);shot('兑换_06满级提示.png')
 snap('兑换_06拒绝前')
 act('Logic.G.Player.SendGameMsg(new cspb.ActivityExchangeReq{activityId=7706001305701187588L,subItemId=3791017,num=1,actvType=GameCommon.Const.ActivityConst.TRIGGER_TYPE_EXCHANGE});return "RAW_REAL_REQUEST_SENT_FOR_SERVER_DENIAL";');time.sleep(3)
 snap('兑换_07拒绝后');m.mark('服务端拒绝重复兑换','绕过客户端本地检查发送真实请求；以原始ACK及资产不变为准');time.sleep(3)
 act('Focus(3791009);return "BOOK_ROW_FOCUSED";');time.sleep(2);act('Buy(3791009);return "BOOK_PURCHASE_OPENED";');time.sleep(2);act('Click("UIItemShopPop","Root/blow_btn/Confirm");return "BOOK_CONFIRMED";');time.sleep(3);snap('兑换_08技能书回归');shot('兑换_08技能书回归.png');act('CloseAdded();return "PURCHASE_CLOSED";')
 m.mark('普通商品回归','传奇技能书：20勋章换1本，核对到账和限购')
 act('Focus(3791016);return "UNLIMITED_ROW_FOCUSED";');time.sleep(2)
 for i in range(2):
  act('Buy(3791016);return "UNLIMITED_PURCHASE_OPENED";');time.sleep(1);act('Click("UIItemShopPop","Root/blow_btn/Confirm");return "UNLIMITED_CONFIRMED";');time.sleep(2);act('CloseAdded();return "PURCHASE_CLOSED";')
 snap('兑换_09无限加速回归');shot('兑换_09无限加速回归.png');m.mark('无限加速连续兑换两次','每次1勋章换1分钟加速；次数不锁死');time.sleep(4)
finally:
 if wrapped:
  act('''var f=typeof(Network.NetManager).GetField("sMsgHandlers",System.Reflection.BindingFlags.Static|System.Reflection.BindingFlags.NonPublic);var map=(System.Collections.Generic.Dictionary<System.Type,Network.MessageHandler>)f.GetValue(null);map[typeof(cspb.EntityMessageNtf)]=(Network.MessageHandler)System.AppDomain.CurrentDomain.GetData("SlotQA.ExchangeOriginalHandler");System.AppDomain.CurrentDomain.SetData("SlotQA.ExchangeOriginalHandler",null);return "ORIGINAL_ACK_HANDLER_RESTORED";''')
 if started:
  print(rec.stop(),flush=True);(D/'兑换流程_时间点.json').write_text(json.dumps(m.steps,ensure_ascii=False,indent=2),encoding='utf-8')
 b.close()
rawmp4=D/'02b_满级拦截与商品回归_raw.mp4';out=D/'02b_满级拦截与商品回归_验收.mp4'
print(rec.build(str(raw),str(rawmp4)),flush=True)
print(rr.compose(str(rawmp4),m.steps,str(out),title='老虎机兑换｜返场卡与满级拦截',rules=['仅本地3080 QA32584','点击真实确认按钮；不伪造回包','满级以实际升级后等级判定；原始ACK留档']),flush=True)
