"""Native UI actions, without desktop focus or fake screen objects."""
from pathlib import Path
import sys,json,datetime
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109'
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools');from unity_bridge import Bridge
prefix='''if(Logic.G.PlayerID!=32584L||Logic.G.ServerID!=3080)throw new System.Exception("Wrong QA target");
var gp=typeof(UI.UIBase).GetProperty("GameObject",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic);
UI.UIBase FindUI(string name){foreach(var layer in new[]{UI.UILayer.Scene,UI.UILayer.Window,UI.UILayer.Overlying,UI.UILayer.Warning,UI.UILayer.Guide,UI.UILayer.Floats})foreach(var u in UI.WndMgr.GetLayerUIs(layer))if(u.GetType().Name==name)return u;throw new System.Exception("UI missing "+name);}
UnityEngine.GameObject UIObject(string name){return (UnityEngine.GameObject)gp.GetValue(FindUI(name));}
'''
a=sys.argv[1:];cmd=a[0]
if cmd=='open':code='UI.WndMgr.ClearPushes();UI.UIHelper.OpenActivityPanel('+str(int(a[1]))+'L,false);return "REAL_ACTIVITY_ENTRY_OPENED";'
elif cmd=='click':
 code='''var go=UIObject(NAME).transform.Find(PATH).gameObject;if(!go.activeInHierarchy)throw new System.Exception("Inactive button");var e=go.GetComponent<TFW.EventTriggerListener>();if(e==null)throw new System.Exception("Native click listener missing");var pointer=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current);pointer.position=new UnityEngine.Vector2(-100,-100);e.OnPointerClick(pointer);return "NATIVE_CLICK_DISPATCHED";'''.replace('NAME',json.dumps(a[1])).replace('PATH',json.dumps(a[2]))
elif cmd=='shot':code='UnityEngine.ScreenCapture.CaptureScreenshot(@"'+str(D/a[1])+'");return "CAPTURE_REQUESTED";'
elif cmd=='close':code='UI.WndMgr.Hide(FindUI('+json.dumps(a[1])+').GetType());return "NATIVE_UI_CLOSED";'
elif cmd=='book-open':code='UI.WndMgr.Show<UI.UIMemoryList>(new UI.UIMemoryList.UIMemoryListData{showType=UI.UIMemoryList.UIMemoryListType.Memorial});return "NATIVE_CARD_BOOK_OPENED";'
elif cmd=='book-focus':code='var u=FindUI("UIMemoryList");var ids=(System.Collections.Generic.List<int>)typeof(UI.UIMemoryList).GetField("mMemorialIDs",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).GetValue(u);var index=ids.IndexOf('+str(int(a[1]))+');if(index<0)throw new System.Exception("Card not in current native category");UIObject("UIMemoryList").transform.Find("Root/Animation/Page_card/List").GetComponent<UnityEngine.UI.LoopVerticalScrollRect>().ScrollToCell(index,0f);return "NATIVE_BOOK_FOCUSED";'
elif cmd in ['shop-focus','shop-click','shop-read']:
 eid=int(a[1]);out=D/('兑换行_'+str(eid)+'.json')
 code='''var u=FindUI("UISlotMachineShop");var go=UIObject("UISlotMachineShop");var ids=(System.Collections.Generic.List<int>)typeof(UI.UIActvExchange).GetField("mExchangeIDs",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).GetValue(u);var index=ids.IndexOf(EID);if(index<0)throw new System.Exception("Exchange row absent");'''.replace('EID',str(eid))
 if cmd=='shop-focus':code+='go.transform.Find("Root/Animation/Page/List").GetComponent<UnityEngine.UI.LoopVerticalScrollRect>().ScrollToCell(index,0f);return "NATIVE_SHOP_SCROLLED";'
 else:
  code+='''var cells=go.GetComponentsInChildren<UI.LoopScrollItem>();var cell=System.Linq.Enumerable.FirstOrDefault(cells,x=>x.index==index);if(cell==null)throw new System.Exception("Virtualized row not visible");'''
  if cmd=='shop-click':code+='''var target=cell.transform.Find(BUTTON).gameObject;if(!target.activeInHierarchy)throw new System.Exception("Button inactive");var pointer=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current);pointer.position=new UnityEngine.Vector2(-100,-100);var listener=target.GetComponent<TFW.EventTriggerListener>();listener.OnPointerDown(pointer);listener.OnPointerUp(pointer);listener.OnPointerClick(pointer);return "SHOP_NATIVE_CLICKED";'''.replace('BUTTON',json.dumps(a[2] if len(a)>2 else 'btn_Claim'))
  else:code+='''var j=new Newtonsoft.Json.Linq.JObject{["exchangeID"]=EID,["index"]=index,["claimActive"]=cell.transform.Find("btn_Claim").gameObject.activeInHierarchy,["lockedActive"]=cell.transform.Find("btn_locked").gameObject.activeInHierarchy,["maskActive"]=cell.transform.Find("GoodsItem/Mask").gameObject.activeInHierarchy,["cardMax"]=Logic.G.Player.GetMeta<Logic.ActivityMeta>().IsExchangeMemorialCardMaxLevel(EID)};j["texts"]=new Newtonsoft.Json.Linq.JArray(System.Linq.Enumerable.Select(cell.GetComponentsInChildren<TFW.UI.TFWText>(true),t=>new Newtonsoft.Json.Linq.JObject{["node"]=t.name,["active"]=t.gameObject.activeInHierarchy,["text"]=t.text}));System.IO.File.WriteAllText(@"OUTPUT",j.ToString());return "SHOP_ROW_SAVED";'''.replace('EID',str(eid)).replace('OUTPUT',out.as_posix())
