from pathlib import Path
import sys,time,json,datetime,hashlib,subprocess
ROOT=Path(__file__).parent
sys.path.insert(0,str(ROOT));from bg_bridge_queue import call
TOOLS=Path(r'C:\ADHD_agent\KB\方法论\tools');sys.path.insert(0,str(TOOLS))
import x3_game_rec as rec,x3_review_rec as rr,x3_actv_shot as shot
shot.call=call
ACT=7702736938073063424
PACK=9901031
OUT=ROOT/'实机证据';OUT.mkdir(exist_ok=True)
def run(code):
 r,_=call(code);return r
def save(name,obj):
 (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
def wait_player():
 deadline=time.monotonic()+210
 while time.monotonic()<deadline:
  try:
   s=run('return new { player=Logic.G.PlayerID, compiling=UnityEditor.EditorApplication.isCompiling, playing=UnityEditor.EditorApplication.isPlaying };')
   if s['player']>0 and not s['compiling']:return s
  except Exception as e: print('waiting bridge/login:',str(e)[:100],flush=True)
  time.sleep(5)
 raise TimeoutError('Unity login did not become ready')
def screenshot(name):
 path=str(OUT/(name+'.jpg'))
 code=r'''var gt=System.Type.GetType("UnityEditor.GameView,UnityEditor");var gv=UnityEngine.Resources.FindObjectsOfTypeAll(gt).First();var src=gt.GetField("m_RenderTexture",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).GetValue(gv) as UnityEngine.RenderTexture;var rt=UnityEngine.RenderTexture.GetTemporary(src.width,src.height);UnityEngine.Graphics.Blit(src,rt,new UnityEngine.Vector2(1,-1),new UnityEngine.Vector2(0,1));var prev=UnityEngine.RenderTexture.active;UnityEngine.RenderTexture.active=rt;var t=new UnityEngine.Texture2D(rt.width,rt.height,UnityEngine.TextureFormat.RGB24,false);t.ReadPixels(new UnityEngine.Rect(0,0,rt.width,rt.height),0,0);t.Apply();System.IO.File.WriteAllBytes(@"PATH",t.EncodeToJPG(90));UnityEngine.RenderTexture.active=prev;UnityEngine.RenderTexture.ReleaseTemporary(rt);UnityEngine.Object.DestroyImmediate(t);return "captured GameView";'''.replace('PATH',path)
 run(code);return path
def snapshot(name):
 code=r'''var g=Logic.G.Player.GetMeta<Logic.GiftMeta>();var h=Logic.G.Player.GetMeta<Logic.HeroMeta>();var a=Logic.G.Player.GetMeta<Logic.ActivityMeta>();var p=Logic.G.Player.GetMeta<Play.PrivilegeMeta>();return new {uid=Logic.G.PlayerID,now=GameCommon.GameTime.Time,purchaseMode=Logic.G.Player.GetMeta<Logic.PayMeta>().PurchaseMode,gift=g.GetGiftInfoByCfgId(9901031),purchased=g.GetGiftPurchaseNum(9901031),skinPermanent=h.IsHaveSkin(103603),skinExpiry=h.GetSkinExpireTime(103603),dress=h.GetHeroWithCfgID(1036)?.DressID??0,passEnd=p.GetPrivilegeEndTime(120),available=UI.UIActvBlackGoldSkinPack.IsOfferAvailable(GameCommon.Cfg.CActvOnline.I(9901032)),activities=a.EnumerateActivityInfos().Where(x=>a.GetActivityCfgID(x.activityId)==9901032).Select(x=>x.activityId).ToArray(),windows=UnityEngine.Object.FindObjectsOfType<UnityEngine.Canvas>().Where(x=>x.name.StartsWith("UI")&&x.name.Contains("Shown")).Select(x=>x.name).ToArray(),media=UnityEngine.Object.FindObjectsOfType<RenderHeads.Media.AVProVideo.MediaPlayer>().Where(x=>x.gameObject.activeInHierarchy&&x.MediaPath.Path.Contains("BlackGoldSkinPack")).Select(x=>new{path=x.MediaPath.Path,time=x.Control.GetCurrentTime(),duration=x.Info.GetDuration(),playing=x.Control.IsPlaying(),loop=x.Control.IsLooping()}).ToArray()};'''
 s=run(code);save(name+'.json',s);return s
def click(kind,path):
 if kind=='pack':
  code='var c=UnityEngine.Object.FindObjectsOfType<UnityEngine.Canvas>().First(x=>x.name.StartsWith("UIBlackGoldSkinPack")&&x.name.Contains("Shown"));var go=c.transform.Find("'+path+'").gameObject;'
 else:
  code='var go=UI.WndMgr.GetByTypeName("'+kind+'").FindChild("'+path+'");'
 code+='return UnityEngine.EventSystems.ExecuteEvents.Execute<UnityEngine.EventSystems.IPointerClickHandler>(go,new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current),UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);'
 assert run(code) is True,'no pointer click handler: '+kind+'/'+path

def preflight():
 print(wait_player(),flush=True)
 run('UI.WndMgr.ClearPushes();UI.WndMgr.Hide("UIHeroSkinPreview");UI.WndMgr.Hide("UIPackCommonPop");UI.WndMgr.Hide("UIActvMainPanel");UI.WndMgr.Hide("UIBlackGoldSkinPack");return Logic.G.Player.GetMeta<Logic.PayMeta>().PurchaseMode;')
 run('UI.UIHelper.ShowPackCommon(9901031);return "popup native route";');time.sleep(4)
 print(screenshot('popup_final_preflight'),flush=True);snapshot('popup_final_preflight')
 click('pack','Root/VideoHitArea');time.sleep(3);print(screenshot('preview_final_preflight'),flush=True)
 click('UIHeroSkinPreview','Root/Btn/UIBtnUse');time.sleep(1)
 click('pack','Root/Return');time.sleep(1)
 run('UI.UIHelper.OpenActivityPanel(7702736938073063424L,false);return "activity native route";');time.sleep(4)
 print(screenshot('tab_final_preflight'),flush=True);s=snapshot('tab_final_preflight');assert s['available'] and s['purchaseMode']==1
 print(json.dumps(s,ensure_ascii=False),flush=True)

if __name__=='__main__':preflight()
# Only this fixture activity on local3080 is reset. No production config or payment is used.
def gm(command,center=False):
 import x3_gm
 result=x3_gm.send_cmds([command],wait=6,port=23065 if center else 26080)
 with (OUT/'server_gm_evidence.log').open('a',encoding='utf-8') as f:f.write(datetime.datetime.now().astimezone().isoformat()+result+'\n')
 print(result,flush=True)
 if 'errCode=0' not in result:raise RuntimeError('GM did not acknowledge: '+command)
 return result

def record_flow():
 wait_player();before=snapshot('before_reset')
 for iid in before['activities']:gm('!gm GMForceRemoveServerActivity '+str(iid))
 run('UI.WndMgr.ClearPushes();UI.WndMgr.Hide("UIActvMainPanel");UI.WndMgr.Hide("UIBlackGoldSkinPack");UI.WndMgr.Hide("UIHeroSkinPreview");UI.WndMgr.Hide("UIPackCommonPop");return "returned Home via existing window manager";')
 time.sleep(3)
 capture=Path(r'E:\X3BlackGoldAcceptance_20261031')/('continuous_'+datetime.datetime.now().strftime('%H%M%S'));assert not capture.exists()
 raw=OUT/'黑金礼包_连续实机_竖版.mp4';review=OUT/'黑金礼包_录屏验收.mp4'
 marker=None
 try:
  assert 'rec started' in str(rec.start(str(capture),fps=30,width=540))
  marker=rr.Marker();marker.mark('本地测试环境','3080服 / 30978；赠品×1仅为链路测试，正式数值未定',verdict='warn',issue='不代表正式投放或真实扣款')
  gm('!gm GMDeployAsArkByCfgId 9901032 10080 3080',center=True);time.sleep(4)
  active=run('return UI.WndMgr.GetByTypeName("UIBlackGoldSkinPack")?.IsActive??false;')
  if active:marker.mark('活动自动弹出礼包','服务端新开同一7天直购位后自动展示',verdict='ok')
  else:
   marker.mark('打开直购礼包','按现役主城礼包入口路由；本次重开未重复自动弹',verdict='warn',issue='首次自动弹出需另核；不伪装人工路由为自动弹出')
   run('UI.UIHelper.ShowPackCommon(9901031);return "native pack entry";');time.sleep(3)
  snapshot('record_popup_begin');screenshot('popup_recorded')
  marker.mark('换装与舞蹈','读取本地MP4播放；9:16保持比例、静音、只播一次',verdict='warn',issue='等待播完验证末帧')
  time.sleep(32);end=snapshot('record_video_finished');screenshot('popup_video_end')
  assert end['media'] and all(not x['playing'] and not x['loop'] and x['time']>=x['duration']-.2 for x in end['media'])
  marker.mark('播完停在黑金末帧','已读取播放器时间/时长及非循环状态',verdict='ok');time.sleep(3)
  click('pack','Root/VideoHitArea');time.sleep(3)
  assert run('return UI.WndMgr.GetByTypeName("UIHeroSkinPreview")?.IsActive??false;')
  screenshot('skin_preview_recorded');marker.mark('点视频打开现役皮肤预览','ShowHeroSkinPreview → UIHeroSkinPreview；使用新黑金立绘和原皮属性',verdict='ok');time.sleep(4)
  click('UIHeroSkinPreview','Root/Btn/UIBtnUse');time.sleep(2)
  click('pack','Root/Return');time.sleep(2)
  current=snapshot('record_after_close');assert current['activities'];iid=current['activities'][0]
  run('UI.UIHelper.OpenActivityPanel('+str(iid)+'L,false);return "open from BF activity entry";');time.sleep(5)
  screenshot('tab_recorded');marker.mark('关闭后从黑五页签找回','同一个活动绑定礼包；标题、倒计时、加赠图标和购买按钮均可见',verdict='ok');time.sleep(9)
  click('pack','Root/BtnPreviewSkin');time.sleep(3);assert run('return UI.WndMgr.GetByTypeName("UIHeroSkinPreview")?.IsActive??false;');click('UIHeroSkinPreview','Root/Btn/UIBtnUse');time.sleep(2)
  marker.mark('页签预览并返回','复用相同预览逻辑，返回原页签',verdict='ok')
  for lang,name in [('de','德语'),('ru','俄语')]:
   run('TFW.Localization.LocalizationMgr.CurrentLanguage="'+lang+'";return TFW.Localization.LocalizationMgr.Get("TXT_HeroSkin_Name_103603");');time.sleep(3);screenshot('tab_'+lang+'_recorded');marker.mark(name+'长文本','真实切换语言检查布局与图标边界',verdict='warn',issue='需成片复看文字边界');time.sleep(2)
  run('TFW.Localization.LocalizationMgr.CurrentLanguage="cn";return "Chinese restored";');time.sleep(2)
  beforebuy=snapshot('before_purchase');assert beforebuy['available'] and beforebuy['purchaseMode']==1
  marker.mark('Editor调试购买一次','点击现役购买控件，走BuyGiftReq与服务端发奖；不会真实扣款',verdict='warn',issue='不是商店真实支付验收')
  click('pack','Root/Btn/UIBtnPurchase/UIBtnCurrency');time.sleep(7)
  after=snapshot('after_purchase');screenshot('after_purchase_recorded')
  assert after['skinPermanent'] and after['skinExpiry']==-1,'skin was not permanently unlocked'
  assert after['passEnd']>after['now']+20*86400000,'Privilege120 was not opened for21days'
  assert not after['available'],'sold-out offer remains available'
  marker.mark('服务端发奖与售罄刷新','永久皮肤已解锁，权益120已开通；售罄页签不再可用',verdict='ok');time.sleep(4)
  run('UI.WndMgr.Hide("UIGetHeroShow");UI.WndMgr.Hide("UIEndow");UI.UIHelper.OpenActivityPanel('+str(iid)+'L,false);return "normal re-entry after sold out";');time.sleep(4)
  screenshot('sold_out_reentry_recorded');snapshot('sold_out_reentry')
  marker.mark('购买后重新进入黑五','检查售罄页移除与其他页签回退；完整成片再复看',verdict='warn',issue='正式数量、累充白名单、DLC与商店支付仍未验');time.sleep(5)
 finally:
  print(rec.stop(),flush=True)
  if marker:save('recording_markers.json',marker.steps)
 print(rec.build(str(capture),str(raw),fps=30),flush=True)
 assert marker and marker.steps
 print(rr.compose(str(raw),marker.steps,str(review),title='黑金皮肤礼包｜本地连续实机验收',rules=['本地3080/30978，测试包9901031，正式赠品数值未定','左侧为真实Game连续采集，MCP操作；非截图拼片','Editor调试购买，无真实扣款；正式支付、DLC另验']),flush=True)
 save('recording_result.json',{'raw':str(raw),'review':str(review),'frames':str(capture),'capture_kind':'continuous','visually_reviewed':False,'at':datetime.datetime.now().astimezone().isoformat()})
