"""钓鱼 3749 · 界面效果图 v2.5（2026-11-10）。用户原话：「漏了排行榜主界面得展示。。。加一下，但是不要遮住人，
有点难搞，感觉得改成竖得收集目标，然后原来放木板得地方改为放2个排行榜」。

1. 原来顶部木板横条的位置 → 两块排行榜入口木牌（现役钓鱼「排行榜」奖杯圆钮 + 两行字）：
   今日积分榜：我的积分 / 1200（未达门槛）或「第 N 名」；总榜：我的名次 / 积分。
2. 收集目标改竖向木板，放右侧竿尖外的海面空白（x≈606~714，y≈184~650），不挡人物、钓竿、钓线、浮漂；
   上段「钓鱼等级」（等级 + 经验条；日榜改积分后不再有「今日指定鱼」），下段「额外收集目标」三格竖排。
3. 木板底板沿用 v2.4 新绘木板（竖用时旋转 90°，九宫格拉伸）。右下礼包列 / 底部操作条同 v2.4。
用法：python -X utf8 build_v25.py → out/v25_*.png
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
V1 = os.path.dirname(HERE)
for d in ('v2.4_20261110', 'v2.3_20261110', 'v2.2_20261110', 'v2.1_20261110', 'v2_20261109'):
    sys.path.insert(0, os.path.join(V1, d))
import build_v2 as m  # noqa: E402
import build_v21 as v21  # noqa: E402
import build_v22 as v22  # noqa: E402
import build_v23 as v23  # noqa: E402
import build_v24 as v24  # noqa: E402

m.OUT = os.path.join(HERE, 'out')
TXT, STROKE = v24.TXT, v24.STROKE
WOOD = v24.WOOD
WOOD_V = WOOD.rotate(90, expand=True)


def wood(size, vertical=False):
    W_, H_ = size
    if vertical:
        src = WOOD_V.resize((248, round(WOOD_V.height * 248 / WOOD_V.width)), Image.LANCZOS)
        return v21.nine(src, (W_ * 2, H_ * 2), l=60, t=80, r=60, b=80).resize((W_, H_), Image.LANCZOS)
    src = WOOD.resize((round(WOOD.width * 248 / WOOD.height), 248), Image.LANCZOS)
    return v21.nine(src, (W_ * 2, H_ * 2), l=80, t=60, r=80, b=60).resize((W_, H_), Image.LANCZOS)


TROPHY = v23.round_btn((671, 250))   # 现役钓鱼「排行榜」奖杯圆钮（实机帧，圆形遮罩）


def rank_plaque(title, line):
    W_, H_ = 206, 76
    p = wood((W_, H_))
    t = TROPHY.resize((round(TROPHY.width * 0.66), round(TROPHY.height * 0.66)), Image.LANCZOS)
    p.alpha_composite(t, (6, (H_ - t.height) // 2 - 4))
    m.otext(p, (66, 26), title, 18, fill=TXT, stroke=STROKE, sw=2, anchor='lm')
    m.otext(p, (66, 52), line, 17, fill=(255, 226, 120), stroke=STROKE, sw=2, anchor='lm')
    return p


def target_column(hit, level=1, exp='1/20'):
    W_, H_ = 108, 466
    p = wood((W_, H_), vertical=True)
    d = ImageDraw.Draw(p)
    cx = W_ // 2
    m.otext(p, (cx, 30), '钓鱼等级', 16, fill=TXT, stroke=STROKE, sw=2)
    m.otext(p, (cx, 62), f'等级 {level}', 20, fill=(255, 226, 120), stroke=STROKE, sw=2)
    bar = v21.GOAL.crop((98, 100, 188, 118)).resize((70, 13), Image.LANCZOS)
    p.alpha_composite(bar, (cx - 35, 80))
    m.otext(p, (cx, 106), exp, 14, fill=TXT, stroke=STROKE, sw=2)
    d.line([(16, 126), (W_ - 16, 126)], fill=(92, 52, 22, 230), width=3)
    m.otext(p, (cx, 150), '额外收集', 16, fill=TXT, stroke=STROKE, sw=2)
    m.otext(p, (cx, 170), '目标', 16, fill=TXT, stroke=STROKE, sw=2)
    y = 196
    for c in v22._cards(hit, 64):
        p.alpha_composite(c, (cx - 32, y))
        y += 86
    return p


def chrome(im, hit=(True, False, False), coin=None, bait=None, today='860 / 1200', total='第 23 名'):
    m.title_bar(im, coin=coin, bait=bait)
    v22.page_title(im)
    m.put(im, m.C['timer'], (12, 116), r=10)
    m.put(im, m.C['info'], (664, 70), r=8)
    b1 = m.put(im, rank_plaque('今日积分榜', today), (220, 70))
    b2 = m.put(im, rank_plaque('总榜', total), (432, 70))
    m.tag_mock(im, (b1[0], b1[1], b2[2], b2[3]), '拼装：两个排行榜入口')
    b3 = m.put(im, target_column(hit), (606, 184))
    m.tag_mock(im, b3, '拼装：竖向收集目标')
    v23.side_btns(im)
    m.tab_bar(im)


def idle():
    im = m.storyboard('01_进入待机.png')
    chrome(im)
    v22.tag_strip(im, v22.cast_strip(im, multi='X1', count=1))
    m.save(im, 'v25_01_主界面待机', [
        ('原横条位置改成两个排行榜入口（现役奖杯钮 + 木牌）：今日积分榜显示「我的积分 / 1200」，到门槛后显示「第 N 名」；总榜显示我的名次', (40, 250), 300),
        ('收集目标改竖向木板，放竿尖右侧海面空白：上段钓鱼等级，下段额外收集目标三格竖排；人物、钓竿、钓线、浮漂都不挡', (40, 470), 300),
    ], post=lambda x: (m.arrow(x, (360, 250), (420, 148)), m.arrow(x, (356, 520), (604, 420))))


def auto_running():
    im = m.storyboard('03_等待.png')
    chrome(im, hit=(True, True, False), coin=126, bait=36, today='第 7 名', total='第 23 名')
    v22.tag_strip(im, v22.cast_strip(im, multi='X10', count=1, btn_text='停止自动', auto=True, multi_grey=True))
    m.save(im, 'v25_03_自动钓鱼进行中', [
        ('当日积分过 1200 后，今日积分榜入口改显示名次（这里第 7 名）；目标鱼命中打勾', (40, 300), 300),
    ])


if __name__ == '__main__':
    os.makedirs(m.OUT, exist_ok=True)
    idle()
    auto_running()
