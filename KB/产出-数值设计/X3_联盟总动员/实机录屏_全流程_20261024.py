# -*- coding: utf-8 -*-
"""公会远航赛 全流程 + 全功能实机录屏（每个功能一段 mp4 + clips.json，供 全流程展示_html.py 拼单文件 HTML）
前置：Unity Play 已登录、活动当期 Racing、本人已入会已报名。用法：python 实机录屏_全流程_20261024.py <activityId>
模拟手段（只改客户端，录完还原）：①航道动效基准分调低 50 = 等同涨 50 分；②活动结束时间改到当前之前 = 进展示期
只看不点：任务板只选中不接取、通行证只打开购买页不买、功勋升级弹窗是直接弹出演示。
产物：D:\\KB_录屏过程稿\\产出-数值设计\\X3_联盟总动员\\全流程_20261024\\clipNN.mp4 + clips.json
"""
import json
import os
import sys
import time

sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
import x3_actv_shot as s  # noqa: E402
import x3_game_rec as rec  # noqa: E402

OUT = r'D:\KB_录屏过程稿\产出-数值设计\X3_联盟总动员\全流程_20261024'
BF = 'var bf=System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance;'


def cs(code):
    return s.call(code)[0]


def call(wnd, method, args='null,null'):
    return cs('var w=UI.WndMgr.Get<UI.%s>();if(w==null)return "no";' % wnd + BF +
              'w.GetType().GetMethod("%s",bf).Invoke(w,new object[]{%s});return "ok";' % (method, args))


def tab(method):
    return call('UIActvGuildRegatta', method)


def hide(wnd):
    return cs('UI.WndMgr.Hide<UI.%s>(true);return "";' % wnd)


def tile(field, i):
    return cs('var w=UI.WndMgr.Get<UI.UIActvGuildRegattaBoard>();if(w==null)return "no board";' + BF +
              'var l=(System.Collections.IList)w.GetType().GetField("%s",bf).GetValue(w);if(l.Count<=%d)return "few";'
              'w.GetType().GetMethod("OnTileClick",bf).Invoke(w,new object[]{l[%d]});return "ok";' % (field, i, i))


def seen_key(aid):
    return '"GuildRegattaSeen_"+Logic.G.Player.ID+"_%d"' % aid


def fake_gain(aid, pts):
    """把记下的本盟分调低 pts（窗口必须先关掉：基准只在打开时读）。"""
    v = cs('return UnityEngine.PlayerPrefs.GetString(%s,"");' % seen_key(aid)).split('|')
    mine = v[3].split(',')
    uid, sc = mine[0].split(':')
    mine[0] = '%s:%d' % (uid, int(sc) - pts)
    v[3] = ','.join(mine)
    cs('UnityEngine.PlayerPrefs.SetString(%s,"%s");return "";' % (seen_key(aid), '|'.join(v)))


def set_end(aid, expr):
    return cs('var it=Logic.G.Player.GetMeta<Logic.ActivityMeta>().GetActivityData(%dL);var o=it.endTime;it.endTime=%s;return o+"";' % (aid, expr))


CLIPS = []


