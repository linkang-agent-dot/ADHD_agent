# -*- coding: utf-8 -*-
"""主题 2：传说 / 至尊页签分别点立绘 → 对应形态英雄皮肤预览 → 关掉回福箱；点箱子、开箱按钮不误开预览。"""
import sys, time, json, os
sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_game_rec as rec
import drv

OUT = r'D:\KB_录屏过程稿\产出-数据分析\X3_黑五福箱_点击卡顿_UITape_20261113'
RAW = os.path.join(OUT, 'raw_t2')
HERO, BOX, CRAFT = (723, 1257), (539, 740), (303, 269)
LEGEND, SUPREME = (127, 1275), (337, 1275)
steps = []
t0 = None


def mark(name, detail):
    t = round(time.time() - t0, 2)
    st = drv.state()
    steps.append({'t': t, 'step': name, 'detail': detail, 'state': st})
    print(t, name, detail, st, flush=True)


os.makedirs(OUT, exist_ok=True)
try:
    r = rec.start(RAW, fps=30, width=540)
    if 'rec started' not in str(r):
        raise RuntimeError('rec not started: %s' % r)
    t0 = time.time()
    time.sleep(2)
    mark('00_福箱初始', '当前页签见 supremeTab')
    for tab_name, tab_xy, expect in (('传说', LEGEND, '104702'), ('至尊', SUPREME, '104703')):
        hit = drv.tap(*tab_xy)
        time.sleep(3)
        mark('切到%s页签' % tab_name, 'hit=' + hit)
        hit = drv.tap(*HERO)
        time.sleep(2.5)
        mark('%s_点立绘' % tab_name, 'hit=%s；期望预览皮肤 %s' % (hit, expect))
        time.sleep(2)
        hit = drv.close_skin_preview()
        time.sleep(2)
        mark('%s_关预览回福箱' % tab_name, 'hit=' + hit)
    hit = drv.tap(*BOX)
    time.sleep(2.5)
    mark('点箱子', 'hit=%s；期望不开预览' % hit)
    drv.arm_measure('dur_t2')
    hit = drv.tap(*CRAFT)
    time.sleep(4)
    mark('点开启1次', 'hit=%s；期望正常开箱、不开预览；动画时长=%ss' % (hit, drv.get_data('dur_t2')))
    time.sleep(2)
    mark('结束', '回到福箱可操作状态')
finally:
    print(rec.stop())
    json.dump(steps, open(os.path.join(OUT, 't2_steps.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

print(rec.build(RAW, os.path.join(OUT, '福箱_02_点立绘看英雄_不误开.mp4'), fps=30))
