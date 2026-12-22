# -*- coding: utf-8 -*-
"""远航赛优化效果图 v2：第一部分三处（底栏页签 / 主页5入口 / 任务页），每处一张「现状｜v1｜v2｜IPO标杆」四栏图。

- 现状、标杆 = MuMu 实机截图（mumu_实机_20261116/，900x1600 放大到 1080x1920 坐标系）
- v1 = optimized-v1/V0x-optimized.png
- v2 = 以现状截图为底，用现役切图按 prefab 尺寸覆盖；位置/尺寸取自 v2_work/inspect_*.txt（prefab 实测）
- 文字用微软正黑体重绘（游戏内字体不同，仅示意）；凡覆盖后需补底的地方用邻近海面像素修补，见 NOTES
只读游戏工程，不改 prefab。
"""
from pathlib import Path
import json, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).parent
MUMU = ROOT / "mumu_实机_20261116"
V1 = ROOT / "optimized-v1"
OUT = ROOT / "v2_work"
OUT.mkdir(exist_ok=True)
UI = Path(r"C:\x3-project\client\Assets\Res\UI")
FONT = r"C:\Windows\Fonts\msjhbd.ttc"
NOTES = {}


def live(name):
    return Image.open(MUMU / name).convert("RGBA").resize((1080, 1920), Image.LANCZOS)


def sp(rel):
    return Image.open(UI / rel).convert("RGBA")


def slice9(img, w, h, l, t, r, b):
    """Unity Sliced 近似：边框不缩放；目标小于边框和时按比例缩边框。"""
    W, H = img.size
    if l + r > w:
        k = w / (l + r); l, r = int(l * k), w - int(l * k)
    if t + b > h:
        k = h / (t + b); t, b = int(t * k), h - int(t * k)
    sl, st, sr, sb = [int(v) for v in slice9.src]
    out = Image.new("RGBA", (w, h))
    xs = [(0, sl, 0, l), (sl, W - sr, l, w - r), (W - sr, W, w - r, w)]
    ys = [(0, st, 0, t), (st, H - sb, t, h - b), (H - sb, H, h - b, h)]
    for sx0, sx1, dx0, dx1 in xs:
        for sy0, sy1, dy0, dy1 in ys:
            if sx1 <= sx0 or sy1 <= sy0 or dx1 <= dx0 or dy1 <= dy0:
                continue
            out.alpha_composite(img.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0), Image.LANCZOS), (dx0, dy0))
    return out


def sliced(rel, w, h, border):
    """border=(l,t,r,b) 取自 .meta spriteBorder（Unity 存 x=左 y=下 z=右 w=上，这里已换成 l,t,r,b）。"""
    slice9.src = border
    return slice9(sp(rel), w, h, *border)


def text(draw, xy, s, size, fill, anchor="mm", stroke=0, stroke_fill=(40, 25, 10, 255)):
    f = ImageFont.truetype(FONT, size)
    draw.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=stroke_fill)


def paste_center(base, im, cx, cy):
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def fit(im, w=None, h=None):
    if w and h:
        return im.resize((w, h), Image.LANCZOS)
    k = (w / im.width) if w else (h / im.height)
    return im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)


def clear_box(im, box):
    """胶囊底是半透明黑，先把旧胶囊/旧字所在区域填成上方 6px 处的板色（效果图修补手段）。"""
    x0, y0, x1, y1 = box
    row = im.crop((x0, y0 - 8, x1, y0 - 4)).convert("RGB").resize((1, 1), Image.BOX).getpixel((0, 0))
    ImageDraw.Draw(im).rectangle(box, fill=row + (255,))


CREAM = (255, 241, 185, 255)   # IPO 页签文字色2 (1,0.945,0.725)
BROWN = (109, 78, 51, 255)     # IPO 页签文字色1 (0.427,0.306,0.2)

