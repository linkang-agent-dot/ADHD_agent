# -*- coding: utf-8 -*-
"""远航赛效果图 v3 · 第二批：任务页 / 排名页 / 奖励页（底栏 B2 已由用户 11-16 定）。
做法同主页：先复用现役件 → 缺了再生成（本批无生成件）→ 拼回实机截图。结构/信息/交互不变，内容区（格子/领奖台/行）原样回贴。
坐标=1080x1920，来自实机截图网格测量 + prefab 实测（inspect_*_sprites.txt / v2_work/inspect_*）。只读工程。
"""
from pathlib import Path
import json, sys
from PIL import Image, ImageDraw
import build_v3_main as m

HERE = Path(__file__).parent
TABS = [("遠航賽", "img_regatta_tab_map.png"), ("任務", "img_regatta_tab_task.png"), ("獎勵", "img_regatta_tab_reward.png"),
        ("排名", "img_regatta_tab_rank.png"), ("船隊", "img_regatta_tab_fleet.png"), ("功勳", "img_regatta_tab_merit.png")]
GREEN = (120, 230, 90, 255)


def bar_b2(im, sel, parts):
    """B2 底栏（同主页定稿）；sel=选中页签下标。横滑视口让选中页签可见。"""
    d = ImageDraw.Draw(im)
    d.rectangle((0, 1725, 1080, 1920), fill=(40, 22, 12, 255))
    im.alpha_composite(m.sliced("Spirits/CommonNew/img_cm_bg_2.png", 1080, 140, 0, 33, 0, 14), (0, 1780))
    # 视口里显示 sel-1..sel+2，模拟横滑到选中页签附近
    start = max(0, min(sel - 1, len(TABS) - 3))
    layer = Image.new("RGBA", im.size); ld = ImageDraw.Draw(layer)
    for i, (lab, icon) in enumerate(TABS):
        cx = 320 + 262 * (i - start); on = i == sel
        if cx < 0 or cx > 1300:
            continue
        pl = m.sliced("Spirits/Ledger/img_ledger_anniu_taizhang_fenye.png" if on else "Spirits/Ledger/img_ledger_anniu_taizhang_fenye2.png",
                      250, 96, *((114, 0, 116, 0) if on else (115, 0, 118, 0)))
        m.pc(layer, pl, cx, 1868 - (6 if on else 0))
        m.pc(layer, m.fit(m.sp("Spirits/ActvGuildRegatta/" + icon), h=74), cx - 62, 1858 - (12 if on else 0))
        m.txt(ld, (cx + 30, 1866 - (6 if on else 0)), lab, 32, m.BROWN if on else m.CREAM, 0 if on else 2)
    mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).rectangle((178, 1700, 1080, 1920), fill=255)
    im.paste(layer, (0, 0), Image.composite(layer, Image.new("RGBA", im.size), mask).split()[3])
    m.pc(im, m.fit(m.sp("Spirits/Common/Shared/img_cm_anniu_return.png"), w=150), 85, 1920 - 72)
    parts.append({"部件": "底栏（B2，用户 11-16 定）", "来源": "复用 BottomPublicTabList：img_cm_bg_2 + img_cm_anniu_return + Ledger fenye/fenye2 + 远航赛页签图标",
                  "说明": f"选中「{TABS[sel][0]}」；横滑视口内显示 3 格"})


def plate(im, parts, y1=1780):
    pl = m.sliced("Sprite/AllianceIPO/Background6.png", 1064, y1 - 95, 18, 16, 17, 17)
    solid = Image.new("RGBA", pl.size, (12, 26, 36, 255)); solid.putalpha(pl.split()[3].point(lambda a: 255 if a > 8 else 0))
    im.alpha_composite(solid, (8, 95)); im.alpha_composite(pl, (8, 95))
    parts.append({"部件": "内容板", "来源": "复用 Sprite/AllianceIPO/Background6（UIIPOMain ContStockList/Bk）", "说明": "替换 img_regatta_board_bg 绳索/锚饰边；底色沿用原 bg 主色"})


def keep_masked(im, base, rect, thr=46):
    """只回贴「明显不是旧板底色」的像素（领奖台这类非矩形内容）：与模糊背景色差 > thr，再膨胀羽化。"""
    from PIL import ImageFilter, ImageChops
    crop = base.crop(rect).convert("RGB")
    bgc = crop.filter(ImageFilter.MedianFilter(31)).filter(ImageFilter.GaussianBlur(25))
    diff = ImageChops.difference(crop, bgc).convert("L").point(lambda v: 255 if v > thr else 0)
    bright = crop.convert("L").point(lambda v: 255 if v > 120 else 0)
    mk = ImageChops.lighter(diff, bright).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2))
    im.paste(base.crop(rect), rect[:2], mk)


def keep(im, base, rects):
    for r in rects:
        im.paste(base.crop(r), r[:2])


