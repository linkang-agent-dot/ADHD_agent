"""钓鱼 3749 · 界面效果图 v2.3（2026-11-10）。用户选定 v2.2 的 A（横条缩小放顶部），再改三处：

1. 横条换海洋主题的现役底板（实机截图裁片九宫格，不自己画）：
   A1【推荐】公会远航赛奖励页的列表行：深海蓝底 + 金边（海图风），和夜海画面同色系。
        素材 KB/产出-交互原型/X3_公会远航赛动效方案_20261022/_生成源/k/reward.jpg（540 宽实机），行框 (51,156)-(488,244)。
   A2  钓鱼「创造新记录」重量卡：羊皮纸 + 深棕木纹标题带 + 航海纹角花（钓鱼自己的弹窗底板）。
        素材 ../ref/st_fishget.png（11-05 钓鱼实机帧），卡片 (118,648)-(600,842)。
2.「本轮目标鱼」改名「额外收集目标」（代码阶段文案：新建 key，16 语言，见 README）。
3. 去掉「1/3」计数，只留三格 + 打勾。
标题、倒计时、底部操作条（开钓第二行消耗 / 小号倍数 / 选鱼圆钮）沿用 v2.2。
用法：python -X utf8 build_v23.py → out/v23_*.png
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
V1 = os.path.dirname(HERE)
for d in ('v2.2_20261110', 'v2.1_20261110', 'v2_20261109'):
    sys.path.insert(0, os.path.join(V1, d))
import build_v2 as m  # noqa: E402
import build_v21 as v21  # noqa: E402
import build_v22 as v22  # noqa: E402

m.OUT = os.path.join(HERE, 'out')
REGATTA = m.rgba(r'C:\ADHD_agent\KB\产出-交互原型\X3_公会远航赛动效方案_20261022\_生成源\k\reward.jpg')
FISHGET = m.rgba(os.path.join(V1, 'ref', 'st_fishget.png'))
TITLE = '额外收集目标'


def board_regatta():
    """远航赛奖励行：取行框，用文字与道具之间的空列竖条横向拉伸抹掉内容（保留竖向渐变和金边）。"""
    row = REGATTA.crop((51, 156, 488, 244)).resize((874, 176), Image.LANCZOS)   # 放大到 2 倍再九宫格，边更细
    blank = row.crop((410, 10, 418, 166)).resize((850, 156))
    row.alpha_composite(blank, (12, 10))
    return row


def board_fishget():
    """钓鱼创纪录重量卡：抹掉标题「银鲫」和正文，留木纹标题带 + 角花。"""
    card = FISHGET.crop((118, 648, 600, 842))
    band = card.crop((84, 14, 90, 50)).resize((300, 36))
    card.alpha_composite(band, (90, 14))
    body = card.crop((84, 70, 90, 160)).resize((300, 90))
    card.alpha_composite(body, (90, 70))
    return card


def strip(kind, hit, level=1, exp='1/20'):
    W_, H_ = 486, 108
    if kind == 'A1':
        p = v21.nine(board_regatta(), (W_, H_), l=24, t=24, r=24, b=24)
        txt, stroke, title_y, body_y = (250, 214, 120), (10, 20, 50), 22, 38
        line = (200, 170, 90, 255)
    elif kind == 'A3':
        src = m.rgba(os.path.join(HERE, 'board_ai', 'FishingGame_frame_goal_strip_clean.png'))
        src = src.resize((round(src.width * 216 / src.height), 216), Image.LANCZOS)
        p = v21.nine(src, (W_ * 2, H_ * 2), l=70, t=56, r=70, b=56).resize((W_, H_), Image.LANCZOS)
        txt, stroke, title_y, body_y = (250, 220, 130), (20, 14, 6), 24, 40
        line = (200, 170, 90, 255)
    else:
        src = board_fishget()
        src = src.resize((round(src.width * 0.6), round(src.height * 0.6)), Image.LANCZOS)
        p = v21.nine(src, (W_, H_), l=40, t=34, r=40, b=22)
        txt, stroke, title_y, body_y = (70, 52, 30), (240, 232, 214), 20, 40
        line = (176, 150, 112, 255)
    split = 196
    from PIL import ImageDraw
    ImageDraw.Draw(p).line([(split, body_y + 4), (split, H_ - 12)], fill=line, width=2)
    tfill, tstroke = ((170, 210, 255), (40, 25, 15)) if kind == 'A2' else (txt, stroke)
    m.otext(p, (split // 2 + 4, title_y), '今日目标', 19, fill=tfill, stroke=tstroke, sw=1)
    m.otext(p, ((split + W_) // 2, title_y), TITLE, 19, fill=tfill, stroke=tstroke, sw=1)
    if kind == 'A2':
        koi = v21.GOAL.crop((36, 40, 84, 98)).resize((46, 56), Image.LANCZOS)
        p.alpha_composite(koi, (20, body_y + 4))
    else:   # 深色底板上用和目标鱼同款的蓝框鱼卡（市集锦鲤卡），不带旧面板的米色底
        koi = v21.MARKET.crop((118, 73, 181, 134)).resize((54, 54), Image.LANCZOS)
        p.alpha_composite(koi, (18, body_y + 4))
    m.otext(p, (124, body_y + 18), f'等级 {level}', 18, fill=txt, stroke=stroke, sw=1)
    bar = v21.GOAL.crop((98, 100, 188, 118)).resize((72, 14), Image.LANCZOS)
    p.alpha_composite(bar, (80, body_y + 36))
    m.otext(p, (172, body_y + 43), exp, 15, fill=txt, stroke=stroke, sw=1)
    x = split + 26
    for c in v22._cards(hit, 54):
        p.alpha_composite(c, (x, body_y + 4))
        x += 90
    return p.resize((round(W_ * 0.8), round(H_ * 0.8)), Image.LANCZOS)


def chrome(im, kind, hit=(True, False, False), coin=None, bait=None):
    m.title_bar(im, coin=coin, bait=bait)
    v22.page_title(im)
    m.put(im, m.C['timer'], (12, 116), r=10)
    m.put(im, m.C['info'], (664, 70), r=8)
    b = m.put(im, strip(kind, hit), (226, 68))
    m.tag_mock(im, b, f'拼装 {kind}：' + {'A1': '远航赛奖励行底板', 'A2': '钓鱼创纪录卡底板', 'A3': 'AI 新绘海图绳结底板'}[kind])
    side_btns(im)
    m.tab_bar(im)
    return b


def round_btn(center, r=39, badge=None):
    """现役侧边圆钮（钓鱼实机帧）：圆形遮罩只取按钮本体 + 红色叹号角标，不带原底图海面。"""
    from PIL import ImageDraw
    cx, cy = center
    x0, y0 = cx - r - 2, cy - r - 16
    src = m.F_IDLE.crop((x0, y0, cx + r + 14, cy + r + 2))
    mask = Image.new('L', src.size, 0)
    md = ImageDraw.Draw(mask)
    md.ellipse((2, 16, 2 + 2 * r, 16 + 2 * r), fill=255)
    if badge:
        bx, by = badge[0] - x0, badge[1] - y0
        md.ellipse((bx - 12, by - 12, bx + 12, by + 12), fill=255)
    src.putalpha(mask)
    return src


def side_btns(im):
    """④ 成就礼包 / 升级鱼竿 下移到右下，和选鱼、开钓、倍数收成一组；按现役侧边礼包钮常规尺寸放大到 1.15 倍。"""
    # 三个圆钮同一列（圆心 x=658），自上而下：成就礼包 / 升级鱼竿 / 选鱼（选鱼由 v22.cast_strip 画在圆心 y≈1004）
    s = 1.15
    cx = 658
    for (center, badge, label), cy in zip(
            [((576, 377), (613, 344), '成就礼包'), ((671, 377), None, '升级鱼竿')], (750, 866)):
        b = round_btn(center, badge=badge)
        b = b.resize((round(b.width * s), round(b.height * s)), Image.LANCZOS)
        m.put(im, b, (cx - round(41 * s), cy - round(55 * s)))
        m.otext(im, (cx, cy + 54), label, 18, fill=(255, 255, 255), stroke=(30, 20, 10), sw=2)
    m.tag_mock(im, (606, 690, 716, 932), '拼装')


def idle(kind):
    im = m.storyboard('01_进入待机.png')
    chrome(im, kind)
    v22.tag_strip(im, v22.cast_strip(im, multi='X1', count=1))
    rec = '【推荐】' if kind == 'A3' else ''
    src = {'A1': '公会远航赛奖励页的列表行（深海蓝 + 金边，海图风），实机裁片',
           'A2': '钓鱼「创造新记录」重量卡（羊皮纸 + 木纹标题带 + 航海角花），实机裁片',
           'A3': 'AI 新绘：深藏青海图底 + 木纹内框 + 金边 + 四角绳结（参考远航赛奖励页 / 钓鱼创纪录卡 / X3 列表底板），确认后走 DK 落库'}[kind]
    m.save(im, f'v23_01{kind}_主界面待机', [
        (f'{kind}{rec} 底板 = {src}；九宫格拉伸', (250, 260), 330),
        ('「本轮目标鱼」改名「额外收集目标」，去掉 1/3 计数，只留三格 + 打勾', (250, 360), 330),
    ], post=lambda x: (m.arrow(x, (420, 260), (420, 156)),))


def auto_running(kind):
    im = m.storyboard('03_等待.png')
    chrome(im, kind, hit=(True, True, False), coin=126, bait=36)
    v22.tag_strip(im, v22.cast_strip(im, multi='X10', count=1, btn_text='停止自动', auto=True, multi_grey=True))
    m.save(im, f'v23_03{kind}_自动钓鱼进行中', [
        ('自动钓鱼中：钓到额外收集目标就打勾（这里两格已勾）；集齐后换新一组', (250, 300), 330),
    ])


if __name__ == '__main__':
    os.makedirs(m.OUT, exist_ok=True)
    for k in ('A3', 'A1', 'A2'):
        idle(k)
        auto_running(k)
