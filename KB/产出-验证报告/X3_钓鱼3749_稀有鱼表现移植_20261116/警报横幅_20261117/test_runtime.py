"""Controlled preview callbacks exercise only UI; never send claim/purchase/GM requests."""
from pathlib import Path
import json,sys,time,traceback
from PIL import Image,ImageOps
sys.stdout.reconfigure(encoding='utf-8');r=Path(__file__).parent
lease=json.loads((r/'unity-lease.json').read_text(encoding='utf-8'));assert lease.get('granted') is True
assert lease.get('handoff_from')in ['linkang-fd','fd','leader']and lease.get('session')=='01a1e214-594f-78f0-896f-df9e2101104b'
assert Path(lease['handoff_evidence']).is_file()
sys.path.insert(0,'E:/X3FishingRulesImpl_20261116')
from runtime_common import b,cs,rec
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools')
import x3_review_rec as rr
out=r/('runtime-'+(sys.argv[1]if len(sys.argv)>1 else'v1'));out.mkdir(exist_ok=True);frames=out/'frames';assert not frames.exists()
recording=False;marker=None;error=None;results={};samples=[];original_language=None
rec.s.call=lambda code:(cs(code),None)
def open_main():
 if cs('var w=UI.WndMgr.Get<UI.UIActivityFishGame>();return w!=null&&w.IsActive;'):return
 cs('var t=Root(UI.WndMgr.Get<UI.UIMain>()).GetComponentsInChildren<UnityEngine.Transform>(true).Single(t=>t.name=="GroupActivity_178");Click(t.Find("Root").gameObject);return "native HUD click";')
 for _ in range(25):
  time.sleep(.2)
  if cs('var w=UI.WndMgr.Get<UI.UIActivityFishGame>();return w!=null&&w.IsActive;'):return
 raise RuntimeError('Native HUD did not open fishing')
def close_main():
 cs('Close("UIActivityFishGame");return "native close";');time.sleep(.5)
def inspect():
 return cs('''var w=UI.WndMgr.Get<UI.UIActivityFishGame>();var warning=F(w,"mRarityWarning")as UnityEngine.Component;var active=warning!=null&&(bool)F(warning,"mPlaying");var videoRoot=(UnityEngine.GameObject)F(w,"mVideoRoot");return new{now=(long)(UnityEngine.Time.realtimeSinceStartup*1000),fishing=(bool)F(w,"mFishing"),hook=(bool)F(w,"mHookEntryActive"),warning=active,hits=(int)F(w,"mHits"),reel=((UnityEngine.GameObject)F(w,"mContent2FishingBtn")).activeSelf,title=warning==null?null:warning.transform.Find("WarningTitle").GetComponent<TFW.UI.TFWText>().text,subtitle=warning==null?null:warning.transform.Find("WarningSubtitle").GetComponent<TFW.UI.TFWText>().text,raycast=warning==null?false:warning.GetComponent<UnityEngine.CanvasGroup>().blocksRaycasts,duration=warning==null?0f:(float)F(warning,"mDuration"),video=(string)F(w,"mCurrentVideoKey"),videoActive=Render.RVideoPlayer.IsEmbedVideoActive(videoRoot),videoTime=Render.RVideoPlayer.GetEmbedVideoTime(videoRoot)};''')