def capsule(im, cx, cy, w, h, parts, name, src_node):
    m.pc(im, m.sliced("HighQualitySprite/Common_frame_blackBg.png", w, h, 16, 16, 16, 15), cx, cy)
    parts.append({"部件": name, "来源": "复用 HighQualitySprite/Common_frame_blackBg（IPO 倒计时胶囊）", "说明": f"替换 {src_node} 的 img_regatta_pill_bg，{w}×{h}"})


def title_parts(parts):
    parts.append({"部件": "标题栏 TitleBar", "来源": "现役 img_cm_bg_1（原本就是原生件）", "说明": "不动"})


# ---------------- 任务页 ----------------
def page_task():
    base = m.live("R02b_任务选中面板_zhTW.png"); im = base.copy(); P = []
    title_parts(P); plate(im, P)
    tiles = [(x0, y0, x1, y1) for x0, x1 in [(113, 384), (403, 672), (696, 965)] for y0, y1 in [(660, 924), (948, 1207), (1236, 1469)]]
    keep(im, base, tiles + [(90, 1462, 990, 1720)])
    P.append({"部件": "任务格（品质底/图标/状态条/头像/完成勾）", "来源": "远航赛现役原件", "说明": "不动，品质色保留"})
    P.append({"部件": "底部详情面板 SelectedPanel", "来源": "远航赛现役原件", "说明": "不动（位置/内容/上推逻辑不变）"})
    d = ImageDraw.Draw(im)
    for cy, lab, pcx, pw, n in [(271, "個人任務", 828, 278, "5"), (617, "公會任務", 799, 342, "60")]:
        wheel = base.crop((105, cy - 26, 160, cy + 26)); mk = Image.new("L", wheel.size, 0)
        ImageDraw.Draw(mk).ellipse((3, 2, 52, 50), fill=255); wheel.putalpha(mk)
        band = m.fit(m.sp("Sprite/Common/WhiteImg/Common_WhiteImg_Gradient21.png"), w=875).resize((875, 68))
        band = Image.composite(Image.new("RGBA", band.size, (10, 18, 26, 210)), Image.new("RGBA", band.size), band.split()[3])
        im.alpha_composite(band, (101, cy - 34)); im.alpha_composite(wheel, (105, cy - 26))
        deco = m.tint(m.fit(m.sp("NewSprite/Common/WhiteImg/Common_WhiteImg_TitleDecoration2.png"), w=22), (230, 200, 130))
        im.alpha_composite(deco, (172, cy - 11))
        m.txt(d, (204, cy), lab, 32, m.CREAM, 2, "lm")
        capsule(im, pcx, cy, pw, 50, P, f"{lab}·刷新剩余", "Img_*RefreshBg")
        m.txt(d, (pcx + 10, cy), "刷新剩餘 ", 26, m.CREAM, 1, "rm"); m.txt(d, (pcx + 10, cy), n, 26, GREEN, 1, "lm")
    P.append({"部件": "小节标题条", "来源": "复用 Common_WhiteImg_Gradient21（深色）+ Common_WhiteImg_TitleDecoration2（IPO UIAllianceIPOMain 标题饰）", "说明": "舵轮图标原位保留"})
    capsule(im, 540, 175, 415, 64, P, "参赛次数", "Img_ChanceBg")
    m.txt(d, (515, 175), "參賽次數: ", 28, m.CREAM, 1, "rm"); m.txt(d, (515, 175), "15/15", 28, GREEN, 1, "lm")
    m.pc(im, m.fit(m.sp("NewSprite/Common/button/Common_Button_GraphicBg.png"), w=55), 708, 175)
    m.pc(im, m.fit(m.sp("NewSprite/Common/WhiteImg/Common_WhiteImg_Add.png"), w=30), 708, 175)
    P.append({"部件": "加号钮 BtnBuy", "来源": "复用 Common_Button_GraphicBg + Common_WhiteImg_Add（IPO BtnAddBuyLimit）", "说明": "55×55"})
    bar_b2(im, 1, P)
    # 未实机两态：按 prefab 静态拼（复制可接格，状态条换文案/挂头像）
    ins = []
    t_free = base.crop((113, 660, 384, 924)); t_busy = base.crop((113, 948, 384, 1207))
    a = t_free.copy(); da = ImageDraw.Draw(a)
    da.rectangle((10, 222, 261, 262), fill=(30, 30, 40, 230)); m.txt(da, (135, 242), "不可再接", 26, (190, 190, 190, 255), 1)
    a = Image.blend(a.convert("RGB"), Image.new("RGB", a.size, (40, 40, 40)), 0.35).convert("RGBA")
    b = t_free.copy(); b.alpha_composite(t_busy.crop((0, 100, 90, 200)), (5, 100))
    db = ImageDraw.Draw(b); db.rectangle((10, 222, 261, 262), fill=(30, 30, 40, 230)); m.txt(db, (135, 242), "他人進行中", 26, m.CREAM, 1)
    P.append({"部件": "未实机状态：不可再接 / 他人占用", "来源": "按 prefab 节点静态拼（Img_Caption 文案 + Head 头像），复制现役格", "说明": "⚠ 未实机，文案为示意，以 RefreshTile 实际文案为准"})
    return base, im, P, [a, b]


