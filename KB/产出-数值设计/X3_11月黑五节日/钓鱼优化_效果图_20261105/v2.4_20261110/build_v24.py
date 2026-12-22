"""钓鱼 3749 · 界面效果图 v2.4（2026-11-10）。v2.3 A3 基础上按用户反馈改横条：

「外层这个金边感觉没必要，可以做成类似木板的材质，然后因为挂了这层金边 UI 有点叠一起了」
1. 底板换 x3-media 新绘木板（board_ai/FishingGame_frame_goal_strip_wood_clean.png）：船甲板木牌，木纹收边，无金边、无绳结。
2. 去掉金边后内边距放宽：横条画布 486×108 → 520×124（仍缩 80% 放顶部，底边 y≈167，竿尖 y≈195 不挡），
   今日目标 / 额外收集目标两块之间、鱼格之间、等级条两侧都留出空隙。
3. 木底上文字改米白字 + 深棕描边，保证可读。
其余（标题、倒计时、底部操作条、侧边礼包列）沿用 v2.3。
用法：python -X utf8 build_v24.py → out/v24_*.png
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
V1 = os.path.dirname(HERE)
for d in ('v2.3_20261110', 'v2.2_20261110', 'v2.1_20261110', 'v2_20261109'):
    sys.path.insert(0, os.path.join(V1, d))
import build_v2 as m  # noqa: E402
import build_v21 as v21  # noqa: E402
import build_v22 as v22  # noqa: E402
import build_v23 as v23  # noqa: E402

m.OUT = os.path.join(HERE, 'out')
WOOD = m.rgba(os.path.join(HERE, 'board_ai', 'FishingGame_frame_goal_strip_wood_clean.png'))
TXT, STROKE = (255, 241, 210), (62, 32, 12)


def wood_strip(hit, level=1, exp='1/20'):
    W_, H_ = 520, 124
    src = WOOD.resize((round(WOOD.width * 248 / WOOD.height), 248), Image.LANCZOS)
    p = v21.nine(src, (W_ * 2, H_ * 2), l=80, t=60, r=80, b=60).resize((W_, H_), Image.LANCZOS)
    d = ImageDraw.Draw(p)
    split = 214
    d.line([(split, 22), (split, H_ - 20)], fill=(92, 52, 22, 230), width=3)
    m.otext(p, (split // 2 + 4, 30), '今日目标', 20, fill=TXT, stroke=STROKE, sw=2)
    m.otext(p, ((split + W_) // 2, 30), v23.TITLE, 20, fill=TXT, stroke=STROKE, sw=2)
    body = 50
    koi = v21.MARKET.crop((118, 73, 181, 134)).resize((52, 52), Image.LANCZOS)
    p.alpha_composite(koi, (26, body + 4))
    m.otext(p, (136, body + 18), f'等级 {level}', 18, fill=TXT, stroke=STROKE, sw=2)
    bar = v21.GOAL.crop((98, 100, 188, 118)).resize((70, 14), Image.LANCZOS)
    p.alpha_composite(bar, (92, body + 38))
    m.otext(p, (186, body + 45), exp, 15, fill=TXT, stroke=STROKE, sw=2)
    x = split + 36
    for c in v22._cards(hit, 52):
        p.alpha_composite(c, (x, body + 4))
        x += 92
    return p.resize((round(W_ * 0.8), round(H_ * 0.8)), Image.LANCZOS)


def chrome(im, hit=(True, False, False), coin=None, bait=None):
    m.title_bar(im, coin=coin, bait=bait)
    v22.page_title(im)
    m.put(im, m.C['timer'], (12, 116), r=10)
    m.put(im, m.C['info'], (664, 70), r=8)
    b = m.put(im, wood_strip(hit), (222, 68))
    m.tag_mock(im, b, '拼装：AI 新绘木板底板')
    v23.side_btns(im)
    m.tab_bar(im)
    return b


def idle():
    im = m.storyboard('01_进入待机.png')
    chrome(im)
    v22.tag_strip(im, v22.cast_strip(im, multi='X1', count=1))
    m.save(im, 'v24_01_主界面待机', [
        ('横条底板改木板材质（船甲板木牌，木纹收边），去掉外层金边和四角绳结；x3-media 新绘', (250, 250), 330),
        ('去掉金边后内边距放宽：两块之间、鱼格之间、等级条两侧都留出空隙；底边 y≈167，竿尖 y≈195 仍不挡', (250, 360), 330),
    ], post=lambda x: (m.arrow(x, (420, 250), (420, 168)),))


def auto_running():
    im = m.storyboard('03_等待.png')
    chrome(im, hit=(True, True, False), coin=126, bait=36)
    v22.tag_strip(im, v22.cast_strip(im, multi='X10', count=1, btn_text='停止自动', auto=True, multi_grey=True))
    m.save(im, 'v24_03_自动钓鱼进行中', [
        ('自动钓鱼中：钓到额外收集目标就打勾（这里两格已勾）；集齐后换新一组', (250, 300), 330),
    ])


if __name__ == '__main__':
    os.makedirs(m.OUT, exist_ok=True)
    idle()
    auto_running()
