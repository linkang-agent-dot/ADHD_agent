from pathlib import Path
import sys,time,json,datetime,subprocess,traceback
sys.path.insert(0,str(Path(__file__).parent));import acceptance_driver as a
import x3_gm
log=x3_gm.send_cmds(['!gm @30978 GMClearBuyGiftRecord 9901031','!gm @30978 GMOpenGiftNtf 9901031'],wait=5,port=26080);(a.OUT/'pointer_fixture_preparation.log').write_text(log,encoding='utf-8');assert log.count('errCode=0')==2,log
r0=subprocess.run
def limit(args,*p,**kw):
 if isinstance(args,list) and args[0]=='ffmpeg':args=args.copy();args[1:1]=['-filter_threads','1','-filter_complex_threads','1'];args[-1:-1]=['-threads','2']
 return r0(args,*p,**kw)
subprocess.run=limit
hits=[]
def click(kind,path):
 if kind=='pack':code='var c=UnityEngine.Object.FindObjectsOfType<UnityEngine.Canvas>().First(x=>x.name.StartsWith("UIBlackGoldSkinPack")&&x.name.Contains("Shown"));var go=c.transform.Find("'+path+'").gameObject;'
 else:code='var go=UI.WndMgr.GetByTypeName("'+kind+'").FindChild("'+path+'");'
 code+=r'''var rect=go.GetComponent<UnityEngine.RectTransform>();var canvas=go.GetComponentInParent<UnityEngine.Canvas>();var camera=canvas.worldCamera??canvas.rootCanvas.worldCamera;var pos=UnityEngine.RectTransformUtility.WorldToScreenPoint(camera,rect.TransformPoint(rect.rect.center));var ev=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current){position=pos,button=UnityEngine.EventSystems.PointerEventData.InputButton.Left,clickCount=1};var all=new System.Collections.Generic.List<UnityEngine.EventSystems.RaycastResult>();UnityEngine.EventSystems.EventSystem.current.RaycastAll(ev,all);if(all.Count==0)throw new System.Exception("No raycast hits at "+pos);var hit=all[0].gameObject;var within=hit==go||hit.transform.IsChildOf(go.transform);if(!within)return new {ok=false,target=go.name,top=hit.name,pos=pos.ToString(),hits=all.Take(6).Select(x=>x.gameObject.name).ToArray()};UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy<UnityEngine.EventSystems.IPointerDownHandler>(hit,ev,UnityEngine.EventSystems.ExecuteEvents.pointerDownHandler);UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy<UnityEngine.EventSystems.IPointerUpHandler>(hit,ev,UnityEngine.EventSystems.ExecuteEvents.pointerUpHandler);var handler=UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy<UnityEngine.EventSystems.IPointerClickHandler>(hit,ev,UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);return new {ok=handler!=null,target=go.name,top=hit.name,pos=pos.ToString(),hits=all.Take(6).Select(x=>x.gameObject.name).ToArray()};'''
 s=a.run(code);hits.append({'path':path,'result':s});a.save('real_pointer_hits.json',hits);assert s['ok'],json.dumps(s,ensure_ascii=False)
rawdir=Path(r'E:\X3BlackGoldAcceptance_20261031')/('pointer_'+datetime.datetime.now().strftime('%H%M%S'));raw=a.OUT/'黑金礼包_MCP实际命中_竖版.mp4';review=a.OUT/'黑金礼包_MCP实际命中验收.mp4';m=None;failure=None
try:
 a.run('UI.WndMgr.ClearPushes();UI.WndMgr.Hide("UIHeroInfo");UI.WndMgr.Hide("UIPackCommonPop");UI.WndMgr.Hide("UIBlackGoldSkinPack");UI.UIHelper.ShowPackCommon(9901031);return "native popup route";');time.sleep(3);assert 'rec started' in str(a.rec.start(str(rawdir),fps=30,width=540));m=a.rr.Marker();m.mark('MCP真实UI命中复验','先RaycastAll校验首命中位于目标内，再派发完整pointer事件；不操作系统鼠标',verdict='ok');time.sleep(2)
 click('pack','Root/VideoHitArea');time.sleep(2);assert a.run('return UI.WndMgr.GetByTypeName("UIHeroSkinPreview")?.IsActive??false;');m.mark('视频点击区命中','真实首命中与皮肤预览反馈一致',verdict='ok');click('UIHeroSkinPreview','Root/Btn/UIBtnUse');time.sleep(1);click('pack','Root/Return');time.sleep(1)
 s=a.snapshot('pointer_before_page');iid=s['activities'][-1];a.run('UI.UIHelper.OpenActivityPanel('+str(iid)+'L,false);return "festival entry";');time.sleep(3);click('pack','Root/BtnPreviewSkin');time.sleep(2);assert a.run('return UI.WndMgr.GetByTypeName("UIHeroSkinPreview")?.IsActive??false;');m.mark('页签预览按钮命中','按钮未被视频或共用底栏遮挡',verdict='ok');click('UIHeroSkinPreview','Root/Btn/UIBtnUse');time.sleep(1)
 click('pack','Root/Btn/UIBtnPurchase/UIBtnCurrency');time.sleep(6);s=a.snapshot('pointer_purchase');assert not s['available'] and s['skinPermanent'];m.mark('购买按钮命中并收到服务端结果','首命中属于购买控件，实际购买完成后售罄移除',verdict='ok');a.screenshot('pointer_purchase');time.sleep(2)
except Exception as e:
 failure=repr(e);a.save('pointer_failure.json',{'error':failure,'traceback':traceback.format_exc()});print(traceback.format_exc(),flush=True)
 if m:m.mark('命中复验发现问题',str(e)[:180],verdict='bug')
finally:
 print(a.rec.stop(),flush=True)
 if m:a.save('pointer_markers.json',m.steps)
print(a.rec.build(str(rawdir),str(raw)),flush=True)
if m:print(a.rr.compose(str(raw),m.steps,str(review),title='黑金礼包｜MCP实际命中与交互复验',rules=['本地测试包重开仅为验收；正式仍限购1','MCP RaycastAll首命中 → pointer事件 → 真实服务端反馈','不操作系统鼠标键盘，调试购买无真实扣款']),flush=True)
a.save('pointer_result.json',{'failure':failure,'raw':str(raw),'review':str(review),'frames':str(rawdir),'capture_kind':'continuous','reviewed':False})
if failure:raise SystemExit(1)
