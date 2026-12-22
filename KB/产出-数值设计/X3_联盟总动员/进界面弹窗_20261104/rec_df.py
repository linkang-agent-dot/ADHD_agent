# -*- coding: utf-8 -*-
"""远航赛 dev_festival 复验录屏（11-04 晚）。两段，各一条连续 MP4：
  python rec_df.py popups   # 推荐弹窗→前往栏位→直接接取→GM完成→领奖弹窗→领取→通行证次数(无/远航/船长)
  python rec_df.py reissue  # 加个人分/联盟分达档不领→等活动结束→打开邮件看补发
前置：主仓已按 D:/X3_regatta_popups_live_20261104/live_feed.py 叠加；Play 已登录 30978；本期已撕票、积分<500、无任务。
测试手段（只在本次 Play/本地服有效）：推荐的「开赛满 2 天」经反射调 0；测试配置预告期 1 分钟、实例时长 14 分钟（GM 部署）。
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
sys.path.insert(0, HERE)
import x3_actv_shot as s  # noqa: E402
import x3_game_rec as rec  # noqa: E402
import x3_review_rec as rr  # noqa: E402
import drv  # noqa: E402

OUT = r'D:\KB_录屏过程稿\产出-数值设计\X3_联盟总动员\进界面弹窗_20261104\df复验_20261104'
SHOTS = os.path.join(HERE, 'shots_df')
LOG = []


def note(k, v):
    LOG.append((time.strftime('%H:%M:%S'), k, v))
    print(k, v)


def wait_popup(maxs=10):
    for _ in range(maxs * 2):
        t = drv.top()
        if 'confirm=True' in t:
            return t
        time.sleep(0.5)
    return drv.top()


def shot(name):
    os.makedirs(SHOTS, exist_ok=True)
    p = os.path.join(SHOTS, name + '.png')
    s.shot(p)
    return p


def open_board():
    clear_push()
    return drv.cs(drv.AID + 'UI.WndMgr.Show<UI.UIActvGuildRegattaBoard>(new UI.UIActivityData{ActivityId=aid,CfgId=m.GetActivityData(aid).cfgID});return "board "+aid;')


def open_mail():
    return drv.cs('UI.WndMgr.Hide<UI.UIConfirmPopup>(true);UI.WndMgr.Hide<UI.UIActvGuildRegattaBoard>(true);UI.WndMgr.Hide<UI.UIActvGuildRegatta>(true);UI.WndMgr.Show<UI.UIMail>();return "mail";')


CLEAR = r'''var sb=new System.Text.StringBuilder();
foreach(var ly in new UI.UILayer[]{UI.UILayer.Scene,UI.UILayer.Window,UI.UILayer.Overlying,UI.UILayer.Warning,UI.UILayer.Guide}){
 System.Collections.Generic.IReadOnlyList<UI.UIBase> lst=null; try{lst=UI.WndMgr.GetLayerUIs(ly);}catch(System.Exception){continue;} if(lst==null)continue;
 foreach(var w in new System.Collections.Generic.List<UI.UIBase>(lst)){
  try{ if(w==null||!w.IsActive)continue; var n=w.GetType().Name;
  if(n=="UIConfirmPopup")continue;
  if(n.Contains("Pack")||n.Contains("Gift")||n.Contains("Push")||n.Contains("Promot")||n.Contains("Sale")){UI.WndMgr.Hide(w.GetType(),true);sb.Append("hid ").Append(n).Append("; ");} }catch(System.Exception e){sb.Append("err ").Append(e.GetType().Name).Append("; ");}}}
return sb.Length==0?"none":sb.ToString();'''


def clear_push():
    """礼包推送是排队弹的：关掉一个下一个就冒出来 ⇒ 循环清到 none（最多 8 轮）。"""
    out = []
    for _ in range(8):
        r = drv.cs(CLEAR.replace('\n', ' '))
        if not r or r == 'none':
            break
        out.append(r)
        time.sleep(0.6)
    if out:
        note('clear_push', ' | '.join(out))
    return ' | '.join(out) or 'none'


def chances():
    i = drv.info()
    return i.split('remain=')[1].split(' ')[0] if 'remain=' in i else i


def _patch_clear():
    """回主城/GM 后游戏会自动推礼包弹窗（11-04 首版录屏被「周年皮肤特惠」挡住两步）⇒ close/gm/open 前后都清一次。"""
    oc, og, oo = drv.close, drv.gm, drv.open_

    def close2():
        r = oc()
        time.sleep(0.8)
        clear_push()
        return r

    def gm2(c):
        r = og(c)
        time.sleep(1.0)
        clear_push()
        return r

    def open2():
        clear_push()
        r = oo()
        time.sleep(0.6)
        clear_push()
        return r
    drv.close, drv.gm, drv.open_ = close2, gm2, open2


def popups():
    os.makedirs(OUT, exist_ok=True)
    _patch_clear()
    note('clear_test', clear_push())
    note('close', drv.close())
    note('after0', drv.after(0))
    note('reset', drv.reset())
    note('info0', drv.info())
    raw = os.path.join(OUT, 'frames_popups_v2')
    rec.start(raw, fps=24, width=720)
    m = rr.Marker()
    time.sleep(1)

    m.mark('进远航赛：弹推荐任务', '开赛满 2 天、本期积分 < 500、手上没任务、还有次数 ⇒ 进主界面弹「推荐任务」（录屏把 2 天门槛临时调成 0）')
    note('open1', drv.open_())
    note('popup1', wait_popup())
    time.sleep(2.5)
    shot('1_推荐任务弹窗')
    m.mark('点「前往任务栏位」', '打开任务板并选中推荐的那一格')
    time.sleep(1)
    note('click1', drv.click('1'))
    time.sleep(3)
    note('board', drv.top())
    shot('2_前往任务栏位_选中')
    time.sleep(1.5)

    note('close', drv.close())
    time.sleep(1)
    note('reset', drv.reset())
    m.mark('再进一次：点「接取任务」', '同一弹窗绿色按钮直接接下推荐任务，参赛次数 -1')
    c0 = chances()
    note('open2', drv.open_())
    note('popup2', wait_popup())
    time.sleep(2)
    note('click2', drv.click('2'))
    time.sleep(3)
    note('after_accept', drv.info())
    m.mark('已接取', '次数 %s → %s；同一次登录只推荐一次' % (c0, chances()))
    time.sleep(2.5)

    note('close', drv.close())
    note('gm_finish', drv.gm('GMGuildRegattaFinishTask'))
    time.sleep(2.5)
    note('after_finish', drv.info())
    m.mark('任务完成后再进远航赛', '手上任务已完成未领 ⇒ 进主界面直接弹「任务已完成」（GM 直接完成任务）')
    note('open3', drv.open_())
    note('popup3', wait_popup())
    time.sleep(2.5)
    shot('3_领奖弹窗')
    m.mark('点「领取」', '一键领奖，积分到账、任务位空出')
    note('click3', drv.click('2'))
    time.sleep(3.5)
    note('after_claim', drv.info())
    time.sleep(1)

    # 通行证次数
    note('close', drv.close())
    c_none = chances()
    note('board0', open_board())
    m.mark('通行证次数：没买通行证', '参赛次数 剩余/上限 = %s' % c_none)
    time.sleep(3)
    shot('4_次数_无通行证')
    note('close', drv.close())
    note('pass1', drv.gm('GMGuildRegattaSetPass 1'))
    time.sleep(2)
    c1 = chances()
    note('board1', open_board())
    m.mark('买远航通行证（GM 置档 1）', '上限 +5：%s → %s' % (c_none, c1))
    time.sleep(3)
    shot('5_次数_远航通行证')
    note('close', drv.close())
    note('pass2', drv.gm('GMGuildRegattaSetPass 2'))
    time.sleep(2.5)
    c2 = chances()
    note('board2', open_board())
    m.mark('升船长通行证（GM 置档 2）', '船长送 2 倍 = +10：%s → %s' % (c_none, c2))
    time.sleep(3)
    shot('6_次数_船长通行证')
    time.sleep(1)
    rec.stop()
    raw_mp4 = os.path.join(OUT, 'raw_popups_v2.mp4')
    note('build', rec.build(raw, raw_mp4))
    out = os.path.join(OUT, '远航赛df复验_弹窗与通行证次数_20261104.mp4')
    note('compose', rr.compose(raw_mp4, m.steps, out, title='公会远航赛 · dev_festival 复验：进界面弹窗 + 通行证次数',
                               rules=['推荐任务：开赛满 2 天、积分 < 500、无任务、有次数时进界面弹（每次登录一次）',
                                      '推荐规则：优先活跃类，再挑时限最短，同时限取积分高',
                                      '领奖：手上任务已完成未领，进界面就弹，可直接领取',
                                      '通行证送次数：远航 +5，船长 +10（配置 VoyageExtraChance=5，船长 ×2）']))


def reissue():
    os.makedirs(OUT, exist_ok=True)
    note('info0', drv.info())
    raw = os.path.join(OUT, 'frames_reissue')
    rec.start(raw, fps=12, width=720)
    m = rr.Marker()
    time.sleep(1)
    m.mark('结束前：加分达档但不领', 'GM 加个人分 +600、联盟分 +3000：通行证若干档、公会节点若干档达成，不点领取')
    note('add_p', drv.gm('GMGuildRegattaAddPersonalScore 600'))
    note('add_u', drv.gm('GMGuildRegattaAddUnionScore 3000'))
    time.sleep(3)
    note('info1', drv.info())
    note('open', drv.open_())
    time.sleep(1)
    note('close_popup', drv.cs('UI.WndMgr.Hide<UI.UIConfirmPopup>(true);return "ok";'))
    time.sleep(4)
    shot('7_结束前_达档未领')
    m.mark('等活动结束', '活动结束那一刻服务端把达档未领的通行证档 + 节点档汇总成一封补发邮件（MailID 101109）')
    # 等到活动结束
    end_ok = False
    for _ in range(120):
        i = drv.info()
        if 'no regatta' in i or 'preview' not in i:
            end_ok = True
            break
        r = drv.cs(drv.AID + 'var it=m.GetActivityData(aid);return "fin="+it.actvFinish+" end="+it.endTime+" now="+GameCommon.GameTime.Time;')
        if 'fin=True' in r:
            end_ok = True
            note('finished', r)
            break
        time.sleep(10)
    note('end_ok', end_ok)
    time.sleep(5)
    m.mark('活动已结束：打开邮件', '收到「公会远航赛奖励补发」，附件 = 没领的通行证档 + 节点档奖励')
    note('mail', open_mail())
    time.sleep(4)
    shot('8_补发邮件列表')
    time.sleep(3)
    rec.stop()
    raw_mp4 = os.path.join(OUT, 'raw_reissue.mp4')
    note('build', rec.build(raw, raw_mp4))
    out = os.path.join(OUT, '远航赛df复验_结束补发邮件_20261104.mp4')
    note('compose', rr.compose(raw_mp4, m.steps, out, title='公会远航赛 · dev_festival 复验：活动结束补发未领奖励',
                               rules=['结束补发：达档但没领的通行证（免费/远航/船长）+ 公会节点档，结束时一封邮件补发',
                                      '已领的档不再补；补发后记为已领，不会重复',
                                      '邮件模板 101109「通用活动奖励补发」，ActvOnline 109401 MailID=101109']))


if __name__ == '__main__':
    try:
        {'popups': popups, 'reissue': reissue}[sys.argv[1]]()
    finally:
        with open(os.path.join(HERE, 'rec_df_log_%s.txt' % sys.argv[1]), 'w', encoding='utf-8') as f:
            for t, k, v in LOG:
                f.write('%s\t%s\t%s\n' % (t, k, v))
