from pathlib import Path
import sys,json,time,datetime,subprocess,traceback,re,hashlib
BASE=Path(r'C:\ADHD_agent\KB\产出-本地化与美术\X3\节日黑金皮肤礼包_20261031\Unity接入验收_20261031');OUT=BASE/('手动换装复验_'+datetime.datetime.now().strftime('%H%M%S'));OUT.mkdir();sys.path.insert(0,str(BASE));sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools')
from unity_bridge import Bridge
import acceptance_driver as a,x3_actv_shot as shot
b=Bridge(port=6401,timeout=45)
def call(code):
 r=b.send({'type':'execute_code','params':{'action':'execute','code':code,'safety_checks':False}})
 if r.get('status')!='success' or not r.get('result',{}).get('success'):raise RuntimeError(json.dumps(r,ensure_ascii=False))
 return r['result']['data'].get('result'),json.dumps(r,ensure_ascii=False)
a.call=call;shot.call=call;a.OUT=OUT
r0=subprocess.run
def limited(args,*pos,**kw):
 if isinstance(args,list) and args[0]=='ffmpeg':args=args.copy();args[1:1]=['-filter_threads','1','-filter_complex_threads','1'];args[-1:-1]=['-threads','2']
 return r0(args,*pos,**kw)
subprocess.run=limited
rawdir=Path(r'E:\X3BlackGoldAcceptance_20261031')/('manual_dress_'+datetime.datetime.now().strftime('%H%M%S'));raw=OUT/'手动换装_竖版.mp4';video=OUT/'手动换装_录屏验收.mp4';marker=None;failure=None;hits=[]
logdir=Path(r'C:\x3-project\server\GameServer\bin\Debug\net8.0\logs');logs=[p for p in logdir.glob('game-3080.*.log') if re.match(r'game-3080\.\d{8}\.log$',p.name)];assert logs;log=max(logs,key=lambda x:x.stat().st_mtime);offset=log.stat().st_size

def open_skin(skin):
 a.run('UI.WndMgr.ClearPushes();UI.WndMgr.Hide("UIPackCommonPop");UI.WndMgr.Hide("UIHeroInfo");UI.WndMgr.Show<UI.UIHeroInfo>(new UI.UIHeroInfoData{heroCfgID=1036,allHeroCfgIDs=new System.Collections.Generic.List<int>{1036},showSkinView=true,previewSkinCfgID='+str(skin)+'});return "native hero skin view";');time.sleep(2)
def state(name):
 s=a.run('var h=Logic.G.Player.GetMeta<Logic.HeroMeta>();var w=UI.WndMgr.GetByTypeName("UIHeroInfo");return new{uid=Logic.G.PlayerID,heroID=h.GetHeroWithCfgID(1036).id,dress=h.GetHeroWithCfgID(1036).DressID,permanent=h.IsHaveSkin(103603),expiry=h.GetSkinExpireTime(103603),selected=w==null?0:(int)w.GetType().GetField("mTempHeroSkinCfgID",System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance).GetValue(w)};');a.save(name+'.json',s);return s

def pointer(code,label):
 code+=r'''var rect=go.GetComponent<UnityEngine.RectTransform>();var canvas=go.GetComponentInParent<UnityEngine.Canvas>();var pos=UnityEngine.RectTransformUtility.WorldToScreenPoint(canvas.worldCamera??canvas.rootCanvas.worldCamera,rect.TransformPoint(rect.rect.center));var e=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current){position=pos,button=UnityEngine.EventSystems.PointerEventData.InputButton.Left,clickCount=1};var hits=new System.Collections.Generic.List<UnityEngine.EventSystems.RaycastResult>();UnityEngine.EventSystems.EventSystem.current.RaycastAll(e,hits);if(hits.Count==0)throw new System.Exception("No hit");var hit=hits[0].gameObject;var ok=hit==go||hit.transform.IsChildOf(go.transform);if(!ok)return new{ok=false,target=go.name,top=hit.name,pos=pos.ToString()};UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy<UnityEngine.EventSystems.IPointerDownHandler>(hit,e,UnityEngine.EventSystems.ExecuteEvents.pointerDownHandler);UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy<UnityEngine.EventSystems.IPointerUpHandler>(hit,e,UnityEngine.EventSystems.ExecuteEvents.pointerUpHandler);var handler=UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy<UnityEngine.EventSystems.IPointerClickHandler>(hit,e,UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);return new{ok=handler!=null,target=go.name,top=hit.name,pos=pos.ToString()};'''
 s=a.run(code);hits.append({'label':label,**s});a.save('pointer_hits.json',hits);assert s['ok'],s

