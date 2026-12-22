# -*- coding: utf-8 -*-
"""公会远航赛 10-23 优化展示录屏（发群用）：船前进动效 / 段位提示位置 / 军衔角标 / 展示期功勋，右侧面板逐条字幕
前置：Unity Play 已登录、活动当期 Racing。用法：python 实机录屏_优化展示_20261023.py <activityId>
模拟手段（只改客户端，录完还原）：①航道动效基准分调低 50 = 等同涨 50 分；②活动结束时间改到当前之前 = 进展示期
产物：D:\\KB_录屏过程稿\\产出-数值设计\\X3_联盟总动员\\优化展示_20261023\\ 下 raw.mp4、公会远航赛_优化展示_20261023.mp4
"""
import os
import sys
import time

sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
import x3_actv_shot as s  # noqa: E402
import x3_game_rec as rec  # noqa: E402
import x3_review_rec as rr  # noqa: E402

OUT = r'D:\KB_录屏过程稿\产出-数值设计\X3_联盟总动员\优化展示_20261023'
BF = 'var bf=System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance;'


def cs(code):
    return s.call(code)[0]


def call(wnd, method, args='null,null'):
    return cs('var w=UI.WndMgr.Get<UI.%s>();if(w==null)return "no";' % wnd + BF +
              'w.GetType().GetMethod("%s",bf).Invoke(w,new object[]{%s});return "ok";' % (method, args))


def tab(method):
    return call('UIActvGuildRegatta', method)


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


def main():
    aid = int(sys.argv[1])
    os.makedirs(OUT, exist_ok=True)
    s.close_all()
    time.sleep(1)
    fake_gain(aid, 50)
    raw = os.path.join(OUT, 'frames')
    rec.start(raw, fps=30, width=1080)
    m = rr.Marker()
    s.open_actv(aid)
    time.sleep(1)
    m.mark('航道 · 加分后船前进', '积分有变化回到航道：船先停一下，再自己往前开并停在前面；船头上扬、上下起伏，到位轻晃停稳。宝箱 / 别家船不动')
    time.sleep(5)
    m.mark('航道 · 段位提示', '「段位不变 / 即将升段」挪到积分下面')
    time.sleep(3)

    tab('OnTabTaskTrigger')
    m.mark('任务板 · 军衔角标', '接任务人头像旁的军衔角标放大（约 2 倍）')
    time.sleep(3.5)

    tab('OnTabMeritTrigger')
    m.mark('功勋 · 军衔徽章', '军衔徽章放大、行高加大')
    time.sleep(3.5)
    tab('OnTabRaceTrigger')
    time.sleep(1)

    s.close_all()
    end0 = set_end(aid, 'GameCommon.GameTime.Time-60')
    try:
        time.sleep(0.5)
        s.open_actv(aid)
        m.mark('展示期 · 本期功勋', '比赛结束后的 24h 展示期：远航赛界面只保留「本期功勋」（参赛公会 / 组内名次 / 特别鸣谢），玩法入口全部收起')
        time.sleep(6)
        m.mark('展示期 · 返回', '左下返回直接退出活动')
        call('UIActvGuildRegatta', 'OnBtnBackTrigger')
        time.sleep(2)
    finally:
        set_end(aid, '%sL' % end0)
    rec.stop()
    raw_mp4 = os.path.join(OUT, 'raw.mp4')
    rec.build(raw, raw_mp4)
    out = os.path.join(OUT, '公会远航赛_优化展示_20261023.mp4')
    print(rr.compose(raw_mp4, m.steps, out, title='公会远航赛 · 10-23 优化',
                     rules=['加分后船自己往前开（船体起伏 / 船头上扬），航道不动',
                            '「段位不变」放到积分下面',
                            '任务板军衔角标、功勋页军衔徽章放大',
                            '展示期只保留「本期功勋」，嵌在活动界面里']))


if __name__ == '__main__':
    main()