# ---------------- 排名页 ----------------
def page_rank():
    base = m.live("R05_排名_zhTW.png"); im = base.copy(); P = []
    title_parts(P); plate(im, P)
    keep(im, base, [(216, 136, 864, 204), (108, 768, 972, 940), (362, 1595, 718, 1675)])
    for r in [(935, 138, 992, 197), (55, 320, 352, 735), (368, 268, 712, 735), (748, 330, 1040, 735)]:
        keep_masked(im, base, r)
    P.append({"部件": "公会/个人排名切换 Tab_Union/Tab_Personal", "来源": "现役 img_cm_anniu_fenye1/2（原本就是原生件）", "说明": "不动"})
    P.append({"部件": "前三领奖台 Pod1~3、光效、名次牌", "来源": "远航赛现役原件", "说明": "远航赛专属件，X3 无同类可替，不动；⚠ 效果图抠图时第 1 名背后光效 Img_Glow 没抠出来，实装时保留"})
    P.append({"部件": "第 4 名起行 / 本人行 Img_Mine", "来源": "现役 img_hs_bg_kuang（原生件）", "说明": "不动"})
    d = ImageDraw.Draw(im)
    capsule(im, 540, 1530, 940, 80, P, "我的公会名次条", "Img_MyBg")
    m.txt(d, (540, 1530), "我的公會暫未上榜", 30, m.CREAM, 2)
    P.append({"部件": "名次奖励按钮 BtnReward", "来源": "现役 img_cm_anniu_gold（原生件）", "说明": "不动"})
    bar_b2(im, 3, P)
    return base, im, P, []


# ---------------- 奖励页 ----------------
def page_reward():
    base = m.live("R04_奖励_zhTW.png"); im = base.copy(); P = []
    title_parts(P); plate(im, P)
    rows = [(100, y, 980, y + 180) for y in (308, 508, 708, 908, 1108, 1308)] + [(100, 1505, 980, 1572)]
    keep(im, base, rows)
    P.append({"部件": "奖励行 Row（门槛/道具/还差/领取）", "来源": "远航赛现役原件 img_regatta_row_panel", "说明": "行内信息与领取按钮不动"})
    d = ImageDraw.Draw(im)
    capsule(im, 540, 258, 825, 64, P, "汇总条", "Img_SummaryBg")
    m.txt(d, (540, 258), "公會積分 0 · 個人功勳 0", 30, m.CREAM, 2)
    bar_b2(im, 2, P)
    return base, im, P, []


def sbs(name, cur, new, title, inset=None):
    sc = 0.45; w, h = round(1080 * sc), round(1920 * sc); g = 16
    extra = 300 if inset else 0
    c = Image.new("RGB", (g + 2 * (w + g) + extra, h + 100), (28, 30, 34)); d = ImageDraw.Draw(c)
    for i, (im, cap) in enumerate([(cur, "现状（MuMu 11-16）"), (new, "v3")]):
        x = g + i * (w + g); c.paste(im.convert("RGB").resize((w, h), Image.LANCZOS), (x, 58))
        m.txt(d, (x + w // 2, 30), cap, 22, (255, 214, 120, 255) if cap == "v3" else (220, 220, 220, 255))
    if inset:
        x = g + 2 * (w + g)
        m.txt(d, (x + 130, 30), "未实机·静态拼", 22, (255, 150, 120, 255))
        y = 70
        for t in inset:
            t2 = t.convert("RGB").resize((240, round(240 * t.height / t.width))); c.paste(t2, (x + 10, y)); y += t2.height + 20
    m.txt(d, (g, h + 80), title, 20, (180, 180, 180, 255), 0, "lm")
    p = HERE / f"v3_{name}_并排.png"; c.save(p); return p


def main():
    out = {}
    for key, fn, title in [("task", page_task, "任务页：结构信息全保留（v1 删掉的标题条/胶囊/状态条/详情面板全部恢复）"),
                           ("rank", page_rank, "排名页：领奖台/行不动，换板与名次条"),
                           ("reward", page_reward, "奖励页：行不动，换板与汇总条")]:
        cur, new, parts, inset = fn()
        new.convert("RGB").save(HERE / f"v3_{key}.png")
        sbs(key, cur, new, title, inset)
        out[key] = parts
    (HERE / "parts_pages.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("ok")


if __name__ == "__main__":
    main()