# ---------------- 1. 底栏页签 ----------------
def tabbar_v2(base):
    im = base.copy()
    d = ImageDraw.Draw(im)
    # 底托：IPO BottomPublicTabList/Bk = img_cm_bg_2（border l0 t33 r0 b14），保持远航赛 TabBar 高 177
    bar = sliced("Spirits/CommonNew/img_cm_bg_2.png", 1080, 177, (0, 33, 0, 14))
    im.alpha_composite(bar, (0, 1920 - 177))
    # 6 页签：位置/宽度不动（prefab Tab_* 144x159，x 偏移 -268..466，y 距底 79）
    tabs = [("Race", -268, "遠航賽", "img_regatta_tab_map.png"), ("Task", -121, "任務", "img_regatta_tab_task.png"),
            ("Reward", 26, "獎勵", "img_regatta_tab_reward.png"), ("Rank", 172, "排名", "img_regatta_tab_rank.png"),
            ("Fleet", 319, "船隊", "img_regatta_tab_fleet.png"), ("Merit", 466, "功勳", "img_regatta_tab_merit.png")]
    for key, dx, label, icon in tabs:
        cx = 540 + dx
        on = key == "Race"
        plaque = sliced("Spirits/Ledger/img_ledger_anniu_taizhang_fenye.png" if on else
                        "Spirits/Ledger/img_ledger_anniu_taizhang_fenye2.png", 144, 112,
                        (114, 0, 116, 0) if on else (115, 0, 118, 0))
        im.alpha_composite(plaque, (cx - 72, 1920 - 14 - 112))
        ic = fit(sp("Spirits/ActvGuildRegatta/" + icon), 78, 78)
        paste_center(im, ic, cx, 1920 - 79 - 12 - (16 if on else 0))   # 选中上抬16（照 IPO Press/Icon）
        text(d, (cx, 1920 - 40), label, 26, BROWN if on else CREAM, stroke=0 if on else 2)
    # 返回钮：IPO Return 150x150 命中框、pos(85,72)，图 img_cm_anniu_return 等比
    ret = fit(sp("Spirits/Common/Shared/img_cm_anniu_return.png"), 150)
    paste_center(im, ret, 85, 1920 - 72)
    NOTES["tabbar"] = ["底托高度沿用远航赛 TabBar 177（IPO 为140），不改布局",
                       "切角牌原宽276、左右九宫格边距115/118，压到144宽时 Unity 会按比例缩边距=整体横向压缩约52%，切角变窄（待用户定）",
                       "页签图标沿用远航赛 img_regatta_tab_*，选中上抬16；文字26号（沿用 prefab 字号，IPO 为32放不下）",
                       "文字字体为微软正黑体示意，非游戏字体"]
    return im


# ---------------- 2. 主页 5 入口 ----------------
def topnav_v2(base):
    im = base.copy()
    d = ImageDraw.Draw(im)
    xs = [-394, -198, -2, 194, 390]
    labels = ["任務", "獎勵", "排名", "船隊", "功勳"]
    cy = 461 + 45  # TopNav 中心距顶 461，Img_LabelBg y-45
    for dx, lab in zip(xs, labels):
        cx = 540 + dx
        box = (cx - 90, cy - 23, cx + 90, cy + 23)
        # 去蓝胶囊：用正下方 50px 的海面补底（修补，非现役件）
        patch = base.crop((box[0], box[1] + 52, box[2], box[3] + 52))
        im.paste(patch, box[:2])
        cap = sliced("HighQualitySprite/Common_frame_blackBg.png", 173, 41, (16, 16, 16, 15))
        paste_center(im, cap, cx, cy)
        text(d, (cx, cy), lab, 25, CREAM, stroke=2)
    NOTES["topnav"] = ["5 入口位置/尺寸/图标不动，只把 Img_LabelBg 蓝胶囊 img_regatta_pill_bg 换成 IPO 倒计时胶囊 Common_frame_blackBg（173x41）",
                       "文字奶油色 + 深色描边，字号25沿用 prefab",
                       "去蓝胶囊后的海面为邻近像素修补（效果图手段，实装时直接换 sprite 不涉及）",
                       "图标底托：IPO 入口按钮 IpoEntrenceButton 是公会界面里的看板式入口，不是浮空图标，没有可照搬的底托⇒不加（待用户定）"]
    return im


