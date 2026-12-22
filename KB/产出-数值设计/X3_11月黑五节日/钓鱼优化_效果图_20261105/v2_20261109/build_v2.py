"""钓鱼 3749 · 界面效果图 v2（2026-11-09）拼装脚本。只出图，不改工程。

对应讨论记录 §1 入口精简 / §5 出鱼→入篓→再弹获奖 / §6 鱼竿三档+一键全购 / §9 鱼币即积分+本轮目标鱼 /
§10~§12 人物左下+下方甲板放鱼篓 / §13 最高档改自动钓鱼（逐条、跳过动画）。

素材来源（全部是现役实机或工程现役资源，不重画）：
- 人物构图底图：../运镜分镜/0X_*.png（运镜方案 v2 定稿，1152×2048 → 720×1280）
- 现役 UI 裁片：../ref/st_idle.png st_market.png st_result.png now_bite.png（11-05 钓鱼实机录屏帧，720×1280）
- 组合礼包：../../钓鱼鱼竿权益_P2调研_20261105/_shots/comb_675.jpg（现役「超值1+1」UICombinationPack 实机截图）
- 目标鱼卡打勾：工程 FishingGame/P2/MiniGames/Public/Atlas/Public/PartX/SplashCheckIcon.png（UIActivityFishGame.prefab 里 check 节点用的就是它）
- 自动钓鱼开关：UIActivityFishGame.prefab FishingBtn3/AutoFishing 的 bg/img/mark 三张现役贴图，按 prefab 尺寸摆
- 游戏字体：工程 Res/UI/Font/P2Burbank.ttf（「开始钓鱼」同款粗体）
凡是现役没有、只能用现役同类控件换字拼出来的，图上统一打「拼装示意」角标。
用法：python -X utf8 build_v2.py → out/v2_0N_*.png（带批注）+ out/v2_0N_*_无批注.png
"""
import os

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
V1 = os.path.dirname(HERE)
REF = os.path.join(V1, 'ref')
SB = os.path.join(V1, '运镜分镜')
OUT = os.path.join(HERE, 'out')
SHOTS = os.path.join(os.path.dirname(V1), '钓鱼鱼竿权益_P2调研_20261105', '_shots')
CLIENT = r'C:\x3-project\client\Assets'
W, H = 720, 1280
GAME_FONT = os.path.join(CLIENT, r'Res\UI\Font\P2Burbank.ttf')
NOTE_FONT = r'C:\Windows\Fonts\msyh.ttc'
NOTE_FONT_B = r'C:\Windows\Fonts\msyhbd.ttc'
SHIFT = 120   # 运镜底图整体上移，让甲板 + 鱼篓落在底部操作条上方（底部操作条沿用 v1 A 版收成一条）


def gf(size):
    return ImageFont.truetype(GAME_FONT, size)


def nf(size, bold=False):
    return ImageFont.truetype(NOTE_FONT_B if bold else NOTE_FONT, size)


def rgba(p):
    return Image.open(p).convert('RGBA')


F_IDLE = rgba(os.path.join(REF, 'st_idle.png'))
F_MARKET = rgba(os.path.join(REF, 'st_market.png'))
F_RESULT = rgba(os.path.join(REF, 'st_result.png'))
F_BITE = rgba(os.path.join(REF, 'now_bite.png'))
CHECK = rgba(os.path.join(CLIENT, r'Res\UI\Sprite\FishingGame\P2\MiniGames\Public\Atlas\Public\PartX\SplashCheckIcon.png'))
AUTO_BG = rgba(os.path.join(CLIENT, r'Res\UI\Sprite\UIActvFlashSale\Images\CommonBgGradientGrey.png'))
AUTO_BOX = rgba(os.path.join(CLIENT, r'Res\UI\Sprite\FishingGame\P2\Atlas\Event\AllianceSportTaskBlack.png'))
AUTO_MARK = rgba(os.path.join(CLIENT, r'Res\UI\Sprite\FishingGame\P2\ResNew\Loading\Atlas\Tips\SplashCheckIcon.png'))
COMB = rgba(os.path.join(SHOTS, 'comb_675.jpg'))
POSTER = rgba(os.path.join(REF, 'AminaIndigoPosterV6.jpg'))

