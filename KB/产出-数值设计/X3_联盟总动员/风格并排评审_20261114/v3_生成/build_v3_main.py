# -*- coding: utf-8 -*-
"""远航赛效果图 v3 · 主页（先复用、缺了再生成、最后拼上去）。
底图 = MuMu 实机「公会入口」主页（自带 6 页签）。部件全部复用 X3 现役切图；字体用游戏内 AlibabaPuHuiTi。
输出 v3_main_B1.png / v3_main_B2.png（两种底栏）+ parts_main.json（部件清单）。只读工程。
"""
from pathlib import Path
import json, sys
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).parent
REV = HERE.parent
UI = Path(r"C:\x3-project\client\Assets\Res\UI")
FONT = r"C:\x3-project\client\Assets\Res\TextMesh Pro\Fonts\AlibabaPuHuiTi-3-55-Regular.ttf"
CREAM = (255, 241, 185, 255); BROWN = (109, 78, 51, 255); STROKE = (52, 30, 12, 255)
PARTS = []


def live(n): return Image.open(REV / "mumu_实机_20261116" / n).convert("RGBA").resize((1080, 1920), Image.LANCZOS)
def sp(rel): return Image.open(UI / rel).convert("RGBA")


def sliced(rel, w, h, l, t, r, b):
    img = sp(rel); W, H = img.size
    dl, dr = (l, r) if l + r <= w else (int(l * w / (l + r)), w - int(l * w / (l + r)))
    dt, db = (t, b) if t + b <= h else (int(t * h / (t + b)), h - int(t * h / (t + b)))
    out = Image.new("RGBA", (w, h))
    for sx0, sx1, dx0, dx1 in [(0, l, 0, dl), (l, W - r, dl, w - dr), (W - r, W, w - dr, w)]:
        for sy0, sy1, dy0, dy1 in [(0, t, 0, dt), (t, H - b, dt, h - db), (H - b, H, h - db, h)]:
            if sx1 > sx0 and sy1 > sy0 and dx1 > dx0 and dy1 > dy0:
                out.alpha_composite(img.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0), Image.LANCZOS), (dx0, dy0))
    return out


def fit(im, w=None, h=None):
    k = (w / im.width) if w else (h / im.height)
    return im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)


def tint(im, rgb):
    c = Image.new("RGBA", im.size, rgb + (255,)); c.putalpha(im.split()[3]); return c


def txt(d, xy, s, size, fill, stroke=0, anchor="mm", sf=STROKE):
    d.text(xy, s, font=ImageFont.truetype(FONT, size), fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sf)


def pc(base, im, cx, cy): base.alpha_composite(im, (round(cx - im.width / 2), round(cy - im.height / 2)))


def part(name, src, note=""): PARTS.append({"部件": name, "来源": src, "说明": note})


def common(base):
    im = base.copy(); d = ImageDraw.Draw(im)
    # 1) 倒计时：蓝胶囊 → IPO「股契结算」同款黑胶囊 + 时钟白图
    box = (384, 343, 696, 389)
    im.paste(base.crop((700, 343, 1012, 389)), box[:2])          # 海面补底（同一高度右侧海面）
    pc(im, sliced("HighQualitySprite/Common_frame_blackBg.png", 300, 46, 16, 16, 16, 15), 540, 366)
    clock = tint(fit(sp("NewSprite/Common/WhiteImg/Common_WhiteImg_time.png"), h=28), (255, 241, 185))
    pc(im, clock, 450, 366)
    txt(d, (470, 366), "2D 17:54:13", 27, CREAM, 1, "lm")
    part("倒计时胶囊", "复用 HighQualitySprite/Common_frame_blackBg（联盟IPO UIAllianceIPOMain Cd/Bk）", "九宫格 16/16/16/15")
    part("倒计时图标", "复用 NewSprite/Common/WhiteImg/Common_WhiteImg_time（IPO TabTemplate/Cd/Img）", "奶油色着色")
    # 2) 5 入口：去蓝胶囊，改主城 HUD 入口同款「白字深描边、无底」（实机主城 黑五狂歡/酒館活動 等）
    for dx, lab in zip([-394, -198, -2, 194, 390], ["任務", "獎勵", "排名", "船隊", "功勳"]):
        cx, cy = 540 + dx, 506
        b = (cx - 90, cy - 23, cx + 90, cy + 23)
        im.paste(base.crop((b[0], b[1] + 52, b[2], b[3] + 52)), b[:2])   # 海面补底
        txt(d, (cx, cy + 2), lab, 30, (255, 255, 255, 255), 3)
    part("5 入口文字", "复用主城 HUD 入口文字样式（实机 _main：白字+深棕描边、无底托）", "去掉 img_regatta_pill_bg；图标不动")
    part("海面/航海底图、联赛横幅、检票入场按钮", "沿用远航赛现役（不改）", "横幅为远航赛专属件，X3 无同类可替")
    return im


