# -*- coding: utf-8 -*-
"""主题 1：开箱动画中点屏幕直接播完（正反两段）。点击在 Unity 内部按动画开始后定时发出，避开 bridge 延迟。"""
import sys, time, json, os
sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_game_rec as rec
import drv

OUT = r'D:\KB_录屏过程稿\产出-数据分析\X3_黑五福箱_点击卡顿_UITape_20261113'
RAW = os.path.join(OUT, 'raw_t1')
CRAFT = (303, 269)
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
    mark('00_福箱初始', '黑五福箱页，跳过动画未勾')
    # 正：不点屏幕，完整播完（计时）
    drv.arm_measure('dur_normal')
    hit = drv.tap(*CRAFT)
    mark('01_点开启1次_不打断', 'hit=' + hit)
    time.sleep(4)
    mark('01b_动画自然播完', '开箱动画时长=%ss（Unity 内按帧计）' % drv.get_data('dur_normal'))
    time.sleep(2)
    # 反：动画开始 0.3s 时在开启按钮位置再点一下（落在遮罩上）
    drv.arm_measure('dur_skip1')
    drv.arm_tap_during_anim(*CRAFT, delay=0.3)
    hit = drv.tap(*CRAFT)
    mark('02_点开启1次_动画中再点同一位置', 'hit=' + hit)
    time.sleep(2.5)
    mark('02b_动画立即播完', '点击=%s；动画时长=%ss' % (drv.armed_result(), drv.get_data('dur_skip1')))
    # 马上开下一次，动画中点屏幕中部
    drv.arm_measure('dur_skip2')
    drv.arm_tap_during_anim(540, 1100, delay=0.3)
    hit = drv.tap(*CRAFT)
    mark('03_马上开下一次_动画中点屏幕中部', 'hit=' + hit)
    time.sleep(2.5)
    mark('03b_动画立即播完', '点击=%s；动画时长=%ss' % (drv.armed_result(), drv.get_data('dur_skip2')))
    time.sleep(2)
    mark('04_结束', '回到可操作状态')
finally:
    print(rec.stop())
    json.dump(steps, open(os.path.join(OUT, 't1_steps.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

print(rec.build(RAW, os.path.join(OUT, '福箱_01_开箱动画中点屏幕直接播完.mp4'), fps=30))
