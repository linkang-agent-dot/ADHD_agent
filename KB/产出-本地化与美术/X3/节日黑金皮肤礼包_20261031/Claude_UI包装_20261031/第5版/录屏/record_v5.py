# 黑金礼包 UI 第5版：连续实机录屏（左游戏、右说明）。复用 x3_game_rec + x3_review_rec；只验界面与预览，不购买、不发奖。
import sys, json, time, datetime, traceback
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
from unity_bridge import Bridge
import x3_game_rec as rec, x3_review_rec as rr

OUT = Path(__file__).resolve().parent
SHOT = open(r'E:\X3BlackGoldIconReview_20261031_2022\layout_driver.py', encoding='utf-8-sig').read().split("code=r'''", 1)[1].split("'''", 1)[0]
EXPECTED = {'BackdropHolder/VideoBackdrop': 'festival_fullscreen_bg', 'VideoFrame': 'hb_plate_black',
            'Middle/EmbeddedBg': 'festival_daily_blackgold_rect', 'DyeBg': 'img_heros_card_skin_title7',
            'OuterFrame': 'festival_cover_bg'}
b = Bridge(port=6401, timeout=60)


def run(code):
    r = b.call('execute_code', {'action': 'execute', 'code': code, 'safety_checks': False})
    q = r.get('result', r)
    if not q.get('success'):
        raise RuntimeError(json.dumps(r, ensure_ascii=False)[:600])
    return (q.get('data') or {}).get('result')


def rec_call(code):
    v = run(code)
    return v, json.dumps(v, ensure_ascii=False)


rec.s.call = rec_call


def shot(name):
    run(SHOT.replace('PATH', str(OUT / (name + '.jpg'))))


def lang(code):
    run('TFW.Localization.LocalizationMgr.CurrentLanguage="' + code + '";typeof(UI.UISettingLanguage).GetMethod("CheckCurSelectLanguage",System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Static).Invoke(null,null);return "l";')
    time.sleep(1)


def close():
    run('UI.WndMgr.ClearPushes();UI.WndMgr.Hide("UIHeroSkinPreview");UI.WndMgr.Hide("UIBlackGoldSkinPack");UI.WndMgr.Hide("UIActvBlackGoldSkinPack");UI.WndMgr.Hide("UIPackCommonPop");UI.WndMgr.Hide("UIActvMainPanel");return "c";')
    time.sleep(1)


ACT = '0'


def openview(mode):
    close()
    if mode == 'popup':
        run('var g=Logic.G.Player.GetMeta<Logic.GiftMeta>().GetGiftInfoByCfgId(9901091);UI.UIHelper.ShowPackCommon(g.ID);return "p";')
    else:
        run('UI.UIHelper.OpenActivityPanel(' + ACT + 'L,false);return "a";')
    time.sleep(2)


CLICK = r'''var c=UnityEngine.Object.FindObjectsOfType<UnityEngine.Canvas>().First(x=>x.name.StartsWith("UIBlackGoldSkinPack")&&x.name.Contains("Shown"));
var go=c.transform.Find("Root/BtnPreviewSkin/Avatar").gameObject;var rt=(UnityEngine.RectTransform)go.transform;var cam=c.worldCamera??c.rootCanvas.worldCamera;
var pos=UnityEngine.RectTransformUtility.WorldToScreenPoint(cam,rt.TransformPoint(rt.rect.center));
var es=UnityEngine.EventSystems.EventSystem.current;var ped=new UnityEngine.EventSystems.PointerEventData(es){position=pos};
var hits=new System.Collections.Generic.List<UnityEngine.EventSystems.RaycastResult>();es.RaycastAll(ped,hits);
var first=hits.Count>0?hits[0].gameObject:null;var ok=first!=null&&(first==go||first.transform.IsChildOf(go.transform));
if(ok){ped.pointerPressRaycast=hits[0];ped.pointerCurrentRaycast=hits[0];
UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy(first,ped,UnityEngine.EventSystems.ExecuteEvents.pointerDownHandler);
UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy(first,ped,UnityEngine.EventSystems.ExecuteEvents.pointerUpHandler);
UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy(first,ped,UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);}
return (ok?"ok ":"MISS ")+(first==null?"null":first.name);'''


def click_avatar():
    # 真实射线：先确认头像是首个命中，再派发完整 pointer 事件，不动系统鼠标
    r = run(CLICK)
    assert str(r).startswith('ok'), r
    time.sleep(2)
    assert run('return UI.WndMgr.GetByTypeName("UIHeroSkinPreview")?.IsActive??false;'), 'preview not opened'
    return r


