from pathlib import Path
import sys,time,json,datetime,subprocess,traceback
sys.path.insert(0,str(Path(__file__).parent))
import acceptance_driver as a
orig_run=subprocess.run
def limited(args,*pos,**kw):
 if isinstance(args,list) and str(args[0]).lower()=='ffmpeg':
  args=args.copy();args[1:1]=['-filter_threads','1','-filter_complex_threads','1'];args[-1:-1]=['-threads','2']
 return orig_run(args,*pos,**kw)
subprocess.run=limited

def relog():
 a.run('Network.ReconnectedManager.Instance.NeedAutoReconnect=false;Network.NetManager.Instance.Disconnect("BlackGoldAcceptanceRelogin");Cysharp.Threading.Tasks.UniTaskExtensions.Forget(Logic.GameApp.I.StartupAsync());return "native relogin requested";')
 time.sleep(5);s=a.wait_player();assert s['player']==30978;s=a.snapshot('supplement_login_'+str(time.time_ns()));return s

rawdir=Path(r'E:\X3BlackGoldAcceptance_20261031')/('supplement_'+datetime.datetime.now().strftime('%H%M%S'));assert not rawdir.exists();raw=a.OUT/'黑金礼包_多语言与重登_竖版_v2.mp4';video=a.OUT/'黑金礼包_多语言与重登验收_v2.mp4';marker=None;failure=None
try:
 assert 'rec started' in str(a.rec.start(str(rawdir),fps=30,width=540));marker=a.rr.Marker();marker.mark('真实重登核对首次购买','通过游戏既有断线/Startup重登；不重置皮肤和鉴赏证',verdict='warn',issue='等待服务端重新下发')
 before=a.snapshot('supplement_before_relogin');after=relog();assert after['skinPermanent'] and after['dress']==103603 and not after['available'] and after['passEnd']==before['passEnd'];a.screenshot('relogin_persisted');marker.mark('重登后购买结果保留','皮肤永久、黑金穿戴、鉴赏证到期时间保留；售罄礼包不再下发',verdict='ok');time.sleep(3)
 marker.mark('准备已持证测试场景','GM仅重置本地测试包9901031的已购记录，验证已持证再次开通不叠加',verdict='warn',issue='此重置只为测试；正式包仍限购1次');a.gm('!gm @30978 GMClearBuyGiftRecord 9901031');s=relog();assert s['purchased']==0 and s['available'] and s['passEnd']==before['passEnd'];assert s['activities'];iid=s['activities'][-1]
 for lang,label in [('de','德语'),('ru','俄语')]:
  a.run('TFW.Localization.LocalizationMgr.CurrentLanguage="'+lang+'";typeof(UI.UISettingLanguage).GetMethod("CheckCurSelectLanguage",System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Static).Invoke(null,null);UI.UIHelper.OpenActivityPanel('+str(iid)+'L,false);return "native settings text refresh and activity entry";');time.sleep(5)
  texts=a.run('var c=UnityEngine.Object.FindObjectsOfType<UnityEngine.Canvas>().First(x=>x.name.StartsWith("UIBlackGoldSkinPack")&&x.name.Contains("Shown"));return c.GetComponentsInChildren<TFW.UI.TFWText>(true).Where(x=>x.gameObject.activeInHierarchy&&!string.IsNullOrEmpty(x.LanguageKey)).Select(x=>new {key=x.LanguageKey,text=x.text}).ToArray();');a.save('supplement_'+lang+'_texts.json',texts);a.screenshot('supplement_'+lang);assert any(x['key']=='TXT_BlackGoldSkinPack_Extras' and x['text']!='额外加赠' for x in texts);marker.mark(label+'完整文本刷新','调用原设置页的CheckCurSelectLanguage，标题/染色/加赠/预览均使用目标语言',verdict='warn',issue='以补充成片复看边界为准');time.sleep(4)
 a.run('TFW.Localization.LocalizationMgr.CurrentLanguage="cn";typeof(UI.UISettingLanguage).GetMethod("CheckCurSelectLanguage",System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Static).Invoke(null,null);return "Chinese restored with native refresh";');time.sleep(2)
 before2=a.snapshot('supplement_before_second_purchase');marker.mark('已持鉴赏证再次开通测试','本地重置次数后点击同一购买控件；检查21天重新计时',verdict='warn',issue='调试购买无扣款，不代表正式包可重复买');a.click('pack','Root/Btn/UIBtnPurchase/UIBtnCurrency');time.sleep(6);after2=a.snapshot('supplement_after_second_purchase');delta=after2['passEnd']-after2['now'];assert 20.99*86400000<delta<21.01*86400000;assert after2['passEnd']<before2['passEnd']+86400000;assert not after2['available'];marker.mark('权益仍为21天，不叠成42天','服务端到期时间符合购买时刻+21天，售罄再次移除',verdict='ok');a.screenshot('supplement_second_purchase');time.sleep(3)
 a.run('UI.WndMgr.Hide("UIItemReceive");UI.WndMgr.Hide("UIGetHeroShow");UI.UIHelper.OpenActivityPanel('+str(iid)+'L,false);return "re-enter sold-out festival";');time.sleep(4);a.screenshot('supplement_sold_out');a.snapshot('supplement_sold_out');marker.mark('售罄后只保留其他节日页签','已用真实重登清掉首次GM删除留下的旧活动缓存',verdict='ok');time.sleep(4)
except Exception as e:
 failure=str(e);a.save('supplement_failure.json',{'error':failure,'traceback':traceback.format_exc()});print(traceback.format_exc(),flush=True)
 if marker:marker.mark('本轮发现问题',str(e)[:180],verdict='bug',issue='保留失败证据，不作通过')
finally:
 print(a.rec.stop(),flush=True)
 if marker:a.save('supplement_markers.json',marker.steps)
print(a.rec.build(str(rawdir),str(raw),fps=30),flush=True)
print(a.rr.compose(str(raw),marker.steps,str(video),title='黑金礼包｜重登、多语言与已持证复验',rules=['本地3080/30978，GM重置仅为已持证场景准备','走原设置页文本刷新和既有重登流程','Editor调试购买，无真实扣款；正式数值与DLC未投放']),flush=True)
a.save('supplement_result.json',{'raw':str(raw),'review':str(video),'frames':str(rawdir),'failure':failure,'capture_kind':'continuous','reviewed':False})
if failure:raise SystemExit(1)
