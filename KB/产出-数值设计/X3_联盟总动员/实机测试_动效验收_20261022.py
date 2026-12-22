# -*- coding: utf-8 -*-
"""公会远航赛 P0 动效实机验收录屏（10-22）：
① 任务板领奖飘分飞到「远航赛」页签 ② 船前进 + 积分滚数 ③ 名次翻牌（能触发才有）④ 升降段提示砸下 ⑤ 宝箱变可领弹一下
前置：Unity Play 已登录、109401 当期已分组（Racing）。用法：python 实机测试_动效验收_20261022.py <activityId> [加分=3000]
产物：D:\\KB_录屏过程稿\\产出-数值设计\\X3_联盟总动员\\动效验收_20261022\\ 下 frames/、raw.mp4、验收_动效P0.mp4
"""
import os
import sys
import time

T = r'C:\ADHD_agent\KB\方法论\tools'
sys.path.insert(0, T)
import x3_actv_shot as s  # noqa: E402
import x3_flow_shot as f  # noqa: E402
import x3_game_rec as rec  # noqa: E402
import x3_review_rec as rr  # noqa: E402

OUT = r'D:\KB_录屏过程稿\产出-数值设计\X3_联盟总动员\动效验收_20261022'
RAW = os.path.join(OUT, 'frames')


def cs(code):
    return s.call(code)[0]


def gm(cmd):
    return cs('GMDebug.GMDebug.Instance.DispatchGM("%s",true);return "gm";' % cmd)


BF = 'var bf=System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance;'


def board_state(aid):
    return cs('var d=Logic.G.Player.GetMeta<Logic.ActivityMeta>().GetGuildRegattaData(%dL);if(d==null)return "nodata";return "unionScore="+(d.unionData?.score);' % aid)


def tile_state(aid, kind, slot):
    t = 'GuildRegattaTaskPersonal' if kind == 'P' else 'GuildRegattaTaskUnion'
    return cs('var w=UI.WndMgr.Get<UI.UIActvGuildRegattaBoard>();if(w==null)return "";' + BF +
              'var d=Logic.G.Player.GetMeta<Logic.ActivityMeta>().GetGuildRegattaData(%dL);'
              'var sbf=System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Static;'
              'return w.GetType().GetMethod("GetState",sbf).Invoke(null,new object[]{d,cspb.GuildRegattaTaskType.%s,%d}).ToString();' % (aid, t, slot))


def board_click_and_act(kind, slot):
    """任务板：点格子 + 点主按钮（接取 / 领取）"""
    field = 'mPersonalTiles' if kind == 'P' else 'mUnionTiles'
    return cs('var w=UI.WndMgr.Get<UI.UIActvGuildRegattaBoard>();if(w==null)return "no board";' + BF +
              'var list=(System.Collections.IList)w.GetType().GetField("%s",bf).GetValue(w);if(list.Count<=%d)return "no tile";var tile=list[%d];'
              'w.GetType().GetMethod("OnTileClick",bf).Invoke(w,new object[]{tile});'
              'w.GetType().GetMethod("OnBtnActionTrigger",bf).Invoke(w,new object[]{null,null});return "acted";' % (field, slot, slot))


def main_tab(method):
    return cs('var w=UI.WndMgr.Get<UI.UIActvGuildRegatta>();if(w==null)return "no main";' + BF +
              'w.GetType().GetMethod("%s",bf).Invoke(w,new object[]{null,null});return "ok";' % method)


def first_available(aid):
    """找第一个能接的格子：个人槽优先，再公会槽"""
    for kind, n in (('P', 2), ('U', 25)):
        for i in range(n):
            st = tile_state(aid, kind, i)
            if st == 'Available':
                return kind, i
            if st in ('Doing', 'Done'):
                return kind, i
    return None


def main():
    aid = int(sys.argv[1])
    add = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
    os.makedirs(OUT, exist_ok=True)
    s.close_all()
    # 先打开一次主界面记下基准（第一次进不播，只记）
    s.open_actv(aid)
    time.sleep(4)
    print('baseline', board_state(aid))
    rec.start(RAW, fps=24, width=1080)
    m = rr.Marker()
    m.mark('航道页·基准', '当前积分/名次/宝箱；第一次进不播动效，只记下这一刻')
    time.sleep(3)

    # ① 任务板：接一个任务 → GM 直接完成 → 领取，看「+积分」飞到底部「远航赛」页签
    print('tab task', main_tab('OnTabTaskTrigger'))   # 走真实页签（OpenSubPage 记当前子页），别直接 Show
    time.sleep(3)
    slot = first_available(aid)
    print('slot', slot)
    if slot:
        if tile_state(aid, *slot) == 'Available':
            print('accept', board_click_and_act(*slot))
        time.sleep(2)
        print('finish', gm('GMGuildRegattaFinishTask'))
        time.sleep(3)
        print(board_state(aid))
        m.mark('⓪ 任务完成', '「完成」角标弹出、状态条和领取按钮跳一下')
        time.sleep(1)
        m.mark('① 任务板领奖', '点领取：格子上弹出「+积分」，飞到底部「远航赛」页签，页签弹一下')
        print('claim', board_click_and_act(*slot))
        time.sleep(3)

    # 子页盖着时加公会分（跨过宝箱档 / 触发即将升段），切回航道页时才播
    print('add', gm('GMGuildRegattaAddUnionScore %d' % add))
    time.sleep(3)
    m.mark('②④⑤ 切回航道页', '船从上次位置开到现在、积分滚数；新可领宝箱弹一下；「即将升段」砸下来')
    print('tab race', main_tab('OnTabRaceTrigger'))
    time.sleep(5)
    m.mark('静止', '状态不变时不再播（再刷新一次也不动）')
    cs('GameEvent.EventMgr.I.FireEvent(GameEvent.TEventType.OnRefreshGuildRegattaUI,%dL);return "";' % aid)
    time.sleep(3)
    rec.stop()
    raw_mp4 = os.path.join(OUT, 'raw.mp4')
    rec.build(RAW, raw_mp4)
    print(rr.compose(raw_mp4, m.steps, os.path.join(OUT, '验收_动效P0.mp4'), title='公会远航赛 · 动效 P0 验收（10-22）',
                     rules=['① 领奖飘分飞向「远航赛」页签', '② 船前进 + 积分滚数', '④ 升降段提示只在变化时砸下', '⑤ 宝箱新变可领弹一次',
                            '第一次进 / 状态不变：不播']))
    print('after', board_state(aid))


if __name__ == '__main__':
    main()
