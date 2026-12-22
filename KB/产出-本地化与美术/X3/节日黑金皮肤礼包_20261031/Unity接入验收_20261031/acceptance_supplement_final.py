from pathlib import Path
import sys,time,datetime,subprocess,traceback
sys.path.insert(0,str(Path(__file__).parent));import acceptance_driver as a
run0=subprocess.run
def limited(args,*pos,**kw):
 if isinstance(args,list) and str(args[0]).lower()=='ffmpeg':args=args.copy();args[1:1]=['-filter_threads','1','-filter_complex_threads','1'];args[-1:-1]=['-threads','2']
 return run0(args,*pos,**kw)
subprocess.run=limited
rawdir=Path(r'E:\X3BlackGoldAcceptance_20261031')/('longtext_'+datetime.datetime.now().strftime('%H%M%S'));raw=a.OUT/'黑金礼包_补充验收_竖版_FINAL.mp4';video=a.OUT/'黑金礼包_补充验收_FINAL.mp4';m=None;failure=None
try:
 before=a.snapshot('final_supplement_before');assert before['available'] and before['skinPermanent'] and before['passEnd']>before['now'];iid=before['activities'][-1]
 assert 'rec started' in str(a.rec.start(str(rawdir),fps=30,width=540));m=a.rr.Marker();m.mark('本地已持证场景','仅测试包已由GM重开；正式包仍限购一次，皮肤与鉴赏证此前已持有',verdict='warn',issue='重开为测试准备，无真实扣款')
 a.run('UI.WndMgr.ClearPushes();UI.WndMgr.Hide("UIPackCommonPop");UI.WndMgr.Hide("UIBlackGoldSkinPack");return "close fixture popup";')
 for lang,label in [('de','德语'),('ru','俄语')]:
  a.run('TFW.Localization.LocalizationMgr.CurrentLanguage="'+lang+'";typeof(UI.UISettingLanguage).GetMethod("CheckCurSelectLanguage",System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Static).Invoke(null,null);UI.UIHelper.OpenActivityPanel('+str(iid)+'L,false);return "native settings refresh and same activity entry";');time.sleep(5)
  texts=a.run('var c=UnityEngine.Object.FindObjectsOfType<UnityEngine.Canvas>().First(x=>x.name.StartsWith("UIBlackGoldSkinPack")&&x.name.Contains("Shown"));return c.GetComponentsInChildren<TFW.UI.TFWText>(true).Where(x=>x.gameObject.activeInHierarchy&&!string.IsNullOrEmpty(x.LanguageKey)).Select(x=>new {key=x.LanguageKey,text=x.text}).ToArray();');a.save('final_'+lang+'_texts.json',texts);a.screenshot('final_longtext_'+lang);assert any(x['key']=='TXT_BlackGoldSkinPack_Extras' and x['text']!='额外加赠' for x in texts);m.mark(label+'完整本地化','使用原设置页的刷新方法，核对标题/染色/加赠/预览的目标语文字',verdict='warn',issue='成片复看字宽后判定');time.sleep(4)
 a.run('TFW.Localization.LocalizationMgr.CurrentLanguage="cn";typeof(UI.UISettingLanguage).GetMethod("CheckCurSelectLanguage",System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Static).Invoke(null,null);return "Chinese restored";');time.sleep(2);before2=a.snapshot('final_before_held_pass_purchase');m.mark('已持证重新开通','点击现役购买控件，验证重新计时21天而非叠加42天',verdict='warn',issue='Editor调试购买');a.click('pack','Root/Btn/UIBtnPurchase/UIBtnCurrency');time.sleep(7);after=a.snapshot('final_after_held_pass_purchase');delta=after['passEnd']-after['now'];assert 20.99*86400000<delta<21.01*86400000;assert after['passEnd']<before2['passEnd']+86400000;assert not after['available'];m.mark('权益仍是21天','服务端新到期时间符合购买时刻+21天，未叠加原剩余天数',verdict='ok');a.screenshot('final_held_pass_result');time.sleep(3)
 m.mark('通过既有流程重新登录','断开当前本地游戏会话并执行GameApp.StartupAsync；不重置皮肤或权益',verdict='warn',issue='等待重新下发持久化结果');a.run('Network.ReconnectedManager.Instance.NeedAutoReconnect=false;Network.NetManager.Instance.Disconnect("BlackGoldAcceptanceRelogin");Cysharp.Threading.Tasks.UniTaskExtensions.Forget(Logic.GameApp.I.StartupAsync());return "native relogin requested";');time.sleep(5);a.wait_player();s=a.snapshot('final_persistence');assert s['uid']==30978 and s['skinPermanent'] and s['dress']==103603 and not s['available'] and s['passEnd']==after['passEnd'];m.mark('重登后保持永久皮肤与权益','黑金穿戴/皮肤永久解锁/权益到期时间均保留，售罄包不再可买',verdict='ok');time.sleep(2)
 a.run('UI.WndMgr.ClearPushes();UI.WndMgr.Hide("UIPackCommonPop");UI.WndMgr.Hide("UIItemReceive");UI.WndMgr.Hide("UIGetHeroShow");UI.UIHelper.OpenActivityPanel('+str(s['activities'][-1])+'L,false);return "festival after sold out";');time.sleep(4);a.screenshot('final_sold_out_reentry');m.mark('售罄后回到其他活动','当前仅一份测试活动；黑金礼包页签已移除，无空白页',verdict='ok');time.sleep(4)
except Exception as e:
 failure=repr(e);a.save('final_supplement_failure.json',{'error':failure,'traceback':traceback.format_exc()});print(traceback.format_exc(),flush=True)
 if m:m.mark('本轮发现问题',str(e)[:180],verdict='bug',issue='保留失败证据，不作通过')
finally:
 print(a.rec.stop(),flush=True)
 if m:a.save('final_supplement_markers.json',m.steps)
print(a.rec.build(str(rawdir),str(raw),fps=30),flush=True)
if m:print(a.rr.compose(str(raw),m.steps,str(video),title='黑金礼包｜多语言、已持证与重登复验',rules=['本地3080/30978；GM重开仅用于已持证测试','原设置页刷新 + 原登录流程，无改客户端领奖缓存','Editor调试购买无扣款；正式赠品数值/商店支付/DLC未验']),flush=True)
a.save('final_supplement_result.json',{'raw':str(raw),'review':str(video),'frames':str(rawdir),'failure':failure,'capture_kind':'continuous','reviewed':False})
if failure:raise SystemExit(1)
