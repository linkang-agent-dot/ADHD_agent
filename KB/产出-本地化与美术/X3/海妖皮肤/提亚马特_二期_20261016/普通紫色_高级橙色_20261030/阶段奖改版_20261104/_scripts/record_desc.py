"""用户 11-04「说明文本可以干掉，太遮挡了」：阶段页展示模式隐藏 txt_desc 的实机验证片（30978/本地3080，只读，不加分不领奖）。"""
from pathlib import Path
import sys, json, time, datetime, traceback
sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
import x3_actv_shot as shot, x3_game_rec as rec, x3_review_rec as rr
ROOT = Path(r'D:\X3SirenStageV2_20261104'); RUN = ROOT / ('desc_' + datetime.datetime.now().strftime('%H%M%S')); RUN.mkdir()
OUT = Path(r'C:\ADHD_agent\KB\产出-本地化与美术\X3\海妖皮肤\提亚马特_二期_20261016\普通紫色_高级橙色_20261030\阶段奖改版_20261104')
STAGE = 7702295024593010688
PAGE = 'var r=System.Array.Find(UnityEngine.Object.FindObjectsOfType<UnityEngine.Transform>(),t=>t.name.StartsWith("UIActvScoreTemplate [state: Shown"));if(r==null)throw new System.Exception("no visible score page");'
def call(c):
    v, raw = shot.call(c)
    if v is None and '"success":false' in raw.replace(' ', ''): raise RuntimeError(raw[:400])
    return v
def save(n, d): (RUN / (n + '.json')).write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding='utf-8')
marker = None; started = False; failure = None
try:
    print(call('var f=typeof(TFW.DisplayKeyExtension).GetField("sDisplayKeyAsset",System.Reflection.BindingFlags.Static|System.Reflection.BindingFlags.NonPublic);TFW.DisplayKeyExtension.HasDisplayKeyAsset("DK_x");var d=(System.Collections.Generic.Dictionary<string,TFW.H1DisplayPath>)f.GetValue(null);const string k="DK_video_siren_gold_tiamat_coronation_idle_v5";if(!d.ContainsKey(k))d[k]=new TFW.H1DisplayPath{key=k,objPath="Assets/Res/Video/VideoRes/video_siren_gold_tiamat_coronation_idle_v5.mp4"};TFW.DisplayKeyExtension.MarkDisplayKeyAsValid(k);return TFW.DisplayKeyExtension.HasDisplayKeyAsset(k);'), flush=True)
    call(f'UI.WndMgr.ClearPushes();UI.WndMgr.Hide("UIPackCommonPop");UI.WndMgr.Hide("UINpcDialogue");UI.UIHelper.OpenActivityPanel({STAGE}L,false);return 1;'); time.sleep(4)
    st = call(PAGE + 'return new{desc=r.Find("Root/Animation/Top/txt_desc").gameObject.activeSelf,title=r.Find("Root/Animation/Top/txt_title").gameObject.activeSelf,time=r.Find("Root/Animation/Top/Time").gameObject.activeSelf,info=r.Find("Root/Animation/Top/btn_info").gameObject.activeSelf,video=r.Find("Root/ShowcaseVideoRoot").gameObject.activeSelf};')
    save('state', st); print(st, flush=True); assert st['desc'] is False and st['video'] is True, st
    assert 'rec started' in str(rec.start(str(RUN / 'frames'), fps=24, width=720)); started = True
    marker = rr.Marker()
    marker.mark('阶段页顶部：说明文本已去掉', '展示模式下 txt_desc 关闭；标题、倒计时、规则按钮保留，视频不再被文字遮挡。', verdict='ok'); time.sleep(6)
    shot.shot(str(RUN / 'top.png'))
    marker.mark('规则按钮仍可看说明', '点右上角「!」打开活动规则（说明内容在规则里）。', verdict='warn')
    call(PAGE + 'var b=r.Find("Root/Animation/Top/btn_info").gameObject;var e=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current){button=UnityEngine.EventSystems.PointerEventData.InputButton.Left,pointerPress=b,pointerEnter=b,eligibleForClick=true};UnityEngine.EventSystems.ExecuteEvents.Execute(b,e,UnityEngine.EventSystems.ExecuteEvents.pointerDownHandler);UnityEngine.EventSystems.ExecuteEvents.Execute(b,e,UnityEngine.EventSystems.ExecuteEvents.pointerUpHandler);UnityEngine.EventSystems.ExecuteEvents.Execute(b,e,UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);return 1;')
    time.sleep(4); shot.shot(str(RUN / 'rule.png'))
    marker.mark('规则弹窗', '活动规则正常打开。', verdict='ok'); time.sleep(3)
except Exception as exc:
    failure = repr(exc); save('failure', {'error': failure, 'tb': traceback.format_exc()}); print(traceback.format_exc(), flush=True)
    if marker: marker.mark('本轮未通过', str(exc)[:160], verdict='bug')
finally:
    if started: print(rec.stop(), flush=True)
    if marker: save('markers', marker.steps)
if marker:
    print(rec.build(str(RUN / 'frames'), str(RUN / 'raw.mp4')), flush=True)
    video = OUT / ('海妖阶段奖改版_去掉说明文本_' + RUN.name + '.mp4')
    print(rr.compose(str(RUN / 'raw.mp4'), marker.steps, str(video), title='海妖阶段奖改版｜顶部去掉说明文本', rules=['!5024 208c9d4d 临时叠加；30978/本地3080', '只读：不加分、不领奖']), flush=True)
print('RESULT', RUN, failure, flush=True)
if failure: raise SystemExit(1)