# ---------- 现役裁片（坐标与 v1 一致，来源 11-05 实机帧） ----------
C = {
    'topbar': F_IDLE.crop((0, 0, 720, 62)),
    'barpatch': F_IDLE.crop((300, 0, 370, 62)),
    'timer': F_IDLE.crop((15, 150, 160, 192)),
    'info': F_IDLE.crop((660, 95, 706, 141)),
    'goal': F_IDLE.crop((25, 222, 335, 365)),
    'market': F_MARKET.crop((20, 388, 340, 533)),
    'btn_pack': F_IDLE.crop((530, 330, 620, 445)),
    'btn_rod': F_IDLE.crop((626, 335, 718, 468)),
    'basket': F_IDLE.crop((52, 772, 138, 882)),
    'castbtn': F_IDLE.crop((210, 1012, 505, 1088)),
    'chip_bait': F_IDLE.crop((60, 942, 248, 998)),
    'chip_shell': F_IDLE.crop((266, 942, 452, 998)),
    'chip_tool': F_IDLE.crop((472, 942, 660, 998)),
    'tabbar': F_IDLE.crop((0, 1146, 720, 1280)),
    'tab_back': F_IDLE.crop((0, 1180, 112, 1262)),
    'tab_fish': F_IDLE.crop((240, 1148, 352, 1270)),     # 选中态
    'tab_bp': F_IDLE.crop((360, 1148, 472, 1270)),
    'tab_ex': F_IDLE.crop((478, 1148, 590, 1270)),
    'tab_supply': F_IDLE.crop((596, 1148, 708, 1270)),
    'result': F_RESULT.crop((38, 371, 681, 905)),
    'fishtile': F_RESULT.crop((298, 494, 420, 618)),
    'coinicon': F_IDLE.crop((376, 10, 424, 56)),           # 顶栏鱼币图标
    'rodicon': F_IDLE.crop((78, 1012, 155, 1090)),
    'koi_card': F_MARKET.crop((139, 459, 202, 523)),       # 市集鱼卡（锦鲤）
    'crab_card': F_MARKET.crop((42, 459, 104, 523)),       # 市集鱼卡（帝王蟹）
}


# ---------- 通用 ----------
def rounded(img, r=14):
    m = Image.new('L', img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, img.width - 1, img.height - 1), r, fill=255)
    out = img.copy()
    out.putalpha(Image.composite(img.split()[3], m, m) if img.mode == 'RGBA' else m)
    return out


def put(im, comp, xy, scale=1.0, r=None):
    c = comp
    if scale != 1.0:
        c = c.resize((max(1, round(c.width * scale)), max(1, round(c.height * scale))), Image.LANCZOS)
    if r:
        c = rounded(c, r)
    im.alpha_composite(c, (int(xy[0]), int(xy[1])))
    return (int(xy[0]), int(xy[1]), int(xy[0]) + c.width, int(xy[1]) + c.height)


def otext(im, xy, text, size, fill=(255, 255, 255), stroke=(70, 36, 10), sw=3, anchor='mm', font=None):
    ImageDraw.Draw(im).text(xy, text, font=font or gf(size), fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor)


def cover(im, box, src_box=None, src=None, color=None):
    """用现役贴图里同底色的一块盖掉旧字（换字前抹底）。"""
    if color is not None:
        ImageDraw.Draw(im).rectangle(box, fill=color)
        return
    patch = (src or im).crop(src_box).resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS)
    im.alpha_composite(patch, (box[0], box[1]))


def storyboard(name):
    sb = rgba(os.path.join(SB, name)).resize((W, H), Image.LANCZOS)
    out = Image.new('RGBA', (W, H))
    out.alpha_composite(sb.crop((0, SHIFT, W, H)), (0, 0))
    # 底部空出的 SHIFT 像素用甲板最后一段纵向拉伸补齐（会被页签栏盖住）
    tail = sb.crop((0, H - 40, W, H)).resize((W, SHIFT + 2))
    out.alpha_composite(tail, (0, H - SHIFT - 2))
    return out


def tag_mock(im, box, text='拼装示意'):
    """拼装示意角标：现役无截图的新控件。"""
    d = ImageDraw.Draw(im)
    d.rectangle(box, outline=(255, 210, 40, 255), width=2)
    f = nf(13, True)
    tw = d.textlength(text, font=f)
    x, y = box[2] - tw - 10, box[1] - 2
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle((x - 4, y - 16, x + tw + 6, y + 2), 5, fill=(255, 210, 40, 235))
    im.alpha_composite(ov)
    d.text((x, y - 15), text, font=f, fill=(60, 30, 0))


def note(im, text, xy, w=290, color=(190, 30, 40, 220)):
    d = ImageDraw.Draw(im)
    f = nf(16)
    lines, cur = [], ''
    for ch in text:
        if ch == '\n':
            lines.append(cur); cur = ''; continue
        if d.textlength(cur + ch, font=f) > w:
            lines.append(cur); cur = ch
        else:
            cur += ch
    lines.append(cur)
    h = 22 * len(lines) + 10
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle((xy[0], xy[1], xy[0] + w + 16, xy[1] + h), 8, fill=color,
                                         outline=(255, 255, 255, 220), width=2)
    im.alpha_composite(ov)
    for i, l in enumerate(lines):
        d.text((xy[0] + 8, xy[1] + 5 + 22 * i), l, font=f, fill=(255, 255, 255))