# ---------------- 3. 任务页 ----------------
def board_v2(base):
    im = base.copy()
    # 板：Img_BoardBg 绳索边 → IPO 列表底 Background6（border l18 t16 r17 b17）
    plate = sliced("Sprite/AllianceIPO/Background6.png", 1040, 1640, (18, 16, 17, 17))
    # Background6 半透明：下垫原 bg（img_siren_jail_bg）主色，盖掉绳索/锚饰，不露旧板
    solid = Image.new("RGBA", plate.size, (12, 26, 36, 255))
    solid.putalpha(plate.split()[3].point(lambda a: 255 if a > 8 else 0))
    im.alpha_composite(solid, (20, 95))
    im.alpha_composite(plate, (20, 95))
    # 回贴格子（逐格，保留品质底/图标/状态条/头像/勾全部原样）
    cols = [(113, 384), (403, 672), (696, 965)]
    rows = [(660, 924), (948, 1207), (1236, 1469)]
    for x0, x1 in cols:
        for y0, y1 in rows:
            im.paste(base.crop((x0, y0, x1, y1)), (x0, y0))
    # 底部选中面板整体回贴（面板底先不换，只在 NOTES 标）
    im.paste(base.crop((90, 1462, 990, 1720)), (90, 1462))
    d = ImageDraw.Draw(im)
    # 小节标题：横条 → 深色渐变条 + IPO 标题饰；保留舵轮图标+文字位置
    for cy, lab, pill_cx, pill_w, n in [(271, "個人任務", 828, 278, "5"), (617, "公會任務", 799, 342, "60")]:
        wheel = base.crop((105, cy - 26, 160, cy + 26))
        m = Image.new("L", wheel.size, 0); ImageDraw.Draw(m).ellipse((3, 2, 52, 50), fill=255)
        wheel.putalpha(m)
        band = fit(sp("Sprite/Common/WhiteImg/Common_WhiteImg_Gradient21.png"), 875, 68)
        band = Image.composite(Image.new("RGBA", band.size, (10, 18, 26, 210)), Image.new("RGBA", band.size, (0, 0, 0, 0)), band.split()[3])
        im.alpha_composite(band, (540 - 2 - 437, cy - 34))
        im.alpha_composite(wheel, (105, cy - 26))
        deco = fit(sp("NewSprite/Common/WhiteImg/Common_WhiteImg_TitleDecoration2.png"), 22, 22)
        deco = Image.composite(Image.new("RGBA", deco.size, (230, 200, 130, 255)), Image.new("RGBA", deco.size, (0, 0, 0, 0)), deco.split()[3])
        im.alpha_composite(deco, (172, cy - 11))
        text(d, (204, cy), lab, 30, CREAM, anchor="lm", stroke=2)
        clear_box(im, (pill_cx - pill_w // 2 - 4, cy - 27, pill_cx + pill_w // 2 + 4, cy + 27))
        pill = sliced("HighQualitySprite/Common_frame_blackBg.png", pill_w, 50, (16, 16, 16, 15))
        paste_center(im, pill, pill_cx, cy)
        text(d, (pill_cx + 10, cy), "刷新剩餘 ", 25, CREAM, anchor="rm", stroke=1)
        text(d, (pill_cx + 10, cy), n, 25, (120, 230, 90, 255), anchor="lm", stroke=1)
    # 参赛次数胶囊 + 加号钮
    clear_box(im, (540 - 212, 175 - 35, 740, 175 + 35))
    pill = sliced("HighQualitySprite/Common_frame_blackBg.png", 415, 64, (16, 16, 16, 15))
    paste_center(im, pill, 540, 175)
    text(d, (515, 175), "參賽次數: ", 27, CREAM, anchor="rm", stroke=1)
    text(d, (515, 175), "15/15", 27, (120, 230, 90, 255), anchor="lm", stroke=1)
    btn = fit(sp("NewSprite/Common/button/Common_Button_GraphicBg.png"), 55, 55)
    paste_center(im, btn, 708, 175)
    add = fit(sp("NewSprite/Common/WhiteImg/Common_WhiteImg_Add.png"), 30, 30)
    paste_center(im, add, 708, 175)
    NOTES["board"] = ["节点全部保留：两小节标题、两刷新胶囊、参赛次数+加号、每格品质底/图标/状态条/头像/完成勾、底部详情面板",
                      "任务板 img_regatta_board_bg（绳索边）→ IPO 列表底 Background6 九宫格；背景色系仍深色，不换羊皮纸",
                      "小节标题横条 → Common_WhiteImg_Gradient21 深色渐变 + IPO 标题饰 TitleDecoration2；舵轮图标原位保留",
                      "胶囊 img_regatta_pill_bg → Common_frame_blackBg；加号 img_regatta_plus_btn → Common_Button_GraphicBg + Common_WhiteImg_Add（照 IPO BtnAddBuyLimit）",
                      "格子与状态条本轮不换皮（品质色不让金框盖掉）；底部详情面板本轮沿用原件，待用户看方向后再定",
                      "文字为微软正黑体重绘示意"]
    return im


def ipo_ref():
    return live("I01_IPO主页_zhTW.png")


def four_col(name, cur, v1, v2, ref, crop, title, labels):
    cols = [cur.crop(crop), v1.crop(crop), v2.crop(crop), ref.crop(crop if len(labels) < 5 else crop)]
    return cols


def sheet(name, title, panels, captions, scale):
    ims = [p.convert("RGB") for p in panels]
    ims = [i.resize((int(i.width * scale), int(i.height * scale)), Image.LANCZOS) for i in ims]
    gap, head = 16, 92
    W = sum(i.width for i in ims) + gap * (len(ims) + 1)
    H = max(i.height for i in ims) + head + gap
    c = Image.new("RGB", (W, H), (28, 30, 34))
    d = ImageDraw.Draw(c)
    text(d, (gap, 26), title, 28, (240, 240, 240), anchor="lm")
    x = gap
    for i, cap in zip(ims, captions):
        text(d, (x + i.width // 2, 70), cap, 24, (255, 214, 120) if "v2" in cap else (210, 210, 210))
        c.paste(i, (x, head))
        x += i.width + gap
    p = OUT / f"{name}.png"
    c.save(p, optimize=True)
    return p


def main():
    cur_main_own = live("R01b_主页_公会入口自带底栏_zhTW.png")
    cur_main = live("R01_主页_zhTW.png")
    cur_task = live("R02b_任务选中面板_zhTW.png")
    v1_main = Image.open(V1 / "V01-optimized.png").convert("RGBA")
    v1_task = Image.open(V1 / "V02-optimized.png").convert("RGBA")
    ref = ipo_ref()
    ref_guild = live("I02_IPO公会股契_zhTW.png")
    caps = ["现状（MuMu 11-16）", "v1（11-14）", "v2（待用户定）", "标杆：联盟IPO（MuMu）"]

    t2 = tabbar_v2(cur_main_own)
    p1 = sheet("v2_01_底栏页签_四栏", "① 底栏页签：照 IPO 底栏结构（底托/返回钮/切角牌选中态），位置与6页签不动  ·待用户定：切角牌压窄",
               [cur_main_own.crop((0, 1560, 1080, 1920)), v1_main.crop((0, 1560, 1080, 1920)),
                t2.crop((0, 1560, 1080, 1920)), ref.crop((0, 1560, 1080, 1920))], caps, 0.5)

    n2 = topnav_v2(cur_main)
    p2 = sheet("v2_02_主页5入口_四栏", "② 主页5入口：位置/图标不动，标签蓝胶囊→IPO 黑胶囊+奶油字  ·待用户定：黑胶囊",
               [cur_main.crop((0, 330, 1080, 580)), v1_main.crop((0, 330, 1080, 580)),
                n2.crop((0, 330, 1080, 580)), ref.crop((0, 60, 1080, 310))], caps, 0.5)

    b2 = board_v2(cur_task)
    p3 = sheet("v2_03_任务页_四栏", "③ 任务页：退回 v1 的逻辑改动，结构信息全保留，只换板/标题/胶囊皮（参考联盟IPO）",
               [cur_task, v1_task, b2, ref], caps, 0.36)

    for k, im in [("v2_full_主页底栏", t2), ("v2_full_主页5入口", n2), ("v2_full_任务页", b2)]:
        im.convert("RGB").save(OUT / f"{k}.png")
    (OUT / "v2_notes.json").write_text(json.dumps({"sheets": [str(p1), str(p2), str(p3)], "notes": NOTES}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(p1, p2, p3, sep="\n")


if __name__ == "__main__":
    main()
