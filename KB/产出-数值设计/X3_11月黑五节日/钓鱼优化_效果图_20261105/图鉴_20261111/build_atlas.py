"""钓鱼 3749 · 图鉴页效果图（2026-11-11）。用户：「图鉴的效果图好像还没看到，可以看看」（leader 7f 转）。

底图 = 现役钓鱼图鉴页实机截图（AIDocs/fishing-game/resource-cleanup-20261020/runtime/screenshots/03-atlas-*.png，1080×1920），
只换「按现行配置会变的内容」，结构、底板、按钮、字号沿用现役：
1. 渔场页签：只剩「幽蓝深渊」一个（bfeb384437b 只留 21760002；页签按配置生成，一个渔场就一个页签）。
2. 鱼格：幽蓝深渊 32 种按 DisplayOrder 排（图标 = 各鱼 Item.DKIcon 的真实贴图）；已钓到显示鱼，未钓到显示问号占位（现役 Item/None，拼装示意）。
3. 收集进度 x/32；里程碑条 10 档（集 2/4/6/8/12/16/20/22/24/28 种，e6fddceae19）：万能传奇信物 52003 共 30、纪念卡 180112 共 6，
   格子沿用现役奖励格（金框 + 右下数量）；条子横向可滑，展开图把 10 档全列出来。
4. 首次钓到返饵：右页鱼图右上的礼包 = 该鱼 FirstRewardID，普通 3 / 稀有 5 / 史诗 10 / 传说 20 鱼饵（= ActivationBaitCount）。
用法：python -X utf8 build_atlas.py → out/atlas_*.png
"""
import io
import os
import sys

from PIL import Image, ImageDraw, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
V1 = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(V1, 'v2_20261109'))
import build_v2 as m  # noqa: E402

m.OUT = os.path.join(HERE, 'out')
RES = r'C:\x3-project\client'
SHOT = m.rgba(r'C:\x3-project\AIDocs\fishing-game\resource-cleanup-20261020\runtime\screenshots\03-atlas-112422474651.png')
ICONS = r'E:\X3FishingIncr_20261110\atlas_icons.tsv'
CARD = m.rgba(r'E:\X3FishingIncr_20261110\atlas_assets\card_180112.png')
PAGE = (251, 237, 208, 255)          # 书页米色底（截图实测，左右页相同）
GOLD_BG = m.rgba(os.path.join(RES, 'Assets', 'Res', 'UI', 'Spirits', 'CommonNew', 'img_cm_bg_iconkuang_gold.png'))  # DK_Bg_CM_Item4
INK = (92, 58, 30)


def load_fish():
    rows = [l.split('\t') for l in io.open(ICONS, encoding='utf-8').read().strip().split('\n')]
    fish = [r for r in rows if not r[0].startswith('item')]
    token = next(r for r in rows if r[0] == 'item52003')
    return fish, m.rgba(os.path.join(RES, token[4].replace('/', os.sep)))


FISH, TOKEN = load_fish()
QUALITY = {'1': ('普通', 3), '2': ('稀有', 5), '3': ('史诗', 10), '4': ('传说', 20)}
MILESTONES = [(2, [('t', 2)]), (4, [('t', 2)]), (6, [('t', 3)]), (8, [('t', 3)]), (12, [('t', 4)]),
              (16, [('c', 2)]), (20, [('t', 5)]), (22, [('t', 5)]), (24, [('c', 2)]), (28, [('c', 2), ('t', 6)])]
# 28 种档：69ba4b9ea94 起纪念卡 DisplayOrder=1（0d / leader 11-11 定），条子露卡；信物×6 领奖时一起到账


def fish_icon(r, size):
    return m.rgba(os.path.join(RES, r[4].replace('/', os.sep))).resize((size, size), Image.LANCZOS)


def card_frame():
    """现役鱼格：取「秋刀鱼」格，用格子上沿的蓝色纵向渐变铺满内框，抹掉原鱼（保留外框、圆角、阴影）。"""
    c = SHOT.crop((112, 1140, 268, 1292))
    # 右上角是红点（未领首钓奖励），用左上角镜像盖掉，红点按状态另贴
    corner = c.crop((0, 0, 40, 40)).transpose(Image.FLIP_LEFT_RIGHT)
    c.paste(corner, (c.width - 40, 0))
    inner = (8, 8, 148, 144)
    top = SHOT.getpixel((190, 1152))
    bot = SHOT.getpixel((190, 1280))
    g = m.vgrad((inner[2] - inner[0], inner[3] - inner[1]), top[:3], bot[:3])
    c.alpha_composite(g, inner[:2])
    return c


FRAME = card_frame()


DOT = SHOT.crop((240, 548, 276, 586))   # 现役红点（鲭鱼格右上）