def arrow(im, p0, p1, color=(255, 236, 120, 235), width=4):
    import math
    d = ImageDraw.Draw(im)
    d.line([p0, p1], fill=color, width=width)
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    for s in (-0.5, 0.5):
        d.line([p1, (p1[0] - 16 * math.cos(ang + s), p1[1] - 16 * math.sin(ang + s))], fill=color, width=width)


def title_bar(im, title='钓鱼大师', coin=None, bait=None):
    """顶栏：现役条 + 抹掉「酒馆活动」「Fps」后写钓鱼活动组名（ActvGroup 178 = 钓鱼大师）。"""
    im.alpha_composite(C['topbar'], (0, 0))
    im.alpha_composite(C['barpatch'], (170, 0))
    im.alpha_composite(C['barpatch'], (230, 0))
    im.alpha_composite(C['topbar'].crop((300, 0, 370, 62)).resize((168, 62)), (6, 0))
    otext(im, (20, 31), title, 30, fill=(255, 240, 210), stroke=(60, 30, 10), sw=2, anchor='lm')
    # 顶栏资源数：鱼币（左）/ 鱼饵（右），按画面状态换数
    for val, box in ((coin, (470, 18, 538, 46)), (bait, (606, 18, 662, 46))):
        if val is None:
            continue
        cover(im, box, src_box=(box[0] - 14, box[1], box[0] - 8, box[3]))
        otext(im, (box[2] - 2, 32), str(val), 22, fill=(255, 255, 255), stroke=(30, 20, 10), sw=2, anchor='rm')


def blank_tab(src):
    """现役未选中页签去掉文字（取同页签文字上方的底色条盖住文字区）。"""
    t = src.copy()
    strip = t.crop((8, 66, 104, 80)).resize((96, 36))
    t.alpha_composite(strip, (8, 82))
    return t


def tab_bar(im):
    """钓鱼活动组 178 的页签：钓鱼大师 / 图鉴 / 排行 / 鱼币兑换 / 钓鱼战令 / 每日补给（第 6 个在右侧横滑露出半个）。
    钓鱼大师/鱼币兑换/钓鱼战令/每日补给 = 现役页签原样；图鉴/排行 = 现役页签换字，图标沿用主页签图占位（mr_df：页签图标待美术）。"""
    im.alpha_composite(C['tabbar'], (0, 1146))
    strip = C['tabbar'].crop((0, 120, 720, 134)).resize((720, 134))
    im.alpha_composite(strip, (0, 1146))
    im.alpha_composite(C['tab_back'], (0, 1180))
    icon = C['tab_fish'].crop((14, 8, 98, 86))
    base_unsel = blank_tab(C['tab_bp'])
    mock = []
    xs = [122, 222, 322, 422, 522, 622]
    for x, key in zip(xs, ['tab_fish', '图鉴', '排行', 'tab_ex', 'tab_bp', 'tab_supply']):
        if key.startswith('tab_'):
            put(im, C[key], (x, 1148), scale=0.9)
        else:
            t = base_unsel.copy()
            cover(t, (14, 6, 98, 84), src_box=(4, 2, 12, 10), src=base_unsel)
            t.alpha_composite(icon.resize((84, 78)), (14, 8))
            otext(t, (56, 100), key, 22, fill=(255, 245, 225), stroke=(40, 20, 6), sw=2)
            mock.append(put(im, t, (x, 1148), scale=0.9))
    for b in mock:
        tag_mock(im, b, '拼装')
    return mock


