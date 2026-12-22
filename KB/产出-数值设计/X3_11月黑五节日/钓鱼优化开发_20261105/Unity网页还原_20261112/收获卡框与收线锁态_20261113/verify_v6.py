from pathlib import Path
import sys,json,time
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools')
from unity_bridge import Bridge
case=Path(__file__).parent;out=case/'runtime-v6';out.mkdir(exist_ok=True)
qa=json.loads(Path('E:/X3FishingReopen_20261113_100206/qa.json').read_text(encoding='utf-8'));aid=str(qa['aid'])+'L'
b=None
for _ in range(30):
 try:
  b=Bridge(port=6401,timeout=5)
  if 'UNITY-MCP' in b.hello:b.sock.settimeout(40);break
  b.close();b=None
 except OSError:pass
 time.sleep(2)
if b is None:raise RuntimeError('Bridge not ready')
root='''UnityEngine.GameObject Root(UI.UIBase w){if(w==null)return null;for(var t=w.GetType();t!=null;t=t.BaseType){var p=t.GetProperty("GameObject",System.Reflection.BindingFlags.Public|System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.DeclaredOnly);if(p!=null)return p.GetValue(w)as UnityEngine.GameObject;}return null;}object Field(object o,string n){for(var t=o.GetType();t!=null;t=t.BaseType){var f=t.GetField(n,System.Reflection.BindingFlags.Public|System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.DeclaredOnly);if(f!=null)return f.GetValue(o);}throw new System.Exception("No field "+n);}'''
def cs(code):
 r=b.send({'type':'execute_code','params':{'action':'execute','code':root+code,'safety_checks':False}})
 assert r.get('result',{}).get('success'),r
 return r['result']['data'].get('result')
def method(win,name,args='null'):
 return cs('var w=UI.WndMgr.GetByTypeName('+json.dumps(win)+');var m=w.GetType().GetMethod('+json.dumps(name)+',System.Reflection.BindingFlags.Public|System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance);if(m==null)throw new System.Exception("No method");m.Invoke(w,'+args+');return "called";')
def close(win):
 return cs('var w=UI.WndMgr.GetByTypeName('+json.dumps(win)+');if(w==null||!w.IsActive)return "absent";for(var t=w.GetType();t!=null;t=t.BaseType){var m=t.GetMethod("CloseSelf",System.Reflection.BindingFlags.Public|System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.DeclaredOnly,null,System.Type.EmptyTypes,null);if(m!=null){m.Invoke(w,null);return "closed";}}throw new System.Exception("No close");')
def clickcode(expr):
 return cs('var go='+expr+';var e=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current);UnityEngine.EventSystems.ExecuteEvents.Execute(go,e,UnityEngine.EventSystems.ExecuteEvents.pointerDownHandler);UnityEngine.EventSystems.ExecuteEvents.Execute(go,e,UnityEngine.EventSystems.ExecuteEvents.pointerUpHandler);UnityEngine.EventSystems.ExecuteEvents.Execute(go,e,UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);return "clicked";')
def click(win,path):return clickcode('Root(UI.WndMgr.GetByTypeName('+json.dumps(win)+')).transform.Find('+json.dumps(path)+').gameObject')
def shot(name,win):
 time.sleep(1.3)
 data=cs('var w=UI.WndMgr.GetByTypeName('+json.dumps(win)+');if(w==null||!w.IsActive)throw new System.Exception("Not active '+win+'");return Newtonsoft.Json.JsonConvert.SerializeObject(Root(w).GetComponentsInChildren<UnityEngine.RectTransform>(true).Select(r=>{var t=r.GetComponent<UnityEngine.UI.Text>();var im=r.GetComponent<UnityEngine.UI.Image>();return new{name=r.name,parent=r.parent!=null?r.parent.name:null,active=r.gameObject.activeInHierarchy,size=r.rect.size.ToString(),position=r.anchoredPosition.ToString(),text=t!=null?t.text:null,fontSize=t!=null?t.fontSize:0,preferredHeight=t!=null?t.preferredHeight:0,material=im!=null&&im.material!=null?im.material.name:null,sprite=im!=null&&im.sprite!=null?im.sprite.name:null};}));')
 (out/(name+'.json')).write_text(data,encoding='utf-8');p=out/(name+'.png');assert not p.exists(),p
 cs('UnityEngine.ScreenCapture.CaptureScreenshot('+json.dumps(p.as_posix())+');return "requested";')
 for _ in range(40):
  if p.is_file()and p.stat().st_size>0:break
  time.sleep(.2)
 assert p.is_file();print('SHOT',name,flush=True)
