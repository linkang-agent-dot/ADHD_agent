"""钓鱼 3749 · 界面效果图 v2.2（2026-11-10）。在 v2.1 基础上改用户第二轮 4 条反馈；A/B 两版目标面板对比。

用户反馈 → 改法（全部照现役实机截图裁片，不自己画）：
1. 倍数按钮做小一号，作辅助按钮贴在开始钓鱼右边（大富翁「X2」实机裁片，按钮高 54 vs 开钓 80）。
2. 鱼饵 / 选鱼照老活动：
   - 大富翁（102806_大富翁·凌霜.png）：骰子持有数只在顶栏资源位（「74 +」），每次消耗写在主按钮第二行「图标 + 1」；
     福箱（抽奖界面_马戏福箱.png）：钥匙持有数也在顶栏资源位（另在按钮旁放大图标「×2,564」）。
     ⇒ 鱼饵持有数 = 顶栏资源位（现役钓鱼顶栏本来就有「29 +」）；每竿消耗 = 开始钓鱼按钮第二行「鱼饵图标 ×1/×5/×10」（照大富翁「探索1次 / 🧭1」）。
   - 海螺「选鱼」= 大富翁右侧那个圆形道具按钮（暗底圆 + 道具图 + 右上红色数量角标，实机裁片），换成海螺图标，下标「选鱼」。
3. 页面标题「钓鱼大师」：照大富翁「航海之路」标题样式（米黄字深棕描边、左上，倒计时在标题下方），不要描述文字。
4. 目标面板：A = v2.1 横条缩小到 80% 放标题右侧；B = 竖版放在竿尖右侧空白（x≥578），等级在上、三条目标鱼竖排。
用法：python -X utf8 build_v22.py → out/v22_*.png
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
V1 = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(V1, 'v2.1_20261110'))
sys.path.insert(0, os.path.join(V1, 'v2_20261109'))
import build_v2 as m  # noqa: E402
import build_v21 as v21  # noqa: E402

m.OUT = os.path.join(HERE, 'out')
VOY = v21.VOY
# 大富翁右侧特殊道具按钮（暗底圆 + 道具 + 红色数量角标），1080 宽实机
VOY_ITEMBTN = VOY.crop((918, 1142, 1076, 1300))
ICON_BAIT = v21.ICON_BAIT
ICON_SHELL = v21.ICON_SHELL


# ---------- 标题（照大富翁「航海之路」） ----------
def page_title(im, text='钓鱼大师'):
    m.otext(im, (18, 92), text, 38, fill=(250, 226, 160), stroke=(58, 36, 14), sw=3, anchor='lm')


# ---------- 开始钓鱼按钮：第二行写每竿消耗（照大富翁「探索1次 / 🧭 1」） ----------
def cast_btn(text='开始钓鱼', cost=1):
    src = m.C['castbtn']
    b = src.resize((300, 82), Image.LANCZOS)
    strip = b.crop((56, 14, 64, 68)).resize((176, 54))
    b.alpha_composite(strip, (62, 14))
    m.otext(b, (150, 30), text, 30, fill=(255, 250, 235), stroke=(150, 60, 10), sw=3)
    ic = ICON_BAIT.resize((30, 30), Image.LANCZOS)
    label = f'{cost}'
    w = 30 + 6 + 14 * len(label)
    x0 = 150 - w // 2
    b.alpha_composite(ic, (x0, 45))
    m.otext(b, (x0 + 36, 61), label, 24, fill=(255, 250, 235), stroke=(150, 60, 10), sw=2, anchor='lm')
    return b


# ---------- 选鱼道具按钮（照大富翁特殊道具按钮） ----------
def shell_btn():
    b = VOY_ITEMBTN.copy()
    d = ImageDraw.Draw(b)
    dark = b.getpixel((14, 86))
    d.ellipse((8, 24, 136, 152), fill=dark)   # 抹掉原罗盘图（含右上挂环）
    ic = ICON_SHELL.resize((92, 92), Image.LANCZOS)
    b.alpha_composite(ic, (25, 41))
    badge = VOY_ITEMBTN.crop((98, 4, 152, 58))   # 原红色角标「0」放回最上层
    b.alpha_composite(badge, (98, 4))
    # 只留圆形按钮 + 角标（裁片四角是大富翁场景底图）
    mask = Image.new('L', b.size, 0)
    md = ImageDraw.Draw(mask)
    md.ellipse((6, 24, 138, 156), fill=255)
    md.ellipse((98, 4, 152, 58), fill=255)
    b.putalpha(Image.composite(b.split()[3], mask, mask))
    return b.resize((round(b.width * 2 / 3), round(b.height * 2 / 3)), Image.LANCZOS)


def cast_strip(im, multi='X1', count=1, btn_text='开始钓鱼', auto=None, multi_grey=False):
    """底部：[自动(仅最高档)] [开始钓鱼 + 每竿消耗] [小号倍数]；选鱼道具按钮在右侧、开钓按钮上方（同大富翁）。"""
    y = 1052
    boxes = {}
    if auto is not None:
        boxes['auto'] = m.put(im, v21.auto_btn(auto, size=60), (130, y + 12))
    boxes['cast'] = m.put(im, cast_btn(btn_text, count), (204, y), r=36)
    mb = v21.multi_btn(multi, size=54)
    if multi_grey:
        a = mb.split()[3]
        mb = mb.convert('L').convert('RGBA')
        mb.putalpha(a)
    boxes['multi'] = m.put(im, mb, (514, y + 14))
    boxes['shell'] = m.put(im, shell_btn(), (612, 944))
    m.otext(im, (657, 1046), '选鱼', 18, fill=(255, 245, 225), stroke=(40, 20, 6), sw=2)
    return boxes


# ---------- 目标面板 A：横条缩小 ----------
def panel_a(im, hit):
    p = v21.goal_strip(hit)
    p = p.resize((round(p.width * 0.8), round(p.height * 0.8)), Image.LANCZOS)
    return m.put(im, p, (226, 68))


# ---------- 目标面板 B：竖版放竿尖右侧 ----------
def panel_b(im, hit, level=1, exp='1/20'):
    W_, H_ = 132, 300
    p = v21.nine(_clean_goal(), (W_, H_), l=30, t=38, r=24, b=24)
    d = ImageDraw.Draw(p)
    m.otext(p, (W_ // 2, 21), '今日目标', 18, fill=(70, 52, 30), stroke=(232, 236, 214), sw=1)
    koi = v21.GOAL.crop((36, 40, 84, 98)).resize((40, 48), Image.LANCZOS)
    p.alpha_composite(koi, (10, 42))
    m.otext(p, (88, 54), f'等级 {level}', 16, fill=(70, 52, 30), stroke=(240, 232, 214), sw=1)
    bar = v21.GOAL.crop((98, 100, 188, 118)).resize((62, 12), Image.LANCZOS)
    p.alpha_composite(bar, (56, 72))
    m.otext(p, (88, 94), exp, 14, fill=(70, 52, 30), stroke=(240, 232, 214), sw=1)
    d.line([(10, 110), (W_ - 10, 110)], fill=(176, 150, 112, 255), width=2)
    m.otext(p, (W_ // 2, 126), f'本轮目标 {sum(hit)}/3', 16, fill=(70, 52, 30), stroke=(240, 232, 214), sw=1)
    cards = [(20, 73, 82, 134), (118, 73, 181, 134), (216, 73, 279, 134)]
    y = 142
    for (x0, y0, x1, y1), h in zip(cards, hit):
        c = v21.MARKET.crop((x0, y0, x1, y1)).resize((46, 45), Image.LANCZOS)
        if h:
            c.alpha_composite(m.rounded(Image.new('RGBA', c.size, (0, 0, 0, 120)), 6))
            ck = m.CHECK.resize((34, 29), Image.LANCZOS)
            c.alpha_composite(ck, (6, 8))
        p.alpha_composite(c, ((W_ - 46) // 2, y))
        y += 50
    return m.put(im, p, (580, 120))


def _clean_goal():
    g = v21.GOAL.copy()
    bar = g.crop((60, 6, 66, 36)).resize((240, 30))
    g.alpha_composite(bar, (62, 6))
    body = g.crop((96, 44, 100, 56)).resize((292, 96))
    g.alpha_composite(body, (10, 40))
    return g


def level_pill(level=1, exp='1/20'):
    """C/D：等级细条 = 照倒计时那条暗色六边形底 + 黄字（现役倒计时同款），左放今日目标鱼图标。"""
    W_, H_ = 232, 40
    p = Image.new('RGBA', (W_, H_), (0, 0, 0, 0))
    ImageDraw.Draw(p).polygon([(12, 0), (W_ - 12, 0), (W_, H_ // 2), (W_ - 12, H_), (12, H_), (0, H_ // 2)],
                              fill=(36, 30, 70, 200))
    koi = v21.GOAL.crop((36, 40, 84, 98)).resize((28, 34), Image.LANCZOS)
    p.alpha_composite(koi, (14, 3))
    m.otext(p, (48, 21), f'等级 {level}', 19, fill=(246, 214, 110), stroke=(30, 20, 10), sw=1, anchor='lm')
    bar = v21.GOAL.crop((98, 100, 188, 118)).resize((64, 13), Image.LANCZOS)
    p.alpha_composite(bar, (116, 14))
    m.otext(p, (186, 21), exp, 16, fill=(246, 214, 110), stroke=(30, 20, 10), sw=1, anchor='lm')
    return p


def _cards(hit, size):
    out = []
    for (x0, y0, x1, y1), h in zip([(20, 73, 82, 134), (118, 73, 181, 134), (216, 73, 279, 134)], hit):
        c = v21.MARKET.crop((x0, y0, x1, y1)).resize((size, size), Image.LANCZOS)
        if h:
            c.alpha_composite(m.rounded(Image.new('RGBA', c.size, (0, 0, 0, 120)), 6))
            ck = m.CHECK.resize((round(size * 0.72), round(size * 0.62)), Image.LANCZOS)
            c.alpha_composite(ck, ((size - ck.width) // 2, (size - ck.height) // 2))
        out.append(c)
    return out


def target_col(hit):
    """C：目标鱼 3 格竖排（现役面板九宫格），放右侧竿尖外。"""
    W_, H_ = 80, 232
    p = v21.nine(_clean_goal(), (W_, H_), l=24, t=38, r=20, b=20)
    m.otext(p, (W_ // 2, 20), f'目标 {sum(hit)}/3', 16, fill=(70, 52, 30), stroke=(232, 236, 214), sw=1)
    y = 44
    for c in _cards(hit, 56):
        p.alpha_composite(c, ((W_ - 56) // 2, y))
        y += 62
    return p


def target_row(hit):
    """D：目标鱼 3 格横排，贴在甲板鱼篓右侧。"""
    W_, H_ = 178, 90
    p = v21.nine(_clean_goal(), (W_, H_), l=24, t=34, r=20, b=18)
    m.otext(p, (W_ // 2, 18), f'本轮目标 {sum(hit)}/3', 16, fill=(70, 52, 30), stroke=(232, 236, 214), sw=1)
    x = 12
    for c in _cards(hit, 48):
        p.alpha_composite(c, (x, 36))
        x += 54
    return p


def chrome(im, variant, hit=(True, False, False), coin=None, bait=None):
    m.title_bar(im, coin=coin, bait=bait)
    page_title(im)
    m.put(im, m.C['timer'], (12, 116), r=10)
    m.put(im, m.C['info'], (664, 70), r=8)
    icons_y = (400, 488)
    if variant == 'A':
        b = panel_a(im, hit)
        m.tag_mock(im, b, '拼装 A：横条缩小')
    elif variant == 'B':
        b = panel_b(im, hit)
        m.tag_mock(im, b, '拼装 B')
        icons_y = (440, 528)   # 竖版占到 y≈420，右侧两个入口下移
    else:
        lp = m.put(im, level_pill(), (164, 117))
        m.tag_mock(im, lp, '拼装：等级细条')
        if variant == 'C':
            b = m.put(im, target_col(hit), (630, 124))
            m.tag_mock(im, b, '拼装 C')
            icons_y = (380, 468)
        else:
            b = m.put(im, target_row(hit), (488, 846))
            m.tag_mock(im, b, '拼装 D')
    m.put(im, m.C['btn_pack'], (652, icons_y[0]), scale=0.72)
    m.put(im, m.C['btn_rod'], (650, icons_y[1]), scale=0.72)
    m.tab_bar(im)
    return b


def tag_strip(im, boxes):
    for k, v in boxes.items():
        if k != 'cast':
            m.tag_mock(im, v, '拼装')
    m.tag_mock(im, boxes['cast'], '拼装：第二行消耗')


def idle(variant):
    im = m.storyboard('01_进入待机.png')
    chrome(im, variant)
    tag_strip(im, cast_strip(im, multi='X1', count=1))
    notes = [
        ('③ 标题「钓鱼大师」照大富翁「航海之路」：左上大字，倒计时挪到标题下，不加描述', (20, 300), 230),
        ('② 鱼饵持有数只在顶栏资源位（同大富翁骰子 / 福箱钥匙）；每竿消耗写在开钓按钮第二行「鱼饵 1」，切 X5 / X10 变 5 / 10', (20, 620), 280),
        ('① 倍数按钮小一号，贴在开钓右边当辅助按钮', (20, 760), 280),
        ('② 选鱼 = 大富翁右侧特殊道具按钮样式（暗底圆 + 道具 + 红色数量角标），换海螺图标', (360, 820), 330),
    ]
    arrows = [((200, 300), (120, 104)), ((316, 660), (354, 1100)), ((316, 790), (540, 1066)), ((560, 880), (650, 960))]
    if variant == 'A':
        notes.insert(0, ('④A 横条缩小到 80%，放标题右侧，底边 y≈154，竿尖 y≈195 不挡', (300, 230), 300))
        arrows.insert(0, ((420, 230), (420, 156)))
    elif variant == 'B':
        notes.insert(0, ('④B 竖版：等级在上、三条目标鱼竖排，放竿尖右侧空白；右侧两个入口下移 40', (250, 470), 300))
        arrows.insert(0, ((560, 480), (600, 380)))
    elif variant == 'C':
        notes.insert(0, ('④C【推荐】等级做成细条放倒计时右边，目标鱼 3 格竖排在右侧竿尖外。竿 / 线 / 浮漂周围完全空出来；顶部信息集中在左上一组；不和底部按钮、鱼篓抢位置', (250, 470), 300))
        arrows.insert(0, ((560, 480), (660, 360)))
    else:
        notes.insert(0, ('④D 等级细条同 C，目标鱼 3 格贴在鱼篓右边：鱼入篓时旁边打勾，反馈最直接；但要等「出鱼入篓」动画做出来才有这个效果（现在收线后直接弹结果、自动钓鱼也跳过动画），且底部区域更挤', (250, 470), 300))
        arrows.insert(0, ((560, 600), (570, 846)))
    m.save(im, f'v22_01{variant}_主界面待机', notes,
           post=lambda x: [m.arrow(x, a, b) for a, b in arrows])


def auto_running(variant):
    im = m.storyboard('03_等待.png')
    chrome(im, variant, hit=(True, True, False), coin=126, bait=36)
    tag_strip(im, cast_strip(im, multi='X10', count=1, btn_text='停止自动', auto=True, multi_grey=True))
    m.save(im, f'v22_03{variant}_自动钓鱼进行中', [
        ('最高档竿才有左边「自动」；自动中开钓按钮变「停止自动」，每条消耗 1 鱼饵，倍数按钮置灰', (230, 700), 330),
    ])


if __name__ == '__main__':
    os.makedirs(m.OUT, exist_ok=True)
    for v in ('A', 'B', 'C', 'D'):
        idle(v)
        auto_running(v)
