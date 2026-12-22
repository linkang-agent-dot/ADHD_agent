"""钓鱼 3749 · 界面效果图 v2.1（2026-11-10）。在 v2 脚本基础上只改用户 11-10 反馈的 4 点，其余沿用 v2。

用户反馈（leader 转）→ 本版改法：
1. 道具数量不用文字写 → 福箱/大富翁那种「道具格 + 右下角数量」= 现役 ItemUnitView：
   底框 = 道具表 DKBackground 实图（鱼饵 img_cm_bg_Purple、海螺 img_cm_bg_iconkuang_gold），图标 = 道具 DKIcon 实图
   （FishingBait.png / 151104011.png），数量字样照结果页 ItemUnitView 实机帧（白字黑描边、右下）。
2. ×5/×10 → 大富翁（周年巡航·航海之路）现役倍数按钮「X2」，放在「开始钓鱼」右侧；最高档竿的「自动」也照大富翁放左侧。
   素材 = KB/产出-数值设计/X3_周年庆/_实机巡检_W1/102806_大富翁·凌霜.png 实机截图裁片（1080 宽 ×2/3）。
3. 鱼饵下面那个道具 = 海螺（AssistanceItemID 9201071，「指定鱼」道具）：点它开选鱼窗 UiFishSelect，花 1 个海螺指定
   下一竿第一条必出选中的鱼（服务端 SetWantedFish / GenerateCatch 第 1 条替换）。作用明确 → 保留，格子下加小字「选鱼」。
4. 右上「今日目标」「本轮目标鱼」挡竿 → 合成一块横条、缩小，挪到顶栏下、倒计时右边（y≤178）；
   运镜底图竿尖在 y≈195（待机）/ 228（等待），浮漂 y≈455，竿 / 线 / 浮漂完整露出。
用法：python -X utf8 build_v21.py → out/v21_0N_*.png + _无批注.png
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
V1 = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(V1, 'v2_20261109'))
import build_v2 as m  # noqa: E402

m.OUT = os.path.join(HERE, 'out')
CLIENT = m.CLIENT
SPR = os.path.join(CLIENT, r'Res\UI\Sprite\FishingGame')
FRAME_PURPLE = m.rgba(os.path.join(CLIENT, r'Res\UI\Spirits\CommonNew\img_cm_bg_Purple.png'))
FRAME_GOLD = m.rgba(os.path.join(CLIENT, r'Res\UI\Spirits\CommonNew\img_cm_bg_iconkuang_gold.png'))
ICON_BAIT = m.rgba(os.path.join(SPR, 'FishingBait.png'))
ICON_SHELL = m.rgba(os.path.join(SPR, '151104011.png'))
VOY = m.rgba(r'C:\ADHD_agent\KB\产出-数值设计\X3_周年庆\_实机巡检_W1\102806_大富翁·凌霜.png')
VOY_AUTO = VOY.crop((64, 1596, 174, 1704))
VOY_MULTI = VOY.crop((906, 1596, 1014, 1704))
GOAL = m.C['goal']          # 现役「今日目标」面板 310×143（11-05 实机帧）
MARKET = m.C['market']      # 现役「渔村市集」面板（取鱼卡）


# ---------- 1. ItemUnitView 道具格 ----------
def item_cell(frame, icon, count, size=60):
    t = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    t.alpha_composite(frame.resize((size, size), Image.LANCZOS))
    ic = icon.resize((round(size * 0.84), round(size * 0.84)), Image.LANCZOS)
    t.alpha_composite(ic, ((size - ic.width) // 2, (size - ic.height) // 2 - 2))
    m.otext(t, (size - 5, size - 10), str(count), 19, fill=(255, 255, 255), stroke=(20, 20, 30), sw=2, anchor='rm')
    return t


# ---------- 2. 大富翁倍数按钮 / 自动按钮 ----------
def multi_btn(text, size=70):
    b = VOY_MULTI.copy()
    # 用按钮内部无字的黄色竖条抹掉「X2」再写字
    strip = b.crop((14, 20, 20, 88)).resize((80, 68))
    b.alpha_composite(strip, (14, 20))
    m.otext(b, (b.width // 2, b.height // 2 + 1), text, 38 if len(text) <= 2 else 32,
            fill=(52, 34, 8), stroke=(255, 226, 90), sw=1)
    return b.resize((size, round(size * b.height / b.width)), Image.LANCZOS)


def auto_btn(on, size=70):
    b = VOY_AUTO.copy()
    if on:   # 自动进行中：现役无截图 → 叠现役勾选贴图示意（拼装）
        mk = m.AUTO_MARK.resize((46, 40), Image.LANCZOS)
        b.alpha_composite(mk, (b.width - 50, 2))
    return b.resize((size, round(size * b.height / b.width)), Image.LANCZOS)


def cast_strip(im, bait=29, shell=0, btn_text=None, auto=None, multi='X1', multi_grey=False):
    """底部操作条 v2.1：[自动(仅最高档竿)] [开始钓鱼] [倍数按钮] [鱼饵格] [海螺格·选鱼]。"""
    y = 1056
    boxes = {}
    dx = 0 if auto is not None else -40   # 非最高档竿没有「自动」，整排左移居中
    if auto is not None:
        boxes['auto'] = m.put(im, auto_btn(auto), (20, y + 2))
    btn = m.C['castbtn'].copy()
    if btn_text:
        m.cover(btn, (76, 14, 222, 62), src_box=(52, 14, 62, 62), src=m.C['castbtn'])
        m.otext(btn, (148, 39), btn_text, 34, fill=(255, 250, 235), stroke=(150, 60, 10), sw=3)
    boxes['cast'] = m.put(im, btn.resize((264, 68), Image.LANCZOS), (104 + dx, y + 4), r=30)
    mb = multi_btn(multi)
    if multi_grey:   # 自动进行中倍数不可点：置灰（同现役按钮禁用态做法，示意）
        a = mb.split()[3]
        mb = mb.convert('L').convert('RGBA'); mb.putalpha(a)
    boxes['multi'] = m.put(im, mb, (382 + dx, y + 2))
    boxes['bait'] = m.put(im, item_cell(FRAME_PURPLE, ICON_BAIT, bait), (482 + dx, y + 2))
    boxes['shell'] = m.put(im, item_cell(FRAME_GOLD, ICON_SHELL, shell), (560 + dx, y + 2))
    m.otext(im, (512 + dx, y + 72), '鱼饵', 15, fill=(255, 245, 225), stroke=(40, 20, 6), sw=2)
    m.otext(im, (590 + dx, y + 72), '选鱼', 15, fill=(255, 245, 225), stroke=(40, 20, 6), sw=2)
    return boxes


# ---------- 4. 合并后的目标横条 ----------
def nine(src, size, l=26, t=40, r=26, b=24):
    """九宫格拉伸现役面板（四角不变形）。"""
    W_, H_ = size
    sw, sh = src.size
    out = Image.new('RGBA', size)
    xs = [(0, l, 0, l), (l, sw - r, l, W_ - r), (sw - r, sw, W_ - r, W_)]
    ys = [(0, t, 0, t), (t, sh - b, t, H_ - b), (sh - b, sh, H_ - b, H_)]
    for sx0, sx1, dx0, dx1 in xs:
        for sy0, sy1, dy0, dy1 in ys:
            piece = src.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0), Image.LANCZOS)
            out.alpha_composite(piece, (dx0, dy0))
    return out


def goal_strip(hit=(True, False, False), level=1, exp='1/20'):
    g = GOAL.copy()
    # 抹掉标题文字与右上「⇄」（取标题栏左端无字段横向拉伸）
    bar = g.crop((60, 6, 66, 36)).resize((240, 30))
    g.alpha_composite(bar, (62, 6))
    # 抹掉正文（锦鲤 / 等级 / 进度条），只留米色底 + 边框，九宫格拉伸后不带残字
    body = g.crop((96, 44, 100, 56)).resize((292, 96))
    g.alpha_composite(body, (10, 40))
    W_, H_ = 486, 108
    p = nine(g, (W_, H_), l=30, t=38, r=24, b=24)
    split = 196
    d = ImageDraw.Draw(p)
    d.line([(split, 42), (split, H_ - 10)], fill=(176, 150, 112, 255), width=2)
    m.otext(p, (split // 2 + 4, 21), '今日目标', 20, fill=(70, 52, 30), stroke=(232, 236, 214), sw=1)
    m.otext(p, ((split + W_) // 2, 21), f'本轮目标鱼 {sum(hit)}/3', 20, fill=(70, 52, 30), stroke=(232, 236, 214), sw=1)
    koi = GOAL.crop((36, 40, 84, 98)).resize((50, 60), Image.LANCZOS)
    p.alpha_composite(koi, (14, 40))
    m.otext(p, (120, 58), f'等级 {level}', 18, fill=(70, 52, 30), stroke=(240, 232, 214), sw=1)
    barimg = GOAL.crop((98, 100, 188, 118)).resize((76, 15), Image.LANCZOS)
    p.alpha_composite(barimg, (80, 76))
    m.otext(p, (172, 84), exp, 15, fill=(70, 52, 30), stroke=(240, 232, 214), sw=1)
    cards = [(20, 73, 82, 134), (118, 73, 181, 134), (216, 73, 279, 134)]
    cx = split + 22
    for (x0, y0, x1, y1), h in zip(cards, hit):
        c = MARKET.crop((x0, y0, x1, y1)).resize((56, 55), Image.LANCZOS)
        if h:
            c.alpha_composite(m.rounded(Image.new('RGBA', c.size, (0, 0, 0, 120)), 6))
            ck = m.CHECK.resize((40, 34), Image.LANCZOS)
            c.alpha_composite(ck, ((56 - 40) // 2, (55 - 34) // 2))
        p.alpha_composite(c, (cx, 44))
        cx += 92
    return p


def chrome(im, hit=(True, False, False), coin=None, bait=None):
    m.title_bar(im, coin=coin, bait=bait)
    m.put(im, m.C['timer'], (12, 70), r=10)
    m.put(im, m.C['info'], (664, 70), r=8)
    b = m.put(im, goal_strip(hit), (166, 66))
    m.tag_mock(im, b, '拼装：两块合一（现役面板九宫格）')
    m.put(im, m.C['btn_pack'], (652, 400), scale=0.72)
    m.put(im, m.C['btn_rod'], (650, 488), scale=0.72)
    m.tab_bar(im)


def tag_strip(im, boxes):
    for k in ('multi', 'bait', 'shell'):
        m.tag_mock(im, boxes[k], '拼装')
    if 'auto' in boxes:
        m.tag_mock(im, boxes['auto'], '拼装')


# ---------------- 01 主界面待机 ----------------
def s01_idle():
    im = m.storyboard('01_进入待机.png')
    chrome(im, hit=(True, False, False))
    tag_strip(im, cast_strip(im, bait=29, shell=0, multi='X1'))
    m.save(im, 'v21_01_主界面待机', [
        ('④「今日目标」+「本轮目标鱼」合成一条、缩小，挪到顶栏下倒计时右边：竿、线、浮漂完整露出；去掉换渔场按钮（只剩幽蓝深渊）', (20, 300), 230),
        ('②倍数 = 大富翁现役「X2」按钮，放开始钓鱼右边；点一下切 X1→X5→X10，没买对应竿的档位点了提示去买竿', (20, 620), 280),
        ('①道具数量 = 道具格 + 右下角数量（现役 ItemUnitView，同福箱 / 大富翁）', (20, 760), 280),
        ('③「选鱼」= 海螺（指定鱼道具）：点开选鱼窗，花 1 个海螺让下一竿第一条必出选中的鱼（用来补本轮目标鱼 / 今日目标）', (20, 860), 280),
    ], post=lambda x: (m.arrow(x, (200, 300), (260, 182)), m.arrow(x, (316, 660), (378, 1058)),
                       m.arrow(x, (316, 790), (472, 1058)), m.arrow(x, (316, 910), (548, 1058))))


# ---------------- 03 自动钓鱼进行中 ----------------
def s03_auto_running():
    im = m.storyboard('03_等待.png')
    chrome(im, hit=(True, True, False), coin=126, bait=36)
    tag_strip(im, cast_strip(im, bait=36, shell=0, btn_text='停止自动', auto=True, multi='X10', multi_grey=True))
    m.save(im, 'v21_03_自动钓鱼进行中', [
        ('最高档竿才有左边「自动」（同大富翁）；打开后点开钓 = 一条一条连续钓、跳过动画，开钓按钮变「停止自动」', (230, 600), 330),
        ('每钓一条：鱼饵格 -1、目标鱼命中就打勾（这里 2/3）；自动进行中倍数按钮置灰不可点（每次固定 1 条）', (230, 760), 330),
    ], post=lambda x: (m.arrow(x, (240, 700), (58, 1058)),))


# ---------------- 05 手动单条结果页 ----------------
def s05_result_manual():
    im = m.storyboard('01_进入待机.png')
    chrome(im, hit=(True, False, False), coin=23, bait=28)
    cast_strip(im, bait=28, shell=0, multi='X10')
    m.dim(im)
    pop = m.result_popup(fish=[(None, 1, 2, '1.593 kg', True)], coins=[3, 20], point=2, extra=1, rod_text='（鱼竿 ×1.6）')
    b = m.put(im, pop, (38, 330))
    m.tag_mock(im, (b[0] + 250, b[1] + 112, b[2] - 120, b[1] + 250), '拼装：鱼币格')
    m.save(im, 'v21_05_收到物品_手动单条', [
        ('结果页同 v2：第 2 格钓鱼鱼币（Point × 鱼竿倍率，零头累计到下一批），第 3 格目标鱼命中奖励；集齐再多一格（按本轮档位给）', (24, 880), 330),
        ('×5/×10 一竿多条也逐条结算：集齐后剩下的鱼计入新一轮（11-10 定）', (380, 880), 300),
    ])


# ---------------- 06 自动钓鱼停下后的汇总结果页 ----------------
def s06_result_auto_summary():
    im = m.storyboard('03_等待.png')
    chrome(im, hit=(False, False, False), coin=344, bait=0)
    cast_strip(im, bait=0, shell=0, auto=True, multi='X10')
    m.dim(im)
    pop = m.result_popup(fish=[(m.C['koi_card'], 6, 12, '2.310 kg', False), (None, 8, 16, '1.593 kg', False),
                               (m.C['crab_card'], 1, 4, '0.882 kg', True)],
                         coins=[344], point=32, extra=32, rod_text='（鱼竿 ×2）', cont=False)
    b = m.put(im, pop, (38, 250))
    m.tag_mock(im, (b[0] + 30, b[1] + 112, b[2] - 30, b[1] + 345), '拼装：多格排布')
    m.save(im, 'v21_06_自动钓鱼汇总结果', [
        ('自动钓鱼停下（鱼饵用完 / 点停止）后只弹一次汇总：这一串钓到的鱼按种类各一格，奖励按道具合并', (24, 900), 330),
        ('汇总页没有「继续钓鱼」，只能关闭；本轮目标已集齐→换新一组，顶部 0/3', (380, 900), 300),
    ])


if __name__ == '__main__':
    os.makedirs(m.OUT, exist_ok=True)
    s01_idle()
    s03_auto_running()
    s05_result_manual()
    s06_result_auto_summary()