def use():pointer('var go=UI.WndMgr.GetByTypeName("UIHeroInfo").FindChild("Root/Animation/HeroSkin/Btn/BtnChoose");','native Use button')
try:
 ready=a.run('return new{playing=UnityEditor.EditorApplication.isPlaying,compiling=UnityEditor.EditorApplication.isCompiling,uid=Logic.G.PlayerID,canOriginal=Logic.G.Player.GetMeta<Logic.HeroMeta>().IsSkinCanUse(103602)};');assert ready['playing'] and not ready['compiling'] and ready['uid']==30978 and ready['canOriginal'],ready
 a.save('preflight.json',ready);open_skin(103603);before=state('before');assert before['permanent'] and before['dress']==103603
 assert 'rec started' in str(a.rec.start(str(rawdir),fps=30,width=540));marker=a.rr.Marker();marker.mark('真实手动换装复验','已有永久103603；不发道具、不改解锁缓存、不切Play',verdict='ok');time.sleep(2)
 open_skin(103602)
 pointer('var w=UI.WndMgr.GetByTypeName("UIHeroInfo");var img=w.GetComponentInChildren<UnityEngine.Canvas>(true).GetComponentsInChildren<UnityEngine.UI.Image>(true).First(x=>x.gameObject.activeInHierarchy&&x.sprite!=null&&x.sprite.name=="Role_C_36_Skin02");var t=img.transform;while(t!=null&&t.GetComponent<TFW.EventTriggerListener>()==null)t=t.parent;if(t==null)throw new System.Exception("original skin card has no native click handler");var go=t.gameObject;','original skin card')
 assert state('original_selected')['selected']==103602;use();time.sleep(2);assert state('original_equipped')['dress']==103602;marker.mark('先穿回原皮','真实点卡片和现役使用按钮，服务端穿戴变为103602',verdict='ok');time.sleep(2)
 open_skin(103602)
 pointer('var w=UI.WndMgr.GetByTypeName("UIHeroInfo");var img=w.GetComponentInChildren<UnityEngine.Canvas>(true).GetComponentsInChildren<UnityEngine.UI.Image>(true).First(x=>x.gameObject.activeInHierarchy&&x.sprite!=null&&x.sprite.name=="Role_C_36_Skin03");var t=img.transform;while(t!=null&&t.GetComponent<TFW.EventTriggerListener>()==null)t=t.parent;if(t==null)throw new System.Exception("skin card has no native click handler");var go=t.gameObject;','blackgold skin card')
 time.sleep(2);selected=state('blackgold_card_selected');assert selected['selected']==103603 and selected['dress']==103602;print(a.screenshot('blackgold_card_selected'),flush=True);marker.mark('点选黑金卡片','真实Raycast命中皮肤卡；仅预览选中，尚未改变服务器穿戴',verdict='ok');time.sleep(2)
 use();time.sleep(3);s=state('blackgold_equipped');assert s['dress']==103603 and s['permanent'];marker.mark('点击使用穿上黑金','走HeroChangeDressReq/Ack，不以客户端字段写入替代',verdict='warn',issue='结束时核同次服务端回包');time.sleep(2)
 a.run('Network.ReconnectedManager.Instance.NeedAutoReconnect=false;Network.NetManager.Instance.Disconnect("ManualDressAcceptance");Cysharp.Threading.Tasks.UniTaskExtensions.Forget(Logic.GameApp.I.StartupAsync());return "native relogin";');time.sleep(6);a.wait_player();open_skin(103603);s=state('after_relogin');assert s['dress']==103603 and s['permanent'] and s['expiry']==-1;print(a.screenshot('after_relogin'),flush=True);marker.mark('真实重登后保留','仍为永久103603，换装列表显示黑金使用中',verdict='ok');time.sleep(3)
except Exception as e:
 failure=repr(e);a.save('failure.json',{'error':failure,'traceback':traceback.format_exc()});print(traceback.format_exc(),flush=True)
 if marker:marker.mark('本轮失败',str(e)[:160],verdict='bug')
finally:
 try:print(a.rec.stop(),flush=True)
 except Exception as e:print('stop error',e,flush=True)
 try:a.run('Network.ReconnectedManager.Instance.NeedAutoReconnect=true;return "restored reconnect";')
 except Exception:pass
 b.close()
 if marker:a.save('markers.json',marker.steps)
 with log.open('rb') as f:f.seek(offset);text=f.read().decode('utf-8','replace')
 lines=[x for x in text.splitlines() if 'HeroChangeDressReq' in x or 'HeroChangeDressAck' in x];(OUT/'同次服务端换装.log').write_text('\n'.join(lines)+'\n',encoding='utf-8')
 acks=[]
 for line in lines:
  if 'HeroChangeDressAck' in line and '{' in line:
   try:acks.append(json.loads(line[line.index('{'):]))
   except ValueError:pass
 verified=any(x.get('dressCfgID')==103602 and x.get('errCode',0)==0 for x in acks) and any(x.get('dressCfgID')==103603 and x.get('errCode',0)==0 for x in acks)
 if not verified:failure=failure or 'server ChangeDress Ack evidence incomplete'
if marker:
 print(a.rec.build(str(rawdir),str(raw)),flush=True)
 print(a.rr.compose(str(raw),marker.steps,str(video),title='哈妮黑金｜手动换装与重登',rules=['本地3080/30978；原皮→点选黑金卡→使用→服务端Ack','只走MCP真实UI命中；不改解锁/穿戴缓存','未改配置、未发道具、未触发购买']),flush=True)
result={'failure':failure,'server_acks':acks,'server_ack_verified':verified,'raw':str(raw),'review':str(video),'frames':str(rawdir),'capture_kind':'continuous','reviewed':False,'source_log':str(log),'source_log_offset':offset,'at':datetime.datetime.now().astimezone().isoformat()};a.save('result.json',result);print(json.dumps(result,ensure_ascii=False),flush=True)
if failure:raise SystemExit(1)