def preview(fish_id):
 code=('''var w=UI.WndMgr.Get<UI.UIActivityFishGame>();var cfg=GameCommon.Cfg.CActvFishingGameFish.I('''+str(fish_id)+''');if(cfg==null||cfg.FarmID!=21760002)throw new System.Exception("Wrong configured fish");var flags=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;w.GetType().GetMethod("OnPreview",flags).Invoke(w,new object[]{7708594843177713665L,'''+str(fish_id)+'''});var started=(long)(UnityEngine.Time.realtimeSinceStartup*1000);var warning=F(w,"mRarityWarning")as UnityEngine.Component;var playing=warning!=null&&(bool)F(warning,"mPlaying");var before=(int)F(w,"mHits");var after=before;if(playing){var hook=w.GetType().GetField("mHookEntryActive",flags);var required=w.GetType().GetField("mRequired",flags);var originalHook=hook.GetValue(w);var originalRequired=required.GetValue(w);try{hook.SetValue(w,false);required.SetValue(w,100);w.GetType().GetMethod("Hit",flags).Invoke(w,null);after=(int)F(w,"mHits");}finally{hook.SetValue(w,originalHook);required.SetValue(w,originalRequired);w.GetType().GetField("mHits",flags).SetValue(w,before);}}var look=w.GetType().GetMethod("ResolveFishingLook",flags).Invoke(w,new object[]{21760002});return new{unityTime=UnityEngine.Time.unscaledTime,realTime=UnityEngine.Time.realtimeSinceStartup,warningStarted=warning==null?0f:(float)F(warning,"mStartedAt"),fish=cfg.ID,quality=cfg.Quality,started,video=(string)F(w,"mCurrentVideoKey"),expectedReel=(string)F(look,"Item3"),warning=playing,hitsBefore=before,hitsAfterGuard=after,raycast=warning==null?false:warning.GetComponent<UnityEngine.CanvasGroup>().blocksRaycasts,title=warning==null?null:warning.transform.Find("WarningTitle").GetComponent<TFW.UI.TFWText>().text,subtitle=warning==null?null:warning.transform.Find("WarningSubtitle").GetComponent<TFW.UI.TFWText>().text};''')
 # Runtime preview events arrive in the player loop, not EditorApplication.update.
 body=code.replace('return new{unityTime=', 'var snapshot=new{unityTime=')
 body=body[:-1]+';System.AppDomain.CurrentDomain.SetData("codex_3749_preview",snapshot);'
 cs('System.AppDomain.CurrentDomain.SetData("codex_3749_preview",null);Cysharp.Threading.Tasks.UniTask.Void(async()=>{await Cysharp.Threading.Tasks.UniTask.Yield(Cysharp.Threading.Tasks.PlayerLoopTiming.Update);'+body+'});return "preview scheduled in player loop";')
 for _ in range(30):
  result=cs('return System.AppDomain.CurrentDomain.GetData("codex_3749_preview");')
  if result is not None:return result
  time.sleep(.05)
 raise RuntimeError('Player-loop preview did not execute')

