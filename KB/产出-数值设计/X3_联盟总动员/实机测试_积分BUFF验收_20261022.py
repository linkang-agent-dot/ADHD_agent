# -*- coding: utf-8 -*-
"""公会远航赛 积分 BUFF + 10-22 晚一批界面修改 实机验收（截图逐页 + 领奖录屏）
① 主界面：积分胶囊右上绿色「+N%」、船底水波按船型对齐
② 船队页：「公会增益」行 = 全会任务积分 +N% · 每人刷新 +N；船长头像去掉；第 4 项权益铭牌图标；买满船长后底部购买按钮隐藏
③ 任务板：任务格 / 积分签 = 加成后实得分 + 绿色「+N%」
④ 排名页个人榜：船长名字前勋章 + 金色
⑤ 奖励页：没有可领时「一键领取」不显示
⑥ 领奖：飘分「+N」下面一行「加成 +N%」，回包实得分 = 基础分 ×(1+加成)（服务端口径核对）
前置：Unity Play 已登录、活动当期 Racing。用法：python 实机测试_积分BUFF验收_20261022.py <activityId> [--claim]
产物：D:\\KB_录屏过程稿\\产出-数值设计\\X3_联盟总动员\\积分BUFF验收_20261022\\
"""
import os
import sys
import time

sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
import x3_actv_shot as s  # noqa: E402

OUT = r'D:\KB_录屏过程稿\产出-数值设计\X3_联盟总动员\积分BUFF验收_20261022'
BF = 'var bf=System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance;'
PAGES = [('02_fleet', 'OnTabFleetTrigger'), ('03_task', 'OnTabTaskTrigger'), ('04_rank', 'OnTabRankTrigger'), ('05_reward', 'OnTabRewardTrigger')]


def cs(code):
    return s.call(code)[0]


def tab(method):
    return cs('var w=UI.WndMgr.Get<UI.UIActvGuildRegatta>();if(w==null)return "no main";' + BF +
              'w.GetType().GetMethod("%s",bf).Invoke(w,new object[]{null,null});return "ok";' % method)


def shot(name):
    s.shot(os.path.join(OUT, name + '.png'))


def main():
    aid = int(sys.argv[1])
    os.makedirs(OUT, exist_ok=True)
    s.close_all()
    time.sleep(1)
    s.open_actv(aid)
    time.sleep(6)
    shot('01_main')
    for name, method in PAGES:
        print(name, tab(method))
        time.sleep(3.5)
        shot(name)
    tab('OnTabRaceTrigger')
    print('done ->', OUT)


if __name__ == '__main__' and '--claim' not in sys.argv:
    main()


def claim_test(aid):
    """⑥ 领奖：接一条个人任务 → GM 完成 → 领取（录屏）；核对 回包实得分 == 基础分×(1+加成)，个人榜出现自己（船长标识）"""
    import importlib.util
    import x3_game_rec as rec
    spec = importlib.util.spec_from_file_location('mv', os.path.join(os.path.dirname(os.path.abspath(__file__)), '实机测试_动效验收_20261022.py'))
    mv = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mv)
    tab('OnTabTaskTrigger')
    time.sleep(3)
    slot = mv.first_available(aid)
    print('slot', slot)
    if not slot:
        return
    kind, i = slot
    t = 'GuildRegattaTaskPersonal' if kind == 'P' else 'GuildRegattaTaskUnion'
    if mv.tile_state(aid, kind, i) == 'Available':
        print('accept', mv.board_click_and_act(kind, i))
        time.sleep(2)
    print('finish', mv.gm('GMGuildRegattaFinishTask'))
    time.sleep(3)
    info = cs('var m=Logic.G.Player.GetMeta<Logic.ActivityMeta>();var d=m.GetGuildRegattaData(%dL);var c=GameCommon.Cfg.CActvGuildRegattaTask.I(d.curTask.cfgId);'
              'var b=UI.GuildRegattaUIHelper.GetMyScoreBuff(d,m.GetGuildRegattaMainCfg(%dL),Logic.G.Player.ID);var e=UI.GuildRegattaUIHelper.BuffedTaskScore(c,b);'
              'return c.Score+"|"+c.ContentClass+"|"+e.Item1+"|"+e.Item2+"|"+d.score+"|"+d.unionData.score;' % (aid, aid))
    print('before base|class|expect|bonus|my|union =', info)
    raw = os.path.join(OUT, 'claim_frames')
    rec.start(raw, fps=24, width=1080)
    time.sleep(1)
    print('claim', mv.board_click_and_act(kind, i))
    time.sleep(4)
    rec.stop()
    rec.build(raw, os.path.join(OUT, 'claim.mp4'))
    after = cs('var d=Logic.G.Player.GetMeta<Logic.ActivityMeta>().GetGuildRegattaData(%dL);return d.score+"|"+d.unionData.score;' % aid)
    print('after my|union =', after)
    base, _, expect, bonus, my0, un0 = info.split('|')
    my1, un1 = after.split('|')
    print('CHECK my +%d union +%d expect +%s (base %s bonus %s)' % (int(my1) - int(my0), int(un1) - int(un0), expect, base, bonus))


if __name__ == '__main__' and '--claim' in sys.argv:
    claim_test(int(sys.argv[1]))