def bottom(im, variant):
    d = ImageDraw.Draw(im)
    im.paste(im.crop((0, 1480, 1080, 1535)), (0, 1745))            # 旧底栏上沿补海面（55 行）
    ImageDraw.Draw(im).rectangle((0, 1800, 1080, 1920), fill=(40, 22, 12, 255))  # 底托下垫深木色，防旧底栏透出
    im.alpha_composite(sliced("Spirits/CommonNew/img_cm_bg_2.png", 1080, 140, 0, 33, 0, 14), (0, 1780))
    part("底托", "复用 Spirits/CommonNew/img_cm_bg_2（Common/PanelNew/BottomPublicTabList/Bk，IPO 同款）", "高 140")
    tabs = [("遠航賽", "img_regatta_tab_map.png"), ("任務", "img_regatta_tab_task.png"), ("獎勵", "img_regatta_tab_reward.png"),
            ("排名", "img_regatta_tab_rank.png"), ("船隊", "img_regatta_tab_fleet.png"), ("功勳", "img_regatta_tab_merit.png")]
    layer = Image.new("RGBA", im.size)
    ld = ImageDraw.Draw(layer)
    for i, (lab, icon) in enumerate(tabs):
        cx = 320 + 262 * i; on = i == 0
        pl = sliced("Spirits/Ledger/img_ledger_anniu_taizhang_fenye.png" if on else "Spirits/Ledger/img_ledger_anniu_taizhang_fenye2.png",
                    250, 96, *((114, 0, 116, 0) if on else (115, 0, 118, 0)))
        pc(layer, pl, cx, 1868 - (6 if on else 0))
        if variant == "B1":
            txt(ld, (cx, 1866 - (6 if on else 0)), lab, 34, BROWN if on else CREAM, 0 if on else 2)
        else:
            ic = fit(sp("Spirits/ActvGuildRegatta/" + icon), h=74)
            pc(layer, ic, cx - 62, 1858 - (12 if on else 0))
            txt(ld, (cx + 30, 1866 - (6 if on else 0)), lab, 32, BROWN if on else CREAM, 0 if on else 2)
    # 横滑视口：照 BottomPublicTabList/Scroll View（左起越过返回钮），右侧截断
    mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).rectangle((178, 1700, 1080, 1920), fill=255)
    im.paste(layer, (0, 0), Image.composite(layer, Image.new("RGBA", im.size), mask).split()[3])
    pc(im, fit(sp("Spirits/Common/Shared/img_cm_anniu_return.png"), w=150), 85, 1920 - 72)
    part("返回钮", "复用 Spirits/Common/Shared/img_cm_anniu_return（BottomPublicTabList/Return 150×150 @85,72）", "")
    part("页签牌 选中/未选", "复用 Spirits/Ledger/img_ledger_anniu_taizhang_fenye / fenye2（UIIPOTabPage TabTemplate Press/Normal）",
         "250×96，IPO 原 270×120 的实机显示尺寸")
    part("页签文字", "游戏字体 AlibabaPuHuiTi；IPO 两档色 深棕(0.427,0.306,0.2)/奶油(1,0.945,0.725)", "B1 34 号纯文字；B2 32 号+图标")
    if variant == "B2":
        part("页签图标", "沿用远航赛 img_regatta_tab_*（74 高，左置）", "")
    part("交互变化", "6 页签按 IPO 牌宽一屏只放约 3 个，照 BottomPublicTabList 横滑", "⚠ 由一屏 6 格变横滑，待用户定")
    return im


def main():
    base = live("R01b_主页_公会入口自带底栏_zhTW.png")
    out = {}
    for v in ("B1", "B2"):
        PARTS.clear()
        im = bottom(common(base), v)
        p = HERE / f"v3_main_{v}.png"; im.convert("RGB").save(p); out[v] = {"image": p.name, "parts": list(PARTS)}
    (HERE / "parts_main.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    # 并排：现状(公会入口) | 现状(活动中心入口) | B1 | B2
    cur2 = live("R01_主页_zhTW.png")
    cols = [base, cur2, Image.open(HERE / "v3_main_B1.png").convert("RGBA"), Image.open(HERE / "v3_main_B2.png").convert("RGBA")]
    caps = ["现状·公会入口（自带6页签）", "现状·酒馆活动入口（公共页签）", "v3-B1 IPO纯文字牌·横滑", "v3-B2 IPO牌+图标·横滑"]
    sc = 0.42; w, h = round(1080 * sc), round(1920 * sc); g = 16
    c = Image.new("RGB", (g + 4 * (w + g), h + 70), (28, 30, 34)); d = ImageDraw.Draw(c)
    for i, (im, cap) in enumerate(zip(cols, caps)):
        x = g + i * (w + g); c.paste(im.convert("RGB").resize((w, h), Image.LANCZOS), (x, 58))
        d.text((x + w // 2, 30), cap, font=ImageFont.truetype(FONT, 22), fill=(255, 214, 120) if "v3" in cap else (220, 220, 220), anchor="mm")
    c.save(HERE / "v3_main_并排.png")
    print("ok")


if __name__ == "__main__":
    main()