try:
 ready=cs('return new{type=typeof(UI.UIActivityFishGame).Assembly.GetType("UI.FishingGameRarityWarning")!=null,mvid=typeof(UI.UIActivityFishGame).Assembly.ManifestModule.ModuleVersionId.ToString(),language=TFW.Localization.LocalizationMgr.CurrentLanguage};')
 assert ready['type'],'Candidate code not loaded';results['version']=ready;original_language=ready['language']
 results['geometry_bounds']=cs('''var type=typeof(UI.UIActivityFishGame).Assembly.GetType("UI.FishingGameRarityWarning");var go=new UnityEngine.GameObject("CodexRarityGeometryProbe",typeof(UnityEngine.RectTransform),typeof(UnityEngine.CanvasRenderer));try{var graphic=go.AddComponent(type);type.GetField("mQuality",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).SetValue(graphic,4);var method=type.GetMethod("OnPopulateMesh",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic,null,new[]{typeof(UnityEngine.UI.VertexHelper)},null);var rect=(UnityEngine.RectTransform)go.transform;var counts=new System.Collections.Generic.List<int>();var watch=System.Diagnostics.Stopwatch.StartNew();foreach(var size in new[]{new UnityEngine.Vector2(1080,0),new UnityEngine.Vector2(1080,.0001f),new UnityEngine.Vector2(720,130)}){rect.sizeDelta=size;using(var mesh=new UnityEngine.UI.VertexHelper()){method.Invoke(graphic,new object[]{mesh});counts.Add(mesh.currentVertCount);}}return new{counts,elapsedMs=watch.Elapsed.TotalMilliseconds};}finally{UnityEngine.Object.DestroyImmediate(go);}''')
 assert results['geometry_bounds']['counts'][0]==0 and results['geometry_bounds']['counts'][1]<=300 and 16<results['geometry_bounds']['counts'][2]<130,results['geometry_bounds']
 open_main()
 state=cs('''var w=UI.WndMgr.Get<UI.UIActivityFishGame>();var meta=F(w,"Meta");var method=meta.GetType().GetMethods().Single(m=>m.Name=="GetFishingGameData"&&m.GetParameters().Length==1);var data=method.Invoke(meta,new object[]{7708594843177713665L});var pending=F(data,"pendingPreview");return new{pending=(int)F(pending,"Count"),fishing=(bool)F(w,"mFishing")};''')
 assert state['pending']==0 and not state['fishing'],'Preserve unfinished real player fishing state'
 recording=True
 started=rec.start(str(frames),fps=30,width=720);print(started,flush=True);assert 'rec started'in str(started)
 marker=rr.Marker();time.sleep(.4)
 marker.mark('真实入口与范围','已从HUD进入；以下用受控预览回调验品质UI，不测试掉落/扣饵/发奖',verdict='warn',issue='未替代服务端掉落验证')
 for quality,fish_id in [(1,217700058),(2,217700046),(3,217700040),(4,217700034)]:
  if quality!=1:close_main();open_main();time.sleep(.3)
  start=preview(fish_id);assert start['quality']==quality,start;samples.append(dict(start,filename=f'q{quality}-bite-200ms.png'))
  marker.mark('品质'+str(quality)+'咬钩','配置鱼ID '+str(fish_id)+'；普通无警报，其余显示真实鱼图与品质警报',verdict='warn',issue='记录后核对帧与状态')
  state=start;results['q'+str(quality)+'_start']=state
  if quality>1:
   assert state['warning'] and not state['raycast'],state
   assert 'TXT_'not in state['title'] and 'TXT_'not in state['subtitle'],state
   assert state['hitsAfterGuard']==state['hitsBefore'],'Input changed progress while warning was active'
  else:assert not state['warning'],state
  deadline=time.monotonic()+12
  while time.monotonic()<deadline:
   time.sleep(.2);state=inspect()
   if not state['warning'] and not state['hook']:break
  assert not state['warning'] and not state['hook'] and state['reel'] and state['videoActive'] and state['video']==start['expectedReel'] and state['videoTime']>=0,state
  results['q'+str(quality)+'_ready']=state
  marker.mark('品质'+str(quality)+'开放收线','警报与咬钩视频已结束，原生收线盘显示',verdict='ok');time.sleep(.5)
 # 只走已有视频播放API及原生ReturnFromCatchAsync，不伪造奖励、不触发飞鱼或发奖。
 marker.mark('顺带验证压码率视频','独立播放!5701 EnterReel，再由收获末姿接原生ReturnIdle',verdict='warn',issue='需看片确认黑帧/跳帧')
 results['media_enter_start']=cs('''var w=UI.WndMgr.Get<UI.UIActivityFishGame>();var flags=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;var dom=System.AppDomain.CurrentDomain;dom.SetData("codex_3749_enter_end",false);dom.SetData("codex_3749_enter_failed",false);w.GetType().GetField("mFishing",flags).SetValue(w,false);w.GetType().GetField("mResultFlowActive",flags).SetValue(w,true);var refresh=w.GetType().GetMethod("RefreshMain",flags);refresh.Invoke(w,refresh.GetParameters().Select(p=>p.HasDefaultValue?p.DefaultValue:(object)0L).ToArray());System.Action<bool> ended=failed=>{dom.SetData("codex_3749_enter_end",true);dom.SetData("codex_3749_enter_failed",failed);};w.GetType().GetMethod("PlayFishingVideoClip",flags).Invoke(w,new object[]{"DK_FishingGame_AminaEnterReel20261113Video",false,ended,0f,null,true});return new{started=(long)(UnityEngine.Time.realtimeSinceStartup*1000),key=(string)F(w,"mCurrentVideoKey")};''')
 samples.append(dict(results['media_enter_start'],filename='enter-reel-200ms.png'))
 for _ in range(40):
  time.sleep(.2)
  if cs('return (bool)System.AppDomain.CurrentDomain.GetData("codex_3749_enter_end");'):break
 assert cs('return (bool)System.AppDomain.CurrentDomain.GetData("codex_3749_enter_end")&&!(bool)System.AppDomain.CurrentDomain.GetData("codex_3749_enter_failed");'),'Compressed EnterReel did not end normally'
 results['media_catch_start']=cs('''var w=UI.WndMgr.Get<UI.UIActivityFishGame>();var flags=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;var dom=System.AppDomain.CurrentDomain;dom.SetData("codex_3749_catch_end",false);dom.SetData("codex_3749_catch_failed",false);w.GetType().GetField("mFishing",flags).SetValue(w,false);w.GetType().GetField("mResultFlowActive",flags).SetValue(w,true);w.GetType().GetField("mCatchPoseHeld",flags).SetValue(w,true);System.Action<bool> ended=failed=>{dom.SetData("codex_3749_catch_end",true);dom.SetData("codex_3749_catch_failed",failed);};w.GetType().GetMethod("PlayFishingVideoClip",flags).Invoke(w,new object[]{"DK_FishingGame_AminaCatchHold20261113Video",false,ended,0f,null,true});return new{started=(long)(UnityEngine.Time.realtimeSinceStartup*1000),key=(string)F(w,"mCurrentVideoKey")};''')
 for _ in range(40):
  time.sleep(.2)
  if cs('return (bool)System.AppDomain.CurrentDomain.GetData("codex_3749_catch_end");'):break
 assert cs('return (bool)System.AppDomain.CurrentDomain.GetData("codex_3749_catch_end")&&!(bool)System.AppDomain.CurrentDomain.GetData("codex_3749_catch_failed");'),'Catch-pose video did not end normally'
 results['return_start']=cs('''var w=UI.WndMgr.Get<UI.UIActivityFishGame>();var token=((System.Threading.CancellationTokenSource)F(w,"mLifetime")).Token;w.GetType().GetMethod("ReturnFromCatchAsync",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).Invoke(w,new object[]{token});return new{started=(long)(UnityEngine.Time.realtimeSinceStartup*1000),key=(string)F(w,"mCurrentVideoKey")};''')
 assert results['return_start']['key']=='DK_FishingGame_AminaReturnIdle20261113Video'
 samples.append(dict(results['return_start'],filename='return-idle-200ms.png'))
 for _ in range(40):
  time.sleep(.2)
  if cs('return !(bool)F(UI.WndMgr.Get<UI.UIActivityFishGame>(),"mReturningFromCatch");'):break
 results['return_ready']=cs('''var w=UI.WndMgr.Get<UI.UIActivityFishGame>();var look=w.GetType().GetMethod("ResolveFishingLook",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).Invoke(w,new object[]{21760002});return new{returning=(bool)F(w,"mReturningFromCatch"),key=(string)F(w,"mCurrentVideoKey"),expectedIdle=(string)F(look,"Item1")};''')
 assert not results['return_ready']['returning'] and results['return_ready']['key']==results['return_ready']['expectedIdle']
 cs('foreach(var key in new[]{"codex_3749_enter_end","codex_3749_enter_failed","codex_3749_catch_end","codex_3749_catch_failed"})System.AppDomain.CurrentDomain.SetData(key,null);return "media probe cleanup";')
 marker.mark('收杆返回待机','原生ReturnIdle已完成并回到Idle，最终黑帧/跳帧结论需自看片',verdict='warn',issue='待录像复核');time.sleep(.5)
 # 长语言只增加同一横幅的显示回归，不改服务端玩家状态。
 close_main();cs('TFW.Localization.LocalizationMgr.CurrentLanguage="de";return "de";');open_main();time.sleep(.3)
 start=preview(217700034);samples.append(dict(start,filename='de-q4-bite-200ms.png'));results['de']=start;assert results['de']['warning'] and 'TXT_'not in results['de']['title'];time.sleep(.25)
 marker.mark('长语言与中断清理','德语标题/副句；警报中关闭，再走HUD重开',verdict='warn',issue='文字边界需看录屏帧')
 close_main();open_main();assert not inspect()['warning'];results['reopen_clear']=True;time.sleep(.5)
