# -*- coding: utf-8 -*-
"""!5766 实机补录：排名奖励下半 + 转到中三（三同动效）。复用 run6_drive 的工具函数。"""
import json, sys, time
from pathlib import Path
sys.path.insert(0, r'D:\x3slot_overlay\run6\rec')
import run6_drive as d  # noqa: E402

d.OUT = Path(r'D:\x3slot_overlay\run6\rec\out2')
d.SH = d.OUT / 'shots'
d.SH.mkdir(parents=True, exist_ok=True)
HERE = Path(r'D:\x3slot_overlay\run6\rec')
S, mark, rf, count, wnds, texts = d.S, d.mark, d.rf, d.count, d.wnds, d.texts


def reels():
    return (S((HERE / 'reels.cs.txt').read_text(encoding='utf-8')) or '').strip(';').split(';')


def run():
    import x3_game_rec as rec
    rec.start(str(d.OUT / 'frames'), fps=30, width=540)
    d.M = d.rr.Marker()
    hit = None
    try:
        time.sleep(1.5)
        d.slot_page()
        mark('补0 老虎机主页', '补录：排名奖励下半 + 中三动效', count())
        S('return Click("ActvRank/BtnRank");'); time.sleep(3)
        S('return ClickText("UIWorldTrendRank","奖励");'); time.sleep(3)
        mark('补1 排名奖励上半', '1/2/3/4~5/6~10/11~20 都有高级皮；11~20 = 皮+铭牌+加速各7', '', name='01_排名奖励_上半')
        time.sleep(2)
        S((HERE / 'scroll_rank.cs.txt').read_text(encoding='utf-8').replace('__IDX__', '7')); time.sleep(3)
        mark('补2 排名奖励下半', '21~50 加速各5、51~100 加速各3，无皮无铭牌', (texts('UIWorldTrendRank', 150) or '')[:300], name='02_排名奖励_下半')
        time.sleep(2.5)
        d.slot_page()
        for i in range(1, 41):
            S(rf('spin.cs.txt')); time.sleep(4.2)
            r = reels()
            if len(r) == 3 and r[0] == r[1] == r[2]:
                mark('补3 中三 #%d' % i, '三格同时播中奖动效，结算弹窗前多停 0.6 秒', ';'.join(r) + ' | ' + count(), name='03_中三_动效')
                time.sleep(4)
                mark('补4 中三结算弹窗', '动效后弹出收到物品', wnds(), name='04_中三_结算弹窗')
                hit = i
                time.sleep(2)
                S(rf('closerecv.cs.txt')); time.sleep(2)
                break
            time.sleep(2.5)
            S(rf('closerecv.cs.txt')); time.sleep(1.5)
        mark('补5 结束', '共转 %s 次' % hit, count(), name='05_结束')
        time.sleep(2)
    finally:
        rec.stop()
    raw = d.OUT / 'r6_raw_supp.mp4'
    rec.build(str(d.OUT / 'frames'), str(raw), fps=30)
    json.dump(d.M.steps, open(d.OUT / 'steps.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('RAW', raw, 'hit', hit)


if __name__ == '__main__':
    run()
