# -*- coding: utf-8 -*-
"""远航赛进界面弹窗（推荐任务 / 领奖）实机录屏：左游戏右说明，一条 MP4。
前置：Unity Play 已登录 30978、当期远航赛已报名、手上无任务、积分 < 500（drv.py info 查）。
测试手段（只在本次 Play 有效，代码不变）：开赛刚 10 分钟，把「开赛满 2 天」门槛经反射临时调成 0（drv.after 0），其余条件真实。
产物：D:\\KB_录屏过程稿\\产出-数值设计\\X3_联盟总动员\\进界面弹窗_20261104\\ 下 raw.mp4 + 远航赛_进界面弹窗_20261104.mp4，
      并截 3 张验收图到本目录 shots\\。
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

OUT = r'D:\KB_录屏过程稿\产出-数值设计\X3_联盟总动员\进界面弹窗_20261104'
SHOTS = os.path.join(HERE, 'shots')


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


def main():
    os.makedirs(OUT, exist_ok=True)
    log = []
    print(drv.close())
    print(drv.after(0))
    print(drv.reset())
    print('info', drv.info())
    time.sleep(1)
    raw = os.path.join(OUT, 'frames')
    rec.start(raw, fps=24, width=720)
    m = rr.Marker()
    time.sleep(1)

    # ① 推荐任务 → 前往任务栏位
    m.mark('进远航赛：弹推荐任务', '开赛满 2 天、本期积分 < 500、手上没任务 ⇒ 进主界面弹「推荐任务」：当前积分/500 + 推荐任务 + 可得积分（录屏把 2 天门槛临时调成 0）')
    print(drv.open_())
    t = wait_popup(); log.append(('推荐弹窗', t)); print(t)
    time.sleep(2.5)
    shot('1_推荐任务弹窗')
    m.mark('点「前往任务栏位」', '打开任务板并选中推荐的那一格，底部详情面板直接展开')
    time.sleep(1.5)
    print(drv.click('1'))
    time.sleep(3)
    t = drv.top(); log.append(('前往任务栏位后', t)); print(t)
    shot('2_前往任务栏位_选中')
    time.sleep(2)

    # ② 推荐任务 → 直接接取
    print(drv.close())
    time.sleep(1.5)
    print(drv.reset())
    m.mark('再进一次：点「直接接取」', '同一弹窗点绿色按钮直接接下推荐任务，不用进任务板找格子')
    print(drv.open_())
    t = wait_popup(); log.append(('推荐弹窗2', t)); print(t)
    time.sleep(2)
    print(drv.click('2'))
    time.sleep(3)
    i = drv.info(); log.append(('接取后', i)); print(i)
    m.mark('已接取', '回到主界面；任务已在进行中（每次登录只推荐一次，不会反复弹）')
    time.sleep(2.5)

    # ③ 任务完成未领 → 进界面弹领奖
    print(drv.close())
    print(drv.gm('GMGuildRegattaFinishTask'))
    time.sleep(2.5)
    i = drv.info(); log.append(('GM完成后', i)); print(i)
    m.mark('任务完成后再进远航赛', '手上任务已完成未领奖 ⇒ 进主界面直接弹「任务已完成」领奖窗（GM 直接完成任务）')
    print(drv.open_())
    t = wait_popup(); log.append(('领奖弹窗', t)); print(t)
    time.sleep(2.5)
    shot('3_领奖弹窗')
    m.mark('点「领取」', '一键领奖，积分到账、任务位释放，可直接接下一个')
    print(drv.click('2'))
    time.sleep(3.5)
    i = drv.info(); log.append(('领奖后', i)); print(i)
    time.sleep(1.5)
    rec.stop()
    raw_mp4 = os.path.join(OUT, 'raw.mp4')
    print(rec.build(raw, raw_mp4))
    out = os.path.join(OUT, '远航赛_进界面弹窗_20261104.mp4')
    print(rr.compose(raw_mp4, m.steps, out, title='公会远航赛 · 进界面弹窗（11-04）',
                     rules=['推荐任务：开赛满 2 天、本期积分 < 500、手上没任务、还有次数时进界面弹（每次登录一次）',
                            '推荐规则：可接任务里时限最短的，同时限取积分高的',
                            '按钮：前往任务栏位（打开任务板并选中）/ 直接接取',
                            '领奖：手上任务已完成未领，进界面就弹，可直接领取']))
    with open(os.path.join(HERE, 'rec_log.txt'), 'w', encoding='utf-8') as f:
        for k, v in log:
            f.write('%s\t%s\n' % (k, v))


if __name__ == '__main__':
    main()