except Exception:
 error=traceback.format_exc();print(error,flush=True)
finally:
 if original_language is not None:
  try:cs('TFW.Localization.LocalizationMgr.CurrentLanguage='+json.dumps(original_language)+';return "language restored";')
  except Exception as e:print('Locale restore:',e)
 if recording:
  try:print(rec.stop(),flush=True)
  except Exception as e:print('Recorder stop:',e)
 b.close()
 if marker is not None:(out/'marker-steps.json').write_text(json.dumps(marker.steps,ensure_ascii=False,indent=2),encoding='utf-8')
 (out/'runtime.json').write_text(json.dumps({'results':results,'samples':samples,'error':error,'trigger':'controlled configured preview callbacks in live Unity; no GM/purchase/claim/network reward mutation'},ensure_ascii=False,indent=2),encoding='utf-8')
if recording and marker is not None:
 files=sorted(frames.glob('f_*.jpg'));assert len(files)>2
 for sample in samples:
  target=sample['started']+200;nearest=min(files,key=lambda p:abs(int(p.stem[2:])-target))
  sample['actual_offset_ms']=int(nearest.stem[2:])-sample['started']
  with Image.open(nearest)as im:ImageOps.flip(im).save(out/sample['filename'])
 print(rec.build(str(frames),str(out/'raw.mp4')),flush=True)
 print(rr.compose(str(out/'raw.mp4'),marker.steps,str(out/'品质警报_实机.mp4'),title='钓鱼3749 · 品质触发与警报横幅',rules=['仅品质触发与横幅；不新增天气、暗角、运镜或飞鱼','受控触发真实预览回调；不验证掉落、消费及发奖','源版本与配置鱼ID见runtime.json']),flush=True)
if error:raise RuntimeError('Runtime acceptance failed; see runtime.json')