def target_panel(hit=(True, False, False), scale=0.82):
    """「本轮目标鱼 x/3」= 现役渔村市集面板换标题 + 三张鱼卡；命中的卡压暗 + 打勾（卡片 cover+check，同 FishingGameCardWidget.Bind hit）。"""
    p = C['market'].copy()
    cover(p, (96, 38, 214, 64), src_box=(36, 40, 56, 62), src=C['market'])
    otext(p, (160, 51), f'本轮目标鱼 {sum(hit)}/3', 22, fill=(92, 58, 26), stroke=(250, 240, 220), sw=1)
    cards = [(22, 75, 80, 132), (120, 75, 179, 132), (218, 75, 277, 132)]
    for (x0, y0, x1, y1), h in zip(cards, hit):
        if h:
            ov = Image.new('RGBA', (x1 - x0, y1 - y0), (0, 0, 0, 120))
            p.alpha_composite(rounded(ov, 6), (x0, y0))
            ck = CHECK.resize((48, 41), Image.LANCZOS)
            p.alpha_composite(ck, (x0 + (x1 - x0 - 48) // 2, y0 + (y1 - y0 - 41) // 2))
    return p.resize((round(p.width * scale), round(p.height * scale)), Image.LANCZOS)


def auto_toggle(checked=True):
    """FishingBtn3/AutoFishing：prefab 180×95（×2/3 = 120×63），bg 拉伸、img 40×40 在左、mark 48×48、txt1「自动钓鱼」。"""
    s = 2 / 3
    w, h = round(180 * s), round(95 * s)
    t = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    bg = AUTO_BG.resize((w, h))
    t.alpha_composite(rounded(bg, 10))
    box = AUTO_BOX.resize((round(40 * s), round(40 * s)))
    bx, by = round(w / 2 - 65 * s - box.width / 2), (h - box.height) // 2
    t.alpha_composite(box, (bx, by))
    if checked:
        mk = AUTO_MARK.resize((round(48 * s), round(41 * s)))
        t.alpha_composite(mk, (bx + (box.width - mk.width) // 2, by + (box.height - mk.height) // 2 - 2))
    otext(t, (round(w / 2 + 25 * s), h // 2), '自动钓鱼', 19, fill=(255, 255, 255), stroke=(30, 30, 30), sw=2)
    return t


def cast_strip(im, bait=29, btn_text=None, auto=None):
    """底部操作条（沿用 v1 A 版收成一条）：鱼饵 / 海螺 芯片 + 开始钓鱼大按钮 + 倍数芯片；最高档竿多一个自动钓鱼开关。"""
    y = 1040
    boxes = []
    chip = C['chip_bait'].copy()
    cover(chip, (98, 16, 146, 42), src_box=(76, 18, 90, 40), src=C['chip_bait'])
    otext(chip, (122, 29), f'x{bait}', 22, fill=(60, 40, 25), stroke=(245, 236, 215), sw=1)
    boxes.append(put(im, chip, (16, y + 22), scale=0.62))
    boxes.append(put(im, C['chip_shell'], (16, y + 62), scale=0.62))
    btn = C['castbtn'].copy()
    if btn_text:
        cover(btn, (76, 14, 222, 62), src_box=(52, 14, 62, 62), src=C['castbtn'])
        otext(btn, (148, 39), btn_text, 34, fill=(255, 250, 235), stroke=(150, 60, 10), sw=3)
    boxes.append(put(im, btn, (212, y + 22), r=34))
    if auto is None:
        boxes.append(put(im, C['chip_tool'], (586, y + 42), scale=0.62))
    else:
        boxes.append(put(im, C['chip_tool'], (586, y + 72), scale=0.55))
        tg = auto_toggle(auto)
        b = put(im, tg, (586, y + 4))
        tag_mock(im, b, '拼装')
        boxes.append(b)
    return boxes


def chrome(im, hit=(True, False, False), coin=None, bait=None):
    """主界面公共部分：顶栏 / 倒计时 / 今日目标 / 本轮目标鱼 / 右侧成就礼包 + 精品鱼竿特卖 / 甲板鱼篓 / 页签。"""
    title_bar(im, coin=coin, bait=bait)
    put(im, C['timer'], (12, 70), r=10)
    put(im, C['info'], (664, 70), r=8)
    put(im, C['goal'], (430, 128), scale=0.88, r=12)
    tp = target_panel(hit, scale=0.88)
    b = put(im, tp, (426, 262))
    tag_mock(im, b, '拼装示意（新面板，现役无截图）')
    put(im, C['btn_pack'], (652, 400), scale=0.72, r=None)
    put(im, C['btn_rod'], (650, 488), scale=0.72, r=None)
    tab_bar(im)


def save(im, name, notes, post=None):
    os.makedirs(OUT, exist_ok=True)
    clean = im.copy()
    if post:
        post(im)   # 批注层（箭头等）只画在带批注版
    for text, xy, *w in notes:
        note(im, text, xy, *(w or []))
    im.convert('RGB').save(os.path.join(OUT, f'{name}.png'))
    clean.convert('RGB').save(os.path.join(OUT, f'{name}_无批注.png'))
    print('saved', name)


# ---------------- 01 主界面待机 ----------------
def s01_idle():
    im = storyboard('01_进入待机.png')
    chrome(im, hit=(True, False, False))
    cast_strip(im, bait=29)
    save(im, 'v2_01_主界面待机', [
        ('§1 图鉴 / 排行榜 / 鱼币兑换 从主界面右侧移走，改成底部钓鱼活动组页签；右侧只留成就礼包、精品鱼竿特卖', (300, 640), 300),
        ('§9 原「渔村市集」交单下线 → 改「本轮目标鱼 x/3」，钓到就打勾，不可点', (40, 170), 250),
        ('§10/§12 人物左下、背后偏侧机位；下方甲板放鱼篓，原左侧「鱼篓」按钮改为点甲板上的篓', (330, 740), 300),
        ('底部页签 = 钓鱼活动组 178：钓鱼大师/图鉴/排行/鱼币兑换/钓鱼战令/每日补给（6 个，右侧横滑）；顶栏标题=钓鱼大师', (40, 955), 360),
    ])


def vgrad(size, top, bottom):
    g = Image.new('RGBA', size)
    d = ImageDraw.Draw(g)
    for y in range(size[1]):
        t = y / max(1, size[1] - 1)
        d.line([(0, y), (size[0], y)], fill=tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3)) + (255,))
    return g


def fill_col(im, box, top, bot):
    """组合礼包列内：用该列本色（列中间实测色）做竖向渐变，抹掉原海瑟道具格（含调试 GM 按钮）。"""
    im.alpha_composite(rounded(vgrad((box[2] - box[0], box[3] - box[1]), top, bot), 10), (box[0], box[1]))


def key_out(img, ref=(236, 224, 200), tol=46):
    """去掉现役裁片里的米色面板底（鱼竿图标原本贴在开始钓鱼面板上）。"""
    out = img.copy()
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            dist = abs(r - ref[0]) + abs(g - ref[1]) + abs(b - ref[2])
            if dist < tol:
                px[x, y] = (r, g, b, 0)
            elif dist < tol * 2:
                px[x, y] = (r, g, b, int(a * (dist - tol) / tol))
    return out


def relabel_btn(im, box, text, src_x, size=36, fill=(255, 255, 255), stroke=(90, 60, 20)):
    """价格按钮换字：用按钮左侧无字的竖条横向拉伸抹底，再写字。"""
    strip = im.crop((src_x, box[1], src_x + 6, box[3])).resize((box[2] - box[0], box[3] - box[1]))
    im.alpha_composite(strip, (box[0], box[1]))
    otext(im, ((box[0] + box[2]) // 2, (box[1] + box[3]) // 2), text, size, fill=fill, stroke=stroke, sw=2)


def badge(im, center, r, text):
    """红色百分比角标换字（原值是海瑟礼包的，鱼竿礼包未定 → 写「待定」）。"""
    c = im.getpixel((center[0] - r + 12, center[1]))
    d = ImageDraw.Draw(im)
    d.ellipse((center[0] - r + 8, center[1] - 20, center[0] + r - 8, center[1] + 20), fill=c)
    otext(im, center, text, 24, fill=(255, 255, 255), stroke=(140, 20, 20), sw=2)


# ---------------- 02 鱼竿购买（组合礼包三档 + 一键全购） ----------------
def s02_rodpack():
    im = COMB.resize((W, H), Image.LANCZOS)
    keep_timer = im.crop((22, 86, 222, 118))
    keep_close = im.crop((636, 16, 712, 84))
    plate = im.crop((432, 348, 652, 402))
    # 头图：海瑟（英雄+皮肤）换成阿米娜海报（皮肤占位「钓鱼大师·阿米娜」，正式皮肤视频/海报出来后替换）
    poster = POSTER.crop((0, 560, 1080, 1250)).resize((W, round(690 * W / 1080)), Image.LANCZOS)
    head = poster.crop((0, 0, W, 462))
    im.alpha_composite(head, (0, 0))
    shade = vgrad((W, 200), (0, 0, 0), (0, 0, 0))
    shade.putalpha(vgrad((W, 200), (150, 150, 150), (0, 0, 0)).split()[0])
    im.alpha_composite(shade, (0, 0))
    im.alpha_composite(keep_timer, (22, 86))
    im.alpha_composite(keep_close, (636, 16))
    otext(im, (14, 48), '精品鱼竿特卖', 46, fill=(255, 214, 40), stroke=(90, 40, 0), sw=3, anchor='lm')
    otext(im, (14, 140), '×5：一次钓5条；×10：一次钓10条；', 22, fill=(255, 255, 255), stroke=(20, 20, 30), sw=2, anchor='lm')
    otext(im, (14, 168), '自动钓鱼：逐条连续钓、跳过动画。一键全购三档全拿！', 22, fill=(255, 255, 255), stroke=(20, 20, 30), sw=2, anchor='lm')
    # 皮肤名牌：现役「专属皮肤」名牌换字
    pl = plate.copy()
    strip = pl.crop((4, 0, 10, pl.height)).resize((pl.width - 12, pl.height))
    pl.alpha_composite(strip, (6, 0))
    otext(pl, (pl.width // 2, pl.height // 2 - 10), '专属皮肤：钓鱼大师·', 20, fill=(255, 255, 255), stroke=(20, 20, 20), sw=2)
    otext(pl, (pl.width // 2, pl.height // 2 + 14), '阿米娜（占位）', 20, fill=(255, 255, 255), stroke=(20, 20, 20), sw=2)
    b_plate = put(im, pl, (470, 392))
    tag_mock(im, (0, 0, 719, 460), '头图拼装示意（阿米娜现役海报；正式皮肤待美术）')
    # 三列：抹掉海瑟礼包道具格，写三档鱼竿权益
    cols = [((82, 690, 198, 990), ((27, 81, 139), (24, 75, 121)), ['×5', '一次钓5条', '积分×1.2'], '$4.99'),
            ((304, 618, 418, 990), ((100, 44, 115), (84, 37, 98)), ['×10', '一次钓10条', '积分×1.6'], '$19.99'),
            ((528, 560, 642, 990), ((217, 127, 27), (209, 108, 2)), ['自动钓鱼', '逐条连续钓', '跳过动画', '积分×2'], '$49.99')]
    rod = key_out(C['rodicon'])
    for box, (ctop, cbot), lines, _ in cols:
        fill_col(im, box, ctop, cbot)
        cx = (box[0] + box[2]) // 2
        im.alpha_composite(rod.resize((84, 84), Image.LANCZOS), (cx - 42, box[1] + 18))
        y = box[1] + 124
        for i, t in enumerate(lines):
            otext(im, (cx, y), t, (34 if len(t) <= 3 else 28) if i == 0 else 21, fill=(255, 236, 160) if i == 0 else (255, 255, 255),
                  stroke=(60, 30, 10), sw=3 if i == 0 else 2)
            y += 48 if i == 0 else 34
    # 最高档加皮肤占位格：现役英雄头像格（金列第一格）换成阿米娜头像
    tile = COMB.resize((W, H), Image.LANCZOS).crop((536, 572, 624, 658))
    face = POSTER.crop((770, 790, 900, 920)).resize((70, 70), Image.LANCZOS)
    tile.alpha_composite(rounded(face, 6), (9, 8))
    otext(tile, (66, 70), 'x1', 20, fill=(255, 255, 255), stroke=(30, 30, 30), sw=2)
    put(im, tile, (540, 860))
    otext(im, (584, 962), '钓鱼大师·阿米娜', 16, fill=(255, 245, 220), stroke=(60, 30, 10), sw=2)
    otext(im, (584, 980), '（皮肤占位）', 15, fill=(255, 245, 220), stroke=(60, 30, 10), sw=2)
    for box, *_ in cols:
        tag_mock(im, box, '拼装')
    # 价格 / 角标 / 划线价
    relabel_btn(im, (78, 1030, 200, 1076), '$4.99', 56, fill=(255, 255, 255), stroke=(120, 90, 10))
    relabel_btn(im, (296, 1030, 424, 1076), '$19.99', 276, fill=(255, 255, 255), stroke=(80, 80, 80))
    for b in ((92, 1086, 200, 1110), (316, 1086, 424, 1110), (540, 1086, 648, 1110)):
        strip = im.crop((b[0] - 18, b[1], b[0] - 12, b[3])).resize((b[2] - b[0], b[3] - b[1]))
        im.alpha_composite(strip, (b[0], b[1]))
        otext(im, ((b[0] + b[2]) // 2, (b[1] + b[3]) // 2), '待定', 18, fill=(110, 90, 70), stroke=(240, 230, 210), sw=1)
    badge(im, (210, 626), 44, '待定')
    badge(im, (430, 560), 44, '待定')
    badge(im, (652, 511), 46, '待定')
    badge(im, (562, 1170), 46, '待定')
    sb = im.crop((250, 1124, 256, 1158)).resize((130, 34))
    im.alpha_composite(sb, (300, 1122))
    otext(im, (366, 1139), '$74.97', 24, fill=(150, 60, 40), stroke=(240, 225, 200), sw=1)
    ImageDraw.Draw(im).line([(318, 1140), (414, 1138)], fill=(210, 40, 30), width=3)
    save(im, 'v2_02_鱼竿购买_组合礼包', [
        ('§6 现役组合礼包 UICombinationPack（超值1+1 同款）原样，只换标题 / 头图 / 三列内容 / 价格', (14, 196), 400),
        ('三档 ×5 $4.99 / ×10 $19.99 / 自动钓鱼 $49.99（§13 逐条连续钓、跳过动画）；积分 ×1.2 / ×1.6 / ×2', (14, 258), 400),
        ('一键全购 $49.99 = 三档全拿；单买过任一档后不能全购（现役逻辑）；划线价 = 三档之和 $74.97', (14, 320), 400),
        ('最高档带皮肤「钓鱼大师·阿米娜」（现为占位道具 9201126）；各档道具、角标 %、VIP 点待数值', (14, 382), 400),
    ])


# ---------------- 03 自动钓鱼进行中 ----------------
def s03_auto_running():
    im = storyboard('03_等待.png')
    chrome(im, hit=(True, True, False), coin=126, bait=36)
    cast_strip(im, bait=36, btn_text='停止自动', auto=True)
    otext(im, (60, 1048), '-1', 22, fill=(255, 120, 100), stroke=(60, 10, 10), sw=2)
    save(im, 'v2_03_自动钓鱼进行中', post=lambda x: arrow(x, (250, 700), (520, 335)), notes=[
        ('§13 最高档竿 = 自动钓鱼：勾上「自动钓鱼」点开钓后一条一条连续钓、跳过动画，不切收线场景；每条单独结算（与手动单条同口径）', (30, 560), 330),
        ('每钓一条：鱼饵 -1、本轮目标鱼命中就打勾（这里 2/3），排行积分随之上涨；不弹单条结果', (30, 700), 330),
        ('开钓按钮变「停止自动」（复用现有 10 语言文案），点了等当前这条结算完就停；鱼饵用完 / 出错也自动停，停下后弹一次汇总结果页', (30, 830), 330),
    ])


# ---------------- 04 出鱼 → 入篓（手动） ----------------
def s04_catch_to_basket():
    im = storyboard('07_鱼飞入鱼篓.png')
    title_bar(im)
    put(im, C['timer'], (12, 70), r=10)
    tab_bar(im)
    save(im, 'v2_04_出鱼入篓_手动', [
        ('§5 手动钓鱼：收线成功 → 鱼出水 → 飞进甲板上的鱼篓、篓抖一下 → 再弹「收到物品」（下一张）', (300, 200), 380),
        ('入篓动画属运镜方案落地项，当前代码收线后仍直接弹结果；自动钓鱼（跳过动画）不播这段，停下时直接弹汇总', (300, 330), 380),
    ])


def _beige_strip(p, x0, x1, y0, y1):
    """弹窗米色底：取同高度左侧无内容竖条，横向拉伸。"""
    return p.crop((x0, y0, x0 + 6, y1)).resize((x1 - x0, y1 - y0))


def coin_tile(count, tile):
    """鱼币格 = 现役鱼格的蓝底框抹掉鱼，放现役鱼币图标 + 数量（拼装）。"""
    t = C['koi_card'].resize((120, 119), Image.LANCZOS)
    inner = vgrad((96, 92), t.getpixel((20, 16))[:3], t.getpixel((20, 104))[:3])
    t.alpha_composite(rounded(inner, 8), (12, 12))
    coin = C['coinicon'].resize((70, 67), Image.LANCZOS)
    t.alpha_composite(coin, ((t.width - coin.width) // 2, 16))
    otext(t, (t.width - 10, t.height - 14), str(count), 24, fill=(255, 255, 255), stroke=(20, 20, 40), sw=2, anchor='rm')
    return t


def fish_tile(card, count, new=False, tile=None):
    """鱼格：现役市集鱼卡（道具图标）放大到结果页格子大小 + 数量。"""
    if card is not None:
        t = card.resize((120, 119), Image.LANCZOS)
    else:   # 现役银鲫格：抹掉写死的数量「1」
        t = tile.copy()
        cover(t, (88, 92, 114, 116), src_box=(80, 92, 86, 116), src=tile)
    otext(t, (t.width - 10, t.height - 14), str(count), 24, fill=(255, 255, 255), stroke=(20, 20, 40), sw=2, anchor='rm')
    return t


def result_popup(fish, coins, point, extra, rod_text, cont=True):
    """现役「收到物品」弹窗：标题 / 关闭 / 格子区 / 分隔线 / 钓鱼积分 + 额外奖励 / 继续钓鱼。格子多于一行时中段加高。"""
    src = C['result']
    tile0 = src.crop((262, 126, 382, 245))
    new_tag = src.crop((248, 114, 302, 142))
    prow = src.crop((298, 258, 352, 286))
    plate = src.crop((243, 286, 402, 332))
    items = [('fish',) + f for f in fish] + [('coin', c) for c in coins]
    per_row = 4
    rows = (len(items) + per_row - 1) // per_row
    row_h = 230 if any(i[0] == 'fish' for i in items) else 150
    body_h = rows * row_h
    top_h, bot_y = 110, 338
    Hh = top_h + body_h + (src.height - bot_y)
    p = Image.new('RGBA', (src.width, Hh))
    p.alpha_composite(src.crop((0, 0, src.width, top_h)), (0, 0))
    mid = src.crop((0, 96, src.width, 104)).resize((src.width, body_h))
    p.alpha_composite(mid, (0, top_h))
    p.alpha_composite(src.crop((0, bot_y, src.width, src.height)), (0, top_h + body_h))
    for r in range(rows):
        row = items[r * per_row:(r + 1) * per_row]
        tw, gap = 106, 26
        x0 = (src.width - (len(row) * tw + (len(row) - 1) * gap)) // 2
        y0 = top_h + 12 + r * row_h
        for i, it in enumerate(row):
            x = x0 + i * (tw + gap)
            if it[0] == 'fish':
                _, card, cnt, pt, kg, new = it
                t = fish_tile(card, cnt, tile=tile0)
                if card is None and not new:   # 现役银鲫格自带的 NEW 残角：用右上角边框镜像盖住
                    corner = tile0.crop((70, 0, 120, 22)).transpose(Image.FLIP_LEFT_RIGHT)
                    t.alpha_composite(corner, (0, 0))
                p.alpha_composite(t.resize((tw, tw), Image.LANCZOS), (x, y0 + 10))
                if new:
                    p.alpha_composite(new_tag.resize((44, 23)), (x - 6, y0))
                pr = prow.copy()
                cover(pr, (26, 2, 54, 26), src_box=(48, 2, 54, 26), src=prow)
                otext(pr, (36, 14), str(pt), 18, fill=(70, 50, 30), stroke=(250, 240, 220), sw=1)
                p.alpha_composite(pr, (x + tw // 2 - 28, y0 + tw + 14))
                pl = plate.copy()
                cover(pl, (34, 8, 150, 38), src_box=(22, 8, 28, 38), src=plate)
                otext(pl, (92, 23), kg, 20, fill=(255, 255, 255), stroke=(40, 30, 30), sw=1)
                p.alpha_composite(pl.resize((122, 36)), (x + tw // 2 - 61, y0 + tw + 44))
            else:
                t = coin_tile(it[1], tile0)
                p.alpha_composite(t.resize((tw, tw), Image.LANCZOS), (x, y0 + 10))
    # 钓鱼积分 / 额外奖励 数值换字
    ly = top_h + body_h - bot_y
    for (yy, val) in ((368, point), (411, extra)):
        cover(p, (376, ly + yy - 14, 430, ly + yy + 14), src_box=(440, ly + yy - 14, 446, ly + yy + 14))
        otext(p, (380, ly + yy), str(val), 28, fill=(70, 50, 30), stroke=(250, 240, 220), sw=1, anchor='lm')
    if not cont:
        band = _beige_strip(p, 30, 613, ly + 445, ly + 525)
        p.alpha_composite(band, (30, ly + 445))
    return p


def dim(im, a=150):
    ov = Image.new('RGBA', im.size, (0, 0, 0, a))
    im.alpha_composite(ov)


# ---------------- 05 手动单条结果页 ----------------
def s05_result_manual():
    im = storyboard('01_进入待机.png')
    chrome(im, hit=(True, False, False), coin=23, bait=28)
    cast_strip(im, bait=28)
    dim(im)
    pop = result_popup(fish=[(None, 1, 2, '1.593 kg', True)], coins=[3, 20], point=2, extra=1, rod_text='（鱼竿 ×1.6）')
    b = put(im, pop, (38, 330))
    tag_mock(im, (b[0] + 250, b[1] + 112, b[2] - 120, b[1] + 250), '拼装：鱼币格')
    save(im, 'v2_05_收到物品_手动单条', [
        ('§9 鱼币 = 积分：第 2 格是钓到鱼给的鱼币（Point × 鱼竿倍率，零头累计到下一批），第 3 格是本轮目标鱼命中奖励；集齐时再多一格集齐奖励', (24, 880), 330),
        ('底部「钓鱼积分」= 鱼的 Point，「额外奖励」= 鱼竿加成（这里 ×10 竿 ×1.6）；不再有「鱼币加成」', (380, 880), 300),
    ])


# ---------------- 06 自动钓鱼停下后的汇总结果页 ----------------
def s06_result_auto_summary():
    im = storyboard('03_等待.png')
    chrome(im, hit=(False, False, False), coin=344, bait=0)
    cast_strip(im, bait=0, auto=True)
    dim(im)
    pop = result_popup(fish=[(C['koi_card'], 6, 12, '2.310 kg', False), (None, 8, 16, '1.593 kg', False),
                             (C['crab_card'], 1, 4, '0.882 kg', True)],
                       coins=[344], point=32, extra=32, rod_text='（鱼竿 ×2）', cont=False)
    b = put(im, pop, (38, 250))
    tag_mock(im, (b[0] + 30, b[1] + 112, b[2] - 30, b[1] + 345), '拼装：多格排布')
    save(im, 'v2_06_自动钓鱼汇总结果', [
        ('§13 自动钓鱼停下（鱼饵用完 / 点停止）后只弹一次汇总：这一串钓到的鱼按种类各一格，奖励按道具合并', (24, 900), 330),
        ('鱼币一格 = 钓鱼 64（32×2）+ 目标命中 80 + 集齐 200（集齐奖励若配成养成道具则单独一格）；本轮目标已集齐→重抽，左侧 0/3', (380, 900), 300),
        ('汇总页没有「继续钓鱼」按钮，只能关闭；跳过动画 = 自动钓鱼，不再有「一次 50 条」', (24, 1040), 330),
    ])


if __name__ == '__main__':
    s01_idle()
    s02_rodpack()
    s03_auto_running()
    s04_catch_to_basket()
    s05_result_manual()
    s06_result_auto_summary()
