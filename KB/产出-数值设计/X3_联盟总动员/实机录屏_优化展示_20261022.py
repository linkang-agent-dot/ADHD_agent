# -*- coding: utf-8 -*-
"""公会远航赛 10-22 优化展示录屏（发群用）：按页走一遍今天的改动，右侧面板逐条字幕
前置：Unity Play 已登录、活动当期 Racing。用法：python 实机录屏_优化展示_20261022.py <activityId>
产物：D:\\KB_录屏过程稿\\产出-数值设计\\X3_联盟总动员\\优化展示_20261022\\ 下 raw.mp4、公会远航赛_优化展示_20261022.mp4
"""
import os
import sys
import time

sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
import x3_actv_shot as s  # noqa: E402
import x3_game_rec as rec  # noqa: E402
import x3_review_rec as rr  # noqa: E402

OUT = r'D:\KB_录屏过程稿\产出-数值设计\X3_联盟总动员\优化展示_20261022'
BF = 'var bf=System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance;'


def cs(code):
    return s.call(code)[0]


def call(wnd, method, args='null,null'):
    return cs('var w=UI.WndMgr.Get<UI.%s>();if(w==null)return "no";' % wnd + BF +
              'w.GetType().GetMethod("%s",bf).Invoke(w,new object[]{%s});return "ok";' % (method, args))


def tab(method):
    return call('UIActvGuildRegatta', method)


def gm(cmd):
    return cs('GMDebug.GMDebug.Instance.DispatchGM("%s",true);return "gm";' % cmd)


def tile_state(aid, slot):
    return cs('var w=UI.WndMgr.Get<UI.UIActvGuildRegattaBoard>();if(w==null)return "";' + BF +
              'var d=Logic.G.Player.GetMeta<Logic.ActivityMeta>().GetGuildRegattaData(%dL);'
              'var sbf=System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Static;'
              'return w.GetType().GetMethod("GetState",sbf).Invoke(null,new object[]{d,cspb.GuildRegattaTaskType.GuildRegattaTaskPersonal,%d}).ToString();' % (aid, slot))


def act(slot):
    return cs('var w=UI.WndMgr.Get<UI.UIActvGuildRegattaBoard>();if(w==null)return "no board";' + BF +
              'var list=(System.Collections.IList)w.GetType().GetField("mPersonalTiles",bf).GetValue(w);var tile=list[%d];'
              # 同一格再点一次 = 取消选中（主按钮就什么都不做），已选中就别再点
              'var sel=(int)w.GetType().GetField("mSelSlot",bf).GetValue(w);var st=w.GetType().GetField("mSelType",bf).GetValue(w).ToString();'
              'if(sel!=%d||st!="GuildRegattaTaskPersonal")w.GetType().GetMethod("OnTileClick",bf).Invoke(w,new object[]{tile});'
              'w.GetType().GetMethod("OnBtnActionTrigger",bf).Invoke(w,new object[]{null,null});return "acted";' % (slot, slot))


def main():
    aid = int(sys.argv[1])
    os.makedirs(OUT, exist_ok=True)
    s.close_all()
    time.sleep(1)
    s.open_actv(aid)
    time.sleep(5)
    raw = os.path.join(OUT, 'frames')
    rec.start(raw, fps=24, width=1080)
    m = rr.Marker()

    m.mark('主界面', '史诗段位换紫色（徽章 + 横幅）；镜头跟本盟船，宝箱对齐船头；船底水波按船型对位、幽灵船是幽绿水波')
    time.sleep(6)

    tab('OnTabFleetTrigger')
    m.mark('船队 · 公会 BUFF', '船阶段新增「全会任务积分 +5/10/15/20%」；船长头像去掉；第 4 项权益改「船长铭牌(限时)」+ 铭牌图标')
    time.sleep(3)
    for st in (1, 2, 3, 4):
        call('UIActvGuildRegattaFleet', 'OnStageClick', str(st))
        time.sleep(1.6)
    m.mark('船队 · 特效升级预览', '未解锁阶不再压灰，船图保持原色 + 幽灵烟，只用右上「未解锁」表达')
    time.sleep(2.5)
    call('UIActvGuildRegattaFleet', 'OnStageClick', '4')
    time.sleep(1)

    tab('OnTabTaskTrigger')
    m.mark('任务板 · 实得分', '每个任务写加成后的实得分 +「(+N%)」；刷新剩余字号加大')
    time.sleep(4)
    slot = None
    for i in range(2):
        if tile_state(aid, i) in ('Available', 'Doing', 'Done'):
            slot = i
            break
    if slot is not None:
        if tile_state(aid, slot) == 'Available':
            act(slot)
            time.sleep(2)
        if tile_state(aid, slot) == 'Doing':
            gm('GMGuildRegattaFinishTask')
            time.sleep(3)
        m.mark('任务板 · 领奖', '领取：飘「+实得分」+ 下面一行「加成 +N%」，飞向远航赛页签；数值 = 服务端实算')
        act(slot)
        time.sleep(3.5)
        cs('UI.WndMgr.Hide<UI.UIActvGuildRegattaMeritUp>(true);return "";')   # 领奖顺带升军衔时会弹晋升框，别挡后面几页
        time.sleep(0.5)

    tab('OnTabMeritTrigger')
    m.mark('功勋 · 军衔', '军衔徽章放大到撑满行高，军衔名 / 门槛 / 状态字号加大')
    time.sleep(4)

    tab('OnTabRankTrigger')
    time.sleep(2)
    call('UIActvGuildRegattaRank', 'OnTabUnionTrigger')
    time.sleep(1.5)
    call('UIActvGuildRegattaRank', 'OnBtnRewardTrigger')
    m.mark('公会榜名次奖', '改段位宝箱为主，名次细分 1 / 2 / 3 / 4~6 / 7~12（宝箱 → 宝箱+加速 → 加速递减）')
    time.sleep(5)
    cs('UI.WndMgr.Hide<UI.UIActvGuildRegattaRankReward>(true);return "";')
    time.sleep(1)

    tab('OnTabRewardTrigger')
    m.mark('奖励页', '没有可领的奖励时「一键领取」不显示')
    time.sleep(3.5)
    cs('UI.WndMgr.Hide<UI.UIActvGuildRegattaMeritUp>(true);return "";')
    tab('OnTabRaceTrigger')
    m.mark('回到航道', '积分滚动 + 镜头滑动到新位置')
    time.sleep(4)
    rec.stop()
    raw_mp4 = os.path.join(OUT, 'raw.mp4')
    rec.build(raw, raw_mp4)
    out = os.path.join(OUT, '公会远航赛_优化展示_20261022.mp4')
    print(rr.compose(raw_mp4, m.steps, out, title='公会远航赛 · 10-22 优化',
                     rules=['公会 BUFF：船阶段全会任务积分 +5/10/15/20%', '任务板写实得分 (+N%)，领奖飘加成',
                            '史诗段位改紫色', '公会榜名次奖细分 5 档', '军衔 / 刷新次数等字号加大', '水波按船型对位']))


if __name__ == '__main__':
    main()
