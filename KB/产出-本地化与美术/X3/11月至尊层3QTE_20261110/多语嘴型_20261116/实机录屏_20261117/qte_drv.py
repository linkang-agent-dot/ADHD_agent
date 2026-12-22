# -*- coding: utf-8 -*-
"""星璃 104404 / 艾琳娜 104703 亲昵层 QTE 多语实机驱动（共享 Unity Play 中，经 bridge）。
复用 互动QTE_20261106/gui_evidence_QTE界面/drive_qte.py 的手势注入（真实 UGUI 指针事件进 TouchCatcher）。
加：任意英雄打开俱乐部、切语言（走设置页关闭时同一套：ChangeLanguageAsync → BackToShowUIMain → 重开 UIMain）、按当前停点自动做对应手势。"""
import sys, time
sys.path.insert(0, r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\互动QTE_20261106\gui_evidence_QTE界面')
sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
import drive_qte as d
import x3_actv_shot as s


def call(code):
    return s.call(code.replace('\n', ' '))[0]


def lang():
    return call('return TFW.Localization.LocalizationMgr.CurrentLanguage;')


def set_lang(l):
    return call('System.Func<Cysharp.Threading.Tasks.UniTask> f=async()=>{await UI.UIHelper.ChangeLanguageAsync("%s",System.Threading.CancellationToken.None);UI.UIHelper.BackToShowUIMain();UI.WndMgr.Hide<UI.UIMain>();UI.WndMgr.Show<UI.UIMain>(new UI.UIMainData{status=UI.UIMainStatus.Shop});};Cysharp.Threading.Tasks.UniTaskExtensions.Forget(f());return "switching %s";' % (l, l))
    # 照 UISettingLanguage.ChangeLanguageAsync：切完回主界面并重开 UIMain（会关掉俱乐部等窗口）；旧版只调了底层 helper，窗口不关


def wait_main(timeout=90, want=None):
    end = time.time() + timeout
    while time.time() < end:
        r = call('var g=System.Type.GetType("Logic.G, GameMainLogic");return g.GetProperty("PlayerID").GetValue(null)+"|"+(UI.WndMgr.Get<UI.UIMain>()!=null)+"|"+TFW.Localization.LocalizationMgr.CurrentLanguage;')
        if r and r.split('|')[0] not in ('0', '') and r.split('|')[1] == 'True' and (want is None or r.split('|')[2] == want):
            return r
        time.sleep(1)
    return 'TIMEOUT ' + str(r)


def open_club(hero):
    return call('UI.WndMgr.Show<UI.UIHeroClub>(new UI.UIHeroClubData{ heroCfgID=%d, showAdvanceTab=true });return "show club %d";' % (hero, hero))


def close_club():
    return call('UI.WndMgr.Hide<UI.UIHeroClub>();return "hide club "+(UI.WndMgr.Get<UI.UIHeroClub>()==null);')  # WndMgr 没有 Close<T>


def step_info():
    """返回 (state, kind, dir, holdSec, stop, videoTime)"""
    r = call(d.PRE + r'''
if(club==null) return "noclub";
var p=typeof(UI.UIHeroClub).GetField("mQtePlayer",bf).GetValue(club) as UI.HeroClubQtePlayer;
if(p==null) return "noplayer";
var root=typeof(UI.UIHeroClub).GetField("mGoCgVideoRoot",bf).GetValue(club) as UnityEngine.GameObject;
var st=p.CurrentStep; float hs=0f; if(st!=null){var hf=st.GetType().GetField("hold"); if(hf!=null) hs=System.Convert.ToSingle(hf.GetValue(st));}
return p.CurrentState+"|"+(st==null?"":st.kind)+"|"+(st==null?"":st.dir)+"|"+hs+"|"+(st==null?0:st.stop)+"|"+Render.RVideoPlayer.GetEmbedVideoTime(root).ToString("F2");''')
    return (r or '').split('|')


def gesture(kind, dr, hs):
    if kind == 'tap':
        return d.tap()
    if kind == 'swipe':
        a = float(dr) if dr and dr.lstrip('-').replace('.', '').isdigit() else None
        name = dr if a is None else ('up' if 45 <= a % 360 < 135 else 'left' if 135 <= a % 360 < 225 else 'down' if 225 <= a % 360 < 315 else 'right')
        return d.swipe(name)
    if kind == 'hold':
        r1 = d.hold_down(); time.sleep(max(hs, 1.0) + 0.4); return r1 + ' / ' + d.hold_up()
    return 'unknown kind ' + kind


def run_qte(mark, think=1.5, timeout=60):
    """进第 3 层，逐个停点：等 Waiting → 停 think 秒（看停点画面）→ 做手势；成片播完返回。"""
    mark('layer3: ' + str(d.layer(3)))
    end = time.time() + timeout; done = set()
    while time.time() < end:
        st = step_info()
        if st[0] in ('noplayer', 'noclub'):
            if done:
                return 'qte finished'
        elif st[0] == 'Waiting' and st[4] not in done:
            mark('stop @%s (%s %s) t=%s' % (st[4], st[1], st[2], st[5]))
            time.sleep(think)
            mark(st[1] + ': ' + str(gesture(st[1], st[2], float(st[3] or 0))))
            done.add(st[4])
        elif st[0] in ('Stopped', 'Idle') and done:
            return 'qte ' + st[0]
        time.sleep(0.15)
    return 'TIMEOUT ' + '|'.join(step_info())