elif cmd=='dump':
 out=D/('控件_'+a[1]+'.json')
 code='''var root=UIObject(NAME).transform;var nodes=new Newtonsoft.Json.Linq.JArray();foreach(var t in root.GetComponentsInChildren<UnityEngine.Transform>(true)){var path=t.name;var p=t.parent;while(p!=null&&p!=root){path=p.name+"/"+path;p=p.parent;}var n=new Newtonsoft.Json.Linq.JObject{["path"]=path,["active"]=t.gameObject.activeInHierarchy,["components"]=string.Join(",",System.Linq.Enumerable.Select(t.GetComponents<UnityEngine.Component>(),c=>c==null?"missing":c.GetType().Name))};var txt=t.GetComponent<TFW.UI.TFWText>();if(txt!=null)n["text"]=txt.text;nodes.Add(n);}System.IO.File.WriteAllText(@"OUTPUT",nodes.ToString());return "UI_DUMP_SAVED";'''.replace('NAME',json.dumps(a[1])).replace('OUTPUT',out.as_posix())
elif cmd=='state':
 out=D/'QA活动运行状态.json'
 code='''var j=new Newtonsoft.Json.Linq.JObject();j["uid"]=Logic.G.PlayerID;j["sid"]=Logic.G.ServerID;var windows=new Newtonsoft.Json.Linq.JArray();foreach(var layer in new[]{UI.UILayer.Scene,UI.UILayer.Window,UI.UILayer.Overlying,UI.UILayer.Warning,UI.UILayer.Guide,UI.UILayer.Floats})foreach(var u in UI.WndMgr.GetLayerUIs(layer)){var go=(UnityEngine.GameObject)gp.GetValue(u);windows.Add(new Newtonsoft.Json.Linq.JObject{["type"]=u.GetType().Name,["active"]=go.activeInHierarchy});}j["windows"]=windows;
var meta=Logic.G.Player.GetMeta<Logic.ActivityMeta>();var activities=new Newtonsoft.Json.Linq.JObject();foreach(var cfg in new[]{103791,103792,103793,103794,103795})activities[cfg.ToString()]=Newtonsoft.Json.Linq.JToken.FromObject(meta.GetActivityIdsByCfgID(cfg));j["activities"]=activities;
j["slot"]=Newtonsoft.Json.Linq.JToken.FromObject(meta.GetSlotMachineData(7706001305701187585L));j["balanceCoin"]=Logic.G.Player.GetMeta<Logic.StorageMeta>().GetItemNum(3791001);j["balanceMedal"]=Logic.G.Player.GetMeta<Logic.StorageMeta>().GetItemNum(3791002);
j["growthboxPath"]=TFW.DisplayKeyExtension.ToDisplayKeyAssetPath("DK_icon_item_bf_celeste_growthbox");
j["legendPath"]=TFW.DisplayKeyExtension.ToDisplayKeyAssetPath("DK_video_celeste_skin03_entrance_sbs");j["supremePath"]=TFW.DisplayKeyExtension.ToDisplayKeyAssetPath("DK_video_celeste_skin04_entrance_sbs");
var slot=System.Linq.Enumerable.FirstOrDefault(UI.WndMgr.GetLayerUIs(UI.UILayer.Window),u=>u.GetType().Name=="UISlotMachine");if(slot!=null){j["supremeSelected"]=(bool)slot.GetType().GetField("mV5Supreme",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).GetValue(slot);j["roleVideoKey"]=((UnityEngine.GameObject)gp.GetValue(slot)).transform.Find("Root/Role").GetComponent<Utils.EffectDisplay>().VideoDisplayKey;}
System.IO.File.WriteAllText(@"OUTPUT",j.ToString());return "STATE_SAVED";'''.replace('OUTPUT',out.as_posix())
else:raise ValueError(cmd)
b=Bridge(port=6401,timeout=60)
try:r=b.send({'type':'execute_code','params':{'action':'execute','code':prefix+code,'compiler':'roslyn','safety_checks':False}})
finally:b.close()
p=D/('动作_'+cmd+'_'+datetime.datetime.now().strftime('%H%M%S')+'.json');p.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
assert r.get('status')=='success' and r.get('result',{}).get('success') is True,str(r)[:2000]
print(cmd,'OK',p,flush=True)