class Clip:
    """with Clip(标题, 说明要点[]) as c: ... —— 进入开录、退出停录出 mp4"""

    def __init__(self, title, points):
        self.title, self.points = title, points

    def __enter__(self):
        self.idx = len(CLIPS) + 1
        self.dir = os.path.join(OUT, 'f%02d' % self.idx)
        rec.start(self.dir, fps=30, width=720)
        time.sleep(0.2)
        return self

    def __exit__(self, *exc):
        time.sleep(0.3)
        rec.stop()
        mp4 = os.path.join(OUT, 'clip%02d.mp4' % self.idx)
        print(self.title, rec.build(self.dir, mp4), flush=True)
        CLIPS.append({'title': self.title, 'points': self.points, 'mp4': mp4})
        json.dump(CLIPS, open(os.path.join(OUT, 'clips.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        return False


def main():
    aid = int(sys.argv[1])
    os.makedirs(OUT, exist_ok=True)
    # 预备：窗口记住上次页签 ⇒ 先切回航道页再关
    s.close_all()
    time.sleep(1)
    s.open_actv(aid)
    time.sleep(2)
    tab('OnTabRaceTrigger')
    time.sleep(1.5)
    s.close_all()
    time.sleep(1)

    with Clip('主界面 · 航道', ['打开活动直接进航道：组内各公会一条航道，按公会积分排名次',
                               '顶部：段位徽章（点开看联赛规则）+ 本期剩余时间',
                               '航道上的宝箱 = 公会积分档位奖励，船的造型跟船队等级走',
                               '底部 6 个页签：远航赛 / 任务 / 奖励 / 排名 / 船队 / 功勋，「去做任务」直达任务板']):
        s.open_actv(aid)
        time.sleep(4.5)

    s.close_all()
    time.sleep(1)
    fake_gain(aid, 50)
    with Clip('加分 · 船前进', ['公会积分有变化时回到航道：船先停一下，再自己往前开并停在前面',
                               '船头上扬、船身起伏，船上方飘「+N」，船尾沿途留浪花，起步 / 到位各溅一圈',
                               '积分胶囊跟船同拍滚动：放大、数字变绿，到位回弹',
                               '航道、宝箱、别家船都不动；名次变了翻牌 + ↑N/↓N，段位状态变了砸入提示']):
        s.open_actv(aid)
        time.sleep(5)

    with Clip('联赛段位', ['五档段位，每期按组内名次 + 公会积分决定升 / 降 / 保持',
                         '点段位徽章：各段位升降条件、本会当前段位高亮',
                         '点某一段位看该段位的排名奖励（不同段位奖励不同）']):
        time.sleep(0.5)
        tab('OnBtnLeagueTrigger')
        time.sleep(3.5)
        call('UIActvGuildRegattaLeague', 'OnRowClick', '2')
        time.sleep(3)
        hide('UIActvGuildRegattaRankReward')
        time.sleep(0.6)
        hide('UIActvGuildRegattaLeague')
        time.sleep(0.6)

    with Clip('报名（撕票）', ['未报名时点「去做任务」弹出：本期段位 + 参赛条件 + 确认报名',
                            '报名后锁定本期公会，中途换会不能再参赛']):
        cs('var w=UI.WndMgr.Get<UI.UIActvGuildRegatta>();UI.WndMgr.Show<UI.UIActvGuildRegattaJoin>(w.Data);return "";')
        time.sleep(4)
        hide('UIActvGuildRegattaJoin')
        time.sleep(0.6)

    with Clip('任务板', ['个人任务 + 公会任务两区，本期参赛次数有上限，同时只能持有 1 个任务',
                       '任务卡按品质分底框，卡底写完成可得的公会积分 / 个人功勋',
                       '公会任务格子上显示接取人头像 + 军衔角标，可刷新；选中看详情再接取',
                       '交任务后积分飘向「远航赛」页签，回航道看船前进']):
        tab('OnTabTaskTrigger')
        time.sleep(3)
        tile('mPersonalTiles', 0)
        time.sleep(2.5)
        tile('mUnionTiles', 0)
        time.sleep(3)

    with Clip('奖励', ['公会奖励：公会积分到档全员可领（与航道宝箱对应）',
                     '个人奖励：个人功勋到档可领；公会档带个人功勋门槛，防搭便车',
                     '一键领取']):
        tab('OnTabRewardTrigger')
        time.sleep(3.5)
        call('UIActvGuildRegattaReward', 'OnTabPersonalTrigger')
        time.sleep(3.5)

    with Clip('排名', ['组内公会榜 + 公会内个人榜，前三名领奖台展示',
                     '排名奖励按段位分档，点「奖励」查看']):
        tab('OnTabRankTrigger')
        time.sleep(3.5)
        call('UIActvGuildRegattaRank', 'OnTabPersonalTrigger')
        time.sleep(3)
        call('UIActvGuildRegattaRank', 'OnBtnRewardTrigger')
        time.sleep(3)
        hide('UIActvGuildRegattaRankReward')
        time.sleep(0.6)

    with Clip('船队 · 通行证', ['船队页：船只等级随公会内「船长」人数提升，等级越高船越豪华、全会刷新次数越多',
                              '奖励轨按个人功勋解锁，免费 / 远航 / 船长三列，一键领取',
                              '购买页：远航通行证 / 船长通行证两档（只有船长计入船队人数）']):
        tab('OnTabFleetTrigger')
        time.sleep(4)
        call('UIActvGuildRegattaFleet', 'OnBtnUnlockTrigger')
        time.sleep(4)
        hide('UIActvGuildRegattaPassShop')
        time.sleep(0.6)

    with Clip('功勋 · 军衔', ['个人功勋累计升军衔（见习水手 → 传奇船长），显示当前军衔与下一档差距',
                            '升军衔时弹出升级提示']):
        tab('OnTabMeritTrigger')
        time.sleep(3.5)
        cs('UI.WndMgr.Show<UI.UIActvGuildRegattaMeritUp>(new UI.UIGuildRegattaMeritUpData{Level=3});return "";')
        time.sleep(3)
        hide('UIActvGuildRegattaMeritUp')
        time.sleep(0.6)

    with Clip('规则说明', ['右上「?」：活动规则说明']):
        tab('OnTabRaceTrigger')
        time.sleep(1)
        tab('OnBtnHelpTrigger')
        time.sleep(4)

    s.close_all()
    time.sleep(1)
    end0 = set_end(aid, 'GameCommon.GameTime.Time-60')
    try:
        time.sleep(0.5)
        s.open_actv(aid)
        time.sleep(1.5)
        with Clip('展示期 · 本期功勋', ['比赛结束后 24 小时展示期：活动界面只保留「本期功勋」',
                                     '参赛公会 / 组内名次 / 特别鸣谢（本会功勋最高的成员）',
                                     '玩法入口全部收起，左下返回直接退出活动']):
            time.sleep(5)
            call('UIActvGuildRegatta', 'OnBtnBackTrigger')
            time.sleep(0.8)
    finally:
        print('endTime restore', set_end(aid, '%sL' % end0))


if __name__ == '__main__':
    main()