try:
 for _ in range(35):
  if cs('var w=UI.WndMgr.GetByTypeName("UIMain");return (Logic.G.PlayerID==32660&&w!=null&&w.IsActive).ToString();')=='True':break
  time.sleep(2)
 else:raise RuntimeError('QA login not settled')
 assert cs('return Logic.G.Player.GetMeta<Logic.ActivityMeta>().CheckFishingGame('+aid+').ToString();')=='0'
 cs('UI.WndMgr.ClearPushes();UI.UIHelper.OpenActivityPanel('+aid+',false);return "open main";');time.sleep(3)
 (out/'native-source-state.json').write_text(cs('var w=UI.WndMgr.GetByTypeName("UIActivityFishGame");var rt=typeof(UI.UiFishingResult);var sh=UnityEngine.Shader.Find("UI/FishingHarvestQuality20261112");return Newtonsoft.Json.JsonConvert.SerializeObject(new{uid=Logic.G.PlayerID,boardMethod=w.GetType().GetMethod("ShowTargetColumnRules",System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance)!=null,oldPaperField=rt.GetField("mHarvestParchment",System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance)!=null,shaderErrors=UnityEditor.ShaderUtil.GetShaderMessages(sh).Select(x=>new{severity=x.severity.ToString(),message=x.message}),tabs=Field(UI.WndMgr.Get<UI.UIActvMainPanel>(),"mActivityDatas")});'),encoding='utf-8')
 shot('main_entries_fixed_idle','UIActvMainPanel')
 # Presentation-only result states. No claim/request/GM is sent, no native fishing transaction is replaced.
 for q in range(1,5):
  cs('var fish=GameCommon.Cfg.CActvFishingGameFish.Instance.Configs.Values.First(x=>x.Quality=='+str(q)+');var cfg=Logic.G.Player.GetMeta<Logic.ActivityMeta>().GetFishingGameConfig('+aid+');var j=new Newtonsoft.Json.Linq.JObject{["catches"]=new Newtonsoft.Json.Linq.JArray(new Newtonsoft.Json.Linq.JObject{["fishId"]=fish.ID,["count"]=1,["weightGram"]=1000}),["otherRewards"]=new Newtonsoft.Json.Linq.JArray(new Newtonsoft.Json.Linq.JObject{["itemID"]=cfg.FishCoinItemID,["num"]=fish.Point})};var reward=j.ToObject<cspb.FishingGameReward>();UI.WndMgr.Show<UI.UiFishingResult>(new UI.FishingGameUIData{ActivityId='+aid+',Reward=reward,CatchCount=1});return fish.ID.ToString();')
  shot('presentation_only_card_q'+str(q),'UiFishingResult')
  method('UiFishingResult','CloseHarvestOrResult');time.sleep(.8)
 clickcode('(UnityEngine.GameObject)Field(UI.WndMgr.GetByTypeName("UIActivityFishGame"),"mGoOrderShopBtn")')
 shot('board_level_target_rules','UIConfirmPopup');close('UIConfirmPopup')
 cs('var t=typeof(UI.UIActivityFishGame).Assembly.GetType("UI.FishingGameNavigation");return t.GetMethod("ShowBaitPacks",System.Reflection.BindingFlags.Public|System.Reflection.BindingFlags.Static).Invoke(null,new object[]{'+aid+',0});')
 shot('bait_common_gift','UIHeroExchangePack')
 (out/'bait-gift-bindings.json').write_text(cs('var w=UI.WndMgr.Get<UI.UIHeroExchangePack>();var d=w.Data;return Newtonsoft.Json.JsonConvert.SerializeObject(new{cfgs=d.packIDs,instances=d.giftIDs,rows=Root(w).GetComponentsInChildren<UnityEngine.UI.Text>(true).Where(x=>x.gameObject.activeInHierarchy).Select(x=>x.text)});'),encoding='utf-8')
 close('UIHeroExchangePack')
 click('UIActivityFishGame','SafeArea/Content/BtnBook');shot('atlas_overview_scene','UiFishingAtlas')
 click('UiFishingAtlas','Book/21201482/CollectionRewardsEntry');shot('atlas_rewards_large_top','UiFishingAtlas')
 cs('var w=UI.WndMgr.GetByTypeName("UiFishingAtlas");((UnityEngine.UI.ScrollRect)Field(w,"mCollectionScroll")).verticalNormalizedPosition=0;return "bottom";');shot('atlas_rewards_large_bottom','UiFishingAtlas')
 click('UiFishingAtlas','CollectionRewardsDialog/Panel/Close');close('UiFishingAtlas')
 cs('var w=UI.WndMgr.Get<UI.UIActvMainPanel>();var tabs=(System.Collections.Generic.List<UI.UIActivityData>)Field(w,"mActivityDatas");var i=tabs.FindIndex(x=>x.CfgId==10072111);if(i<0)throw new System.Exception("Puzzle still missing");var tc=Field(w,"mTabGroupControllerContent");tc.GetType().GetMethod("SwitchTab").Invoke(tc,new object[]{i});return i.ToString();')
 shot('puzzle_tab','UIActvMainPanel')
 cs('UI.UIHelper.OpenActivityPanel('+aid+',false);return "return main";');time.sleep(1)
 (out/'presentation-only-note.json').write_text(json.dumps({'cards_q1_to_q4':'UI-only states with real fish/config IDs, synthetic display reward; no network claim or inventory modification','remaining':'Real manual fishing/pose lifetime/entry transition not verified by these screenshots'},indent=2),encoding='utf-8')
 print('V6 BATCH CAPTURED',flush=True)
finally:b.close()