PROBE = r'''var c=UnityEngine.Object.FindObjectsOfType<UnityEngine.Canvas>().First(x=>x.name.StartsWith("UIBlackGoldSkinPack")&&x.name.Contains("Shown"));var root=c.transform.Find("Root");
var res=new System.Collections.Generic.Dictionary<string,object>();
foreach(var p in new[]{"Top/Title","DyeLabel","BonusTitle"}){var t=root.Find(p).GetComponent<UnityEngine.UI.Text>();var rt=(UnityEngine.RectTransform)t.transform;res[p]=new{text=t.text,font=t.fontSize,lines=t.cachedTextGenerator.lineCount,pw=t.preferredWidth,w=rt.rect.width};}
var sp=new System.Collections.Generic.Dictionary<string,string>();foreach(var p in new[]{"BackdropHolder/VideoBackdrop","VideoFrame","Middle/EmbeddedBg","DyeBg","OuterFrame"}){var n=root.Find(p);var im=n?n.GetComponent<UnityEngine.UI.Image>():null;sp[p]=(im&&im.sprite)?im.sprite.name:null;}
var rr=(UnityEngine.RectTransform)root;
return Newtonsoft.Json.JsonConvert.SerializeObject(new{captionActive=root.Find("BtnPreviewSkin/Text").gameObject.activeInHierarchy,texts=res,sprites=sp,outerActive=root.Find("OuterFrame").gameObject.activeInHierarchy,root=new[]{rr.rect.width,rr.rect.height},purchased=Logic.G.Player.GetMeta<Logic.GiftMeta>().GetGiftInfoByCfgId(9901091).purchaseNum});'''


def probe(name, mode):
    shot(name)
    d = json.loads(run(PROBE))
    (OUT / (name + '.json')).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')
    for k, t in d['texts'].items():
        assert t['lines'] == 1 and t['pw'] <= t['w'] + 1, (name, k, t)
    assert d['sprites'] == EXPECTED, d['sprites']
    assert d['outerActive'] == (mode == 'popup'), d
    assert d['purchased'] == 0
    assert d['captionActive'] is False, 'skin preview caption should be hidden'
    return d


raw = OUT / '黑金礼包_UI第5版_连续实机.mp4'
review = OUT / '黑金礼包_UI第5版_验收录屏_FINAL.mp4'
error = None
recording = False
m = None
hits = []
try:
    ACT = str(run('var a=Logic.G.Player.GetMeta<Logic.ActivityMeta>();return a.EnumerateActivityInfos().Where(x=>a.GetActivityCfgID(x.activityId)==9901092).Select(x=>x.activityId).FirstOrDefault().ToString();'))
    lang('cn')
    close()
    assert 'rec started' in str(rec.start(str(OUT / 'frames'), fps=30, width=540))
    recording = True
    m = rr.Marker()
    m.mark('黑金礼包 UI 第5版', '本地 3080 服；只验界面与预览，不购买、不发奖', verdict='ok')
    m.mark('弹窗·中文', '黑金九宫格外框＋卷草金框视频＋皇冠横幅；染色＝英雄卡片皮肤标签')
    openview('popup'); probe('popup_cn', 'popup'); time.sleep(29)
    m.mark('换装视频播完停在末帧', '28 秒换装接舞，9:16，不循环'); probe('popup_cn_end', 'popup')
    hits.append(click_avatar()); m.mark('点皮肤头像 → 皮肤预览', '真实射线首命中头像，打开黑金皮肤预览'); time.sleep(3)
    run('UI.WndMgr.Hide("UIHeroSkinPreview");return "h";'); time.sleep(1); m.mark('关闭预览回到礼包', '礼包仍在原位')
    m.mark('弹窗·德语', '标题/染色/额外加赠单行入框；皮肤预览只留头像'); lang('de'); openview('popup'); probe('popup_de', 'popup'); time.sleep(5)
    m.mark('弹窗·俄语', '最长语种；染色标签内单行缩字'); lang('ru'); openview('popup'); probe('popup_ru', 'popup'); time.sleep(5)
    m.mark('活动页签·中文：铺满内容区', '与弹窗同布局；铺满顶栏与页签栏之间，不缩小'); lang('cn'); openview('tab'); probe('tab_cn', 'tab'); time.sleep(5)
    hits.append(click_avatar()); m.mark('页签点头像 → 皮肤预览', '同一套预览逻辑'); time.sleep(3)
    run('UI.WndMgr.Hide("UIHeroSkinPreview");return "h";'); time.sleep(1); m.mark('关闭预览回到页签', '页签内容保持')
    m.mark('活动页签·德语', '单行入框'); lang('de'); openview('tab'); probe('tab_de', 'tab'); time.sleep(5)
    m.mark('活动页签·俄语', '单行入框'); lang('ru'); openview('tab'); probe('tab_ru', 'tab'); time.sleep(5)
    lang('cn'); openview('tab'); m.mark('恢复中文', '本轮未购买、未发奖；购买发奖沿用第4轮证据'); time.sleep(2)
except Exception:
    error = traceback.format_exc()
    print(error, flush=True)
finally:
    if recording:
        print(rec.stop(), flush=True)
        (OUT / 'steps.json').write_text(json.dumps(m.steps if m else [], ensure_ascii=False, indent=1), encoding='utf-8')
    try:
        close(); lang('cn')
    except Exception:
        pass
    b.close()
if recording:
    print(rec.build(str(OUT / 'frames'), str(raw), fps=30), flush=True)
    if m:
        print(rr.compose(str(raw), m.steps, str(review), title='黑金皮肤礼包｜UI 第5版',
                         rules=['左侧连续实机；右侧同步步骤；不是截图拼接',
                                '本地 3080 服；只验界面与预览，不购买、不发奖',
                                '皮肤预览只留头像（文字去掉）；外框贴边；页签铺满']), flush=True)
(OUT / 'recording_result.json').write_text(json.dumps({'raw': str(raw), 'review': str(review), 'error': error, 'hits': hits,
    'at': datetime.datetime.now().astimezone().isoformat()}, ensure_ascii=False, indent=1), encoding='utf-8')
if error:
    raise SystemExit(1)