def fish_card(r, caught, dot=False):
    c = FRAME.copy()
    if caught:
        ic = fish_icon(r, 128)
        c.alpha_composite(ic, ((c.width - 128) // 2, (c.height - 128) // 2))
    else:
        m.otext(c, (c.width // 2, c.height // 2), '?', 86, fill=(170, 190, 235), stroke=(30, 40, 90), sw=4)
    if dot:
        c.alpha_composite(DOT, (c.width - DOT.width, 0))
    return c


def reward_cell(kind, num, size=75):
    """现役里程碑奖励格：取截图第 1 格（金框），内芯换成信物 / 纪念卡，右下写数量。"""
    cell = GOLD_BG.resize((size, size), Image.LANCZOS)   # 现役 ItemUnitView：品质底 + 图标 + 右下数量
    src = TOKEN if kind == 't' else CARD
    ic = src.resize((size - 10, size - 10), Image.LANCZOS)
    cell.alpha_composite(ic, (5, 5))
    m.otext(cell, (size - 8, size - 10), f'x{num}', 15, fill=(255, 255, 255), stroke=(30, 20, 10), sw=2, anchor='rm')
    return cell


def node(n, reached, size=48):
    """里程碑节点：截图里的圆形数字节点（4 / 8 …），抹数字后重写。"""
    src = SHOT.crop((123, 1602, 171, 1650)).resize((size, size), Image.LANCZOS)
    d = ImageDraw.Draw(src)
    d.ellipse((9, 9, size - 9, size - 9), fill=(214, 186, 132, 255) if reached else (196, 176, 140, 255))
    m.otext(src, (size // 2, size // 2), str(n), 22, fill=INK, stroke=(255, 245, 225), sw=0)
    return src


def milestone_strip(caught, width=None, start_x=0):
    spacing = 110
    w = width or (60 + spacing * len(MILESTONES))
    s = Image.new('RGBA', (w, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    y_bar = 118
    d.line([(10, y_bar), (w - 10, y_bar)], fill=(110, 76, 44, 255), width=9)
    reached_x = 10
    for i, (n, rewards) in enumerate(MILESTONES):
        x = 47 + start_x + spacing * i
        if caught >= n:
            reached_x = x
    d.line([(10, y_bar), (reached_x, y_bar)], fill=(132, 200, 66, 255), width=9)
    for i, (n, rewards) in enumerate(MILESTONES):
        x = 47 + start_x + spacing * i
        # 现役 MilestoneWidget 只有一个 ItemUnitView：Refresh(rewardID) 只显示奖励组第 1 项（DisplayOrder 最小）
        cells = [reward_cell(k, v) for k, v in rewards[:1]]
        cw = 75 * len(cells) + 6 * (len(cells) - 1)
        cx = x - cw // 2
        for c in cells:
            s.alpha_composite(c, (cx, 6))
            cx += 81
        nd = node(n, caught >= n)
        s.alpha_composite(nd, (x - nd.width // 2, y_bar - nd.height // 2))
    return s


def left_page(im, caught_n):
    # 页签：只留「幽蓝深渊」（选中态用现役选中页签底，第二个页签位置抹成页底）
    tab_sel = SHOT.crop((72, 448, 278, 512))
    m.cover(im, (72, 440, 500, 520), color=PAGE)
    t = tab_sel.copy()
    m.cover(t, (40, 14, 190, 52), src_box=(10, 20, 30, 44), src=tab_sel)
    m.otext(t, (103, 32), '幽蓝深渊', 30, fill=(255, 255, 255), stroke=(40, 60, 90), sw=3)
    im.alpha_composite(t, (72, 448))
    # 鱼格 4 行 × 2 列（可上下滑），按 DisplayOrder
    m.cover(im, (100, 540, 500, 1345), color=PAGE)
    xs, ys = (112, 322), (548, 743, 938, 1133)
    for k in range(8):
        r = FISH[k]
        caught = k < caught_n
        x, y = xs[k % 2], ys[k // 2]
        im.alpha_composite(fish_card(r, caught, dot=caught and k in (1, 4)), (x, y))
        if k == 0:
            ImageDraw.Draw(im).rounded_rectangle((x - 10, y - 8, x + 166, y + 160), 10, outline=(255, 214, 90, 255), width=5)
        m.otext(im, (x + 78, y + 172), r[2] if caught else '？？？', 26, fill=INK, stroke=(255, 245, 225), sw=0)
    # 收集进度
    m.cover(im, (200, 1450, 400, 1500), color=PAGE)
    m.otext(im, (295, 1474), f'{caught_n}/32', 34, fill=INK, stroke=(255, 245, 225), sw=0)
    # 里程碑条（视口 x 85~505，横滑）
    m.cover(im, (80, 1505, 510, 1665), color=PAGE)
    strip = milestone_strip(caught_n)
    view = strip.crop((0, 0, 425, 150))
    im.alpha_composite(view, (82, 1512))


def right_page(im, r, caught):
    # 大图：圆盘里换成选中鱼
    d = ImageDraw.Draw(im)
    d.ellipse((618, 482, 950, 814), fill=(98, 50, 18, 255))
    big = fish_icon(r, 300)
    im.alpha_composite(big, (634, 498))
    # 名字 / 品质 / 描述
    m.cover(im, (640, 878, 930, 922), color=(109, 78, 51, 255))
    m.otext(im, (784, 900), r[2], 34, fill=(255, 245, 225), stroke=(70, 40, 20), sw=3)
    q, bait = QUALITY[r[1]]
    m.cover(im, (720, 963, 850, 997), src_box=(705, 965, 715, 995))
    m.otext(im, (784, 980), q, 26, fill=(255, 255, 255), stroke=(140, 60, 10), sw=2)
    m.cover(im, (585, 1015, 985, 1130), color=PAGE)
    m.otext(im, (590, 1040), '把一粒沙磨成传家宝的工匠。', 27, fill=INK, stroke=(255, 245, 225), sw=0, anchor='lm')
    return bait


def page():
    im = SHOT.copy()
    left_page(im, 6)
    bait = right_page(im, FISH[0], True)
    m.tag_mock(im, (100, 540, 500, 1345), '配置驱动：幽蓝深渊 32 种')
    m.tag_mock(im, (82, 1505, 507, 1662), '拼装：里程碑 10 档（横滑）')
    m.tag_mock(im, (900, 470, 1000, 560), f'首钓返饵 x{bait}')
    return im


def strip_page():
    """展开：10 档里程碑全列（同现役奖励格 + 节点样式），用于对数。"""
    s = milestone_strip(6)
    W_ = s.width + 80
    out = Image.new('RGBA', (W_, 385), PAGE)
    m.otext(out, (W_ // 2, 40), '收集进度 · 里程碑 10 档全列（e6fddceae19；当前 6/32）', 30, fill=INK, stroke=(255, 245, 225), sw=0)
    out.alpha_composite(s, (40, 80))
    d = ImageDraw.Draw(out)
    f = m.nf(20)
    d.text((40, 250), '合计：万能传奇信物 52003 ×30、纪念卡 180112 ×6（16 / 24 / 28 种各 2 张）。28 种档实发信物 ×6 + 纪念卡 ×2。', font=f, fill=INK)
    d.text((40, 282), '每档只有一个奖励格，只显示奖励组第 1 项；28 种档已把纪念卡 DisplayOrder 调到 1（69ba4b9ea94），', font=f, fill=(170, 40, 30))
    d.text((40, 310), '条子上露「纪念卡×2」，信物×6 领奖时一起到账。', font=f, fill=(170, 40, 30))
    d.text((40, 342), '首次钓到每种鱼返鱼饵：普通 3 / 稀有 5 / 史诗 10 / 传说 20（幽蓝深渊 12/12/6/2 种，单场合计 196）。', font=f, fill=INK)
    return out


def fish_list_page():
    """幽蓝深渊 32 种全表（已钓到 / 未钓到两态示意 + 首钓返饵）。"""
    cols, cw, ch = 8, 130, 190
    out = Image.new('RGBA', (cols * cw + 40, 4 * ch + 90), PAGE)
    m.otext(out, (out.width // 2, 36), '幽蓝深渊 32 种（按 DisplayOrder；前 6 种示意已钓到）', 28, fill=INK, stroke=(255, 245, 225), sw=0)
    for k, r in enumerate(FISH):
        x, y = 20 + (k % cols) * cw, 70 + (k // cols) * ch
        c = fish_card(r, k < 6).resize((110, 108), Image.LANCZOS)
        out.alpha_composite(c, (x + 10, y))
        m.otext(out, (x + 65, y + 128), r[2], 19, fill=INK, stroke=(255, 245, 225), sw=0)
        q, bait = QUALITY[r[1]]
        m.otext(out, (x + 65, y + 156), f'{q} · 首钓饵 {bait}', 16, fill=(150, 90, 40), stroke=(255, 245, 225), sw=0)
    return out


if __name__ == '__main__':
    os.makedirs(m.OUT, exist_ok=True)
    im = page()
    im.convert('RGB').save(os.path.join(m.OUT, 'atlas_01_图鉴页_无批注.png'))
    m.save(im, 'atlas_01_图鉴页', [
        ('只剩「幽蓝深渊」一个渔场页签（只开 21760002）；鱼格按配置 32 种，已钓到显示鱼、未钓到显示问号', (560, 1180), 430),
        ('里程碑 10 档：集 2/4/6/8/12/16/20/22/24/28 种，奖励信物 / 纪念卡，横向可滑（全列见下图）', (560, 1340), 430),
        ('鱼图右上礼包 = 首次钓到返饵（该鱼普通档 3 饵）', (560, 1500), 430),
    ])
    strip_page().convert('RGB').save(os.path.join(m.OUT, 'atlas_02_里程碑10档全列.png'))
    fish_list_page().convert('RGB').save(os.path.join(m.OUT, 'atlas_03_幽蓝深渊32种.png'))
    print('done')
