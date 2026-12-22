# -*- coding: utf-8 -*-
"""远航赛效果图 v4.5：补 军衔晋升 MeritUp / 本期功勋 SeasonMerit 两个弹窗（leader 11-16 转用户：补完可落地）。
两页都没在实机见到（MeritUp 跨军衔门槛才弹、SeasonMerit 活动结束展示期才弹），所以「现状」也是按 prefab 静态拼：
节点位置/尺寸 = x3_prefab_rect_dump 实测（屏幕中心 540,960，y 向上），sprite = unity_prefab_sprites 实测。图上标「未实机」。
原生参照：MeritUp → Vip/UIVipLevelUp（黑色 ditu5 全宽带 + img_VIP_bg_4 标题光 + 黄字大标题）；
SeasonMerit → UIActvBattlePassPop 弹窗框 + 排名獎勵 名次行（同 v4.3 名次奖励）。只读工程。
"""
from pathlib import Path
import json
from PIL import Image, ImageDraw
import build_v3_main as m
import build_v4_native as v4
import build_v43_popups as p43

HERE = Path(__file__).parent
BR, BR2, CRM, WHITE = v4.BR, v4.BR2, m.CREAM, v4.WHITE
RG = "Spirits/ActvGuildRegatta/"
PARTS = {}


def P(k, a, b, c=""): PARTS.setdefault(k, []).append({"部件": a, "来源": b, "说明": c})
def S(x, y): return 540 + x, 960 - y            # prefab 中心锚点坐标 → 屏幕坐标
def put(im, rel, w, h, x, y): m.pc(im, m.sp(rel).resize((w, h), Image.LANCZOS), *S(x, y))


def underlay():
    base = m.live("R01b_主页_公会入口自带底栏_zhTW.png").convert("RGB")
    return Image.blend(base, Image.new("RGB", base.size, (0, 0, 0)), 0.6).convert("RGBA")


def stamp(im):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, 300, 74), 10, fill=(200, 40, 30, 230))
    m.txt(d, (160, 47), "未实机·按prefab静态拼", 24, WHITE, 0)


# ======================= 军衔晋升 MeritUp =======================
def meritup_cur():
    im = underlay(); d = ImageDraw.Draw(im)
    put(im, RG + "img_regatta_podium_glow.png", 820, 817, 0, 120)
    put(im, RG + "img_regatta_merit_rank_3.png", 319, 363, 0, 211)
    put(im, RG + "img_regatta_shop_title.png", 684, 236, 0, 502)
    m.txt(d, S(0, 502 - 14), "軍銜晉升", 45, WHITE, 3)
    m.txt(d, S(0, -61), "大副", 54, CRM, 3)
    m.txt(d, S(0, -170), "本期個人功勳達 600，晉升新軍銜", 25, WHITE, 2)
    v4.gold_btn(im, *S(0, -313), 365, 95, "確定")
    stamp(im); return im


def meritup_new():
    k = "meritup"; im = underlay(); d = ImageDraw.Draw(im)
    band = m.tint(m.sliced("Spirits/Common/Shared/img_cm_bg_ditu5.png", 1080, 860, 44, 44, 44, 44), (0, 0, 0))
    band.putalpha(band.split()[3].point(lambda a: int(a * 0.85)))
    im.alpha_composite(band, (0, 360))
    P(k, "黑色全宽底带（新增节点）", "复用 Spirits/Common/Shared/img_cm_bg_ditu5，Color 黑（Vip/UIVipLevelUp Content/BG 同款，Sliced）",
      "原生升级弹窗的底；挂在 Img_Glow 下层")
    put(im, RG + "img_regatta_podium_glow.png", 820, 817, 0, 120)
    P(k, "背后光 Img_Glow", "远航赛现役 img_regatta_podium_glow", "不动（光效类）")
    line = m.sp("Spirits/Vip/img_VIP_bg_4.png").resize((1080, 110), Image.LANCZOS); m.pc(im, line, 540, 470)
    m.txt(d, (540, 470), "軍銜晉升", 80, (254, 239, 115, 255), 3)
    P(k, "标题底 Img_TitleBg ⚠去南瓜", "img_regatta_shop_title（两端挂南瓜灯）→ 复用 Spirits/Vip/img_VIP_bg_4（UIVipLevelUp/Line，1080×110 横光）",
      "原横幅带万圣南瓜，感恩/黑五期不该出现；尺寸 684×236 → 1080×110")
    P(k, "标题字 Txt_Title", "照 UIVipLevelUp/TitleTxt：黄 (0.996,0.937,0.451)，字号 45→80，深描边", "")
    put(im, RG + "img_regatta_merit_rank_3.png", 319, 363, 0, 211)
    P(k, "军衔大徽章 Img_Badge（B1~B5）", "远航赛现役 img_regatta_merit_rank_1~5", "数据图，不动")
    m.txt(d, S(0, -61), "大副", 64, (249, 223, 133, 255), 3)
    m.txt(d, S(0, -150), "本期個人功勳達 600，晉升新軍銜", 34, (241, 222, 190, 255), 1)
    P(k, "军衔名 / 说明", "照 UIVipLevelUp TextLevel(0.976,0.875,0.522) / Desc(0.945,0.871,0.745)", "字号 54→64、25→34")
    v4.gold_btn(im, *S(0, -313), 365, 95, "確定")
    P(k, "确定钮 BtnOk", "现役 img_cm_anniu_gold（原本就是原生件）", "不动；底带下沿已盖到按钮上方")
    stamp(im); return im


# ======================= 本期功勋 SeasonMerit =======================
ROWS = [(1, "海風", "副會長", "大副", "1,488"), (2, "北極星", "精英", "熟練水手", "980"), (3, "阿錨", "成員", "見習水手", "420")]


def season_body(im, d, new, k):
    # 段位横幅（每段一张，数据图）+ 标题
    put(im, RG + "img_regatta_league_banner_1.png", 661, 281, 0, 629)
    m.txt(d, S(0, 629 - 64), "青銅聯賽", 41, CRM, 3)
    # 小节标题
    for y, lab in [(415, "參賽公會"), (-52, "特別鳴謝")]:
        if new:
            im.alpha_composite(m.sliced("Spirits/Common/Shared/img_cm_bg_biaoti3.png", 820, 56, 19, 17, 19, 16), (130, 960 - y - 28))
            m.txt(d, S(0, y), lab, 32, BR, 0)
        else:
            put(im, RG + "img_regatta_section_header.png", 820, 64, 0, y); m.txt(d, S(0, y), lab, 34, WHITE, 2)
    # 公会卡
    if new:
        im.alpha_composite(m.sliced(v4.CARD2[0], 843, 354, *v4.CARD2[1]), (S(0, 188)[0] - 421, S(0, 188)[1] - 177))
    else:
        im.alpha_composite(m.sliced(RG + "img_regatta_row_panel.png", 843, 354, 40, 40, 40, 40), (S(0, 188)[0] - 421, S(0, 188)[1] - 177))
    tc, tc2 = (BR, BR2) if new else (WHITE, CRM)
    cx, cy = S(0, 188)
    put(im, "Chat/Sprite/AllianceFlagBG/Icon_AllianceSymbol_Bg01.png", 150, 168, -314, 188 + 52)
    put(im, "Chat/Sprite/AllianceFlagBG/Icon_AllianceSymbol_Symbol01.png", 91, 91, -314, 188 + 61)
    m.txt(d, S(91 - 290, 188 + 113), "[Hell]Hellwheel", 36, tc, 0 if new else 2, "lm")
    put(im, RG + "img_regatta_league_1.png", 68, 68, -178, 188 + 39)
    m.txt(d, S(-130, 188 + 39), "青銅聯賽", 32, tc, 0 if new else 2, "lm")
    m.txt(d, S(140, 188 + 39), "組內第 1 名", 32, (60, 130, 40, 255) if new else CRM, 0 if new else 2, "lm")
    m.txt(d, S(91 - 290, 188 - 32), "公會積分 6,000", 30, tc2, 0 if new else 2, "lm")
    bx, by = S(0, 188 - 122)
    if new:
        im.alpha_composite(m.sliced("Spirits/Common/Shared/img_cm_bg_ditu5.png", 807, 73, 44, 30, 44, 30), (bx - 403, by - 36))
        m.pc(im, m.sliced("HighQualitySprite/Common_frame_blackBg.png", 146, 50, 16, 16, 16, 15), *S(-198, 188 - 122))
        m.txt(d, S(-198, 188 - 122), "會長", 25, CRM, 1)
    else:
        ImageDraw.Draw(im).rounded_rectangle((bx - 403, by - 36, bx + 403, by + 36), 12, fill=(10, 30, 70, 200))
        put(im, RG + "img_regatta_pill_bg.png", 146, 50, -198, 188 - 122); m.txt(d, S(-198, 188 - 122), "會長", 25, WHITE, 2)
    m.txt(d, S(132 - 239, 188 - 122), "Hellwheel", 32, tc, 0 if new else 2, "lm")
    # 特别鸣谢 3 行
    medal = {1: "img_cm_rank_icon_1st.png", 2: "img_cm_rank_icon_2ed.png", 3: "img_cm_rank_icon_3th.png"}
    band = {1: "img_cm_rankbg_icon_1st.png", 2: "img_cm_rankbg_icon_2ed.png", 3: "img_cm_rankbg_icon_3th.png"}
    for (r, name, role, title, score), py in zip(ROWS, [-172, -322, -472]):
        rx, ry = S(0, py)
        if new:
            im.alpha_composite(m.sliced(v4.ROW[0], 843, 132, *v4.ROW[1]), (rx - 421, ry - 66))
            bg = m.fit(m.sp("Spirits/Common/Shared/" + band[r]), h=128); im.alpha_composite(bg.crop((0, 0, min(bg.width, 130), bg.height)), (rx - 417, ry - 64))
            m.pc(im, m.fit(m.sp("Spirits/Common/Shared/" + medal[r]), h=100), *S(-349, py))
        else:
            im.alpha_composite(m.sliced(RG + "img_regatta_row_panel.png", 843, 132, 40, 40, 40, 40), (rx - 421, ry - 66))
            put(im, RG + f"img_regatta_rank_badge_{r}.png", 100, 100, -349, py)
        m.txt(d, S(-80 - 200, py + 25), name, 32, tc, 0 if new else 2, "lm")
        rc = (184, 41, 31) if role == "會長" else (217, 140, 38)
        if new:
            pill = m.sliced("Spirits/Common/Shared/img_cm_bg_ditu5.png", 164, 43, 30, 20, 30, 20)
            pill = m.tint(pill, tuple(int(c * 0.85) for c in rc)); pill.putalpha(pill.split()[3].point(lambda v: 255 if v > 20 else 0))   # 代码按职位着色（Image.color 乘色≈深色化）
            m.pc(im, pill, *S(-198, py - 28)); m.txt(d, S(-198, py - 28), role, 23, WHITE, 1)
        else:
            m.pc(im, m.tint(m.sliced(RG + "img_regatta_pill_bg.png", 164, 43, 20, 20, 20, 20), rc), *S(-198, py - 28)); m.txt(d, S(-198, py - 28), role, 23, WHITE, 2)
        put(im, RG + "img_regatta_merit_rank_%d_s.png" % {"見習水手": 1, "熟練水手": 2, "大副": 3}[title], 50, 61, -77, py - 28)
        m.txt(d, S(46 - 93, py - 29), title, 25, tc2, 0 if new else 2, "lm")
        put(im, RG + "img_regatta_merit_coin.png", 64, 64, 175, py)
        m.txt(d, S(312, py), score, 36, tc, 0 if new else 2)
    if new:
        P(k, "段位横幅 Img_Banner（BannerLib B1~B5）", "远航赛现役 img_regatta_league_banner_1~5", "按段位换图的数据图，同排名页领奖台一样保留")
        P(k, "小节标题 Img_SecUnion / Img_SecThanks", "img_regatta_section_header → 复用 Spirits/Common/Shared/img_cm_bg_biaoti3（UIActvBattlePassPop Title 同款，Sliced 19/17/19/16）", "字改深棕")
        P(k, "公会卡 Card", "img_regatta_row_panel → 复用 Spirits/CommonNew/img_ledger_bg_taizhangliebiao2（原生带边米色面板）", "字改深棕；旗/段位章不动")
        P(k, "会长条 Img_LeaderBar", "原深蓝色块 → 复用 img_cm_bg_ditu5（Sliced）", "")
        P(k, "会长标签 Img_LeaderTag", "img_regatta_pill_bg → HighQualitySprite/Common_frame_blackBg（IPO 胶囊）", "")
        P(k, "鸣谢行 Row1~3", "img_regatta_row_panel → 复用 img_ledger_bg_taizhangliebiao（原生米色行）", "")
        P(k, "名次章 Img_Medal", "img_regatta_rank_badge_1~3 → 复用 img_cm_rank_icon_1st/2ed/3th + img_cm_rankbg_icon_*（缎带，新增子节点）", "照魔海回聲「排名獎勵」")
        P(k, "职位标签 Img_RoleTag", "img_regatta_pill_bg → 复用 img_cm_bg_ditu5（Sliced）", "代码按职位给 Image.color 着色（会长红/其他橙），换浅色底后着色照常生效")
        P(k, "军衔小章 / 功勋币", "远航赛现役 img_regatta_merit_rank_*_s / img_regatta_merit_coin", "数据图，不动")


def seasonmerit_cur():
    im = underlay(); d = ImageDraw.Draw(im)
    put(im, RG + "img_regatta_board_bg.png", 957, 1339, 0, -50)
    season_body(im, d, False, "seasonmerit")
    put(im, "Spirits/Common/Shared/img_cm_anniu_guize.png", 100, 100, 463, 674); m.txt(d, S(463, 674), "×", 59, BR, 0)
    stamp(im); return im


def seasonmerit_new():
    k = "seasonmerit"; im = underlay(); d = ImageDraw.Draw(im)
    x0, y0 = S(-478, -50 + 669); x1, y1 = S(478, -50 - 669)
    im.alpha_composite(m.sliced("Spirits/CommonNew/img_cm_bg_tanchu.png", x1 - x0, y1 - y0, 240, 120, 240, 120), (x0, y0))
    P(k, "弹窗底板 Img_Panel ⚠这页底板会换", "img_regatta_board_bg（深蓝海图+绳索边）→ 复用 Spirits/CommonNew/img_cm_bg_tanchu（UIActvBattlePassPop/BG，九宫格 240/120）",
      "UI 面板不是场景背景；尺寸 957×1339 不变")
    season_body(im, d, True, k)
    m.pc(im, m.sp("Spirits/Common/Shared/img_cm_zhizuo_guanbianniu.png"), x1 - 50, y0 + 52)
    P(k, "关闭钮 BtnClose", "img_cm_anniu_guize（黄色叹号钮）+「×」字 → 复用 img_cm_zhizuo_guanbianniu（UIActvBattlePassPop/btn_close）",
      "原来拿规则钮当关闭钮；移到弹窗右上角，去掉 Txt_Close")
    stamp(im); return im


def main():
    ref = {"meritup": None, "seasonmerit": m.live("N05_原生_赛季奖励_zhTW.png")}
    titles = {"meritup": "军衔晉升弹窗（未实机·prefab 静态拼）：标题横幅换 VIP 升级同款横光（去南瓜灯）+ 黑色全宽底带；徽章/按钮不动",
              "seasonmerit": "本期功勋弹窗（未实机·prefab 静态拼）：⚠底板会换 → 原生弹窗 + 米色卡/行 + 原生名次章；段位横幅保留"}
    vip = Image.new("RGBA", (1080, 1920), (20, 20, 24, 255)); dv = ImageDraw.Draw(vip)
    for k, cur, new in [("meritup", meritup_cur(), meritup_new()), ("seasonmerit", seasonmerit_cur(), seasonmerit_new())]:
        new.convert("RGB").save(HERE / f"v45_{k}.png"); cur.convert("RGB").save(HERE / f"v45_{k}_cur.png")
        r = ref[k]
        if r is None:   # VIP 升级弹窗没实机图：用其 prefab 部件示意
            r = underlay(); band = m.tint(m.sliced("Spirits/Common/Shared/img_cm_bg_ditu5.png", 1080, 630, 44, 44, 44, 44), (0, 0, 0)); r.alpha_composite(band, (0, 535))
            r.alpha_composite(m.sp("Spirits/Vip/img_VIP_bg_4.png").resize((1080, 100), Image.LANCZOS), (0, 950))
            m.txt(ImageDraw.Draw(r), (540, 1000), "VIP 升級", 90, (254, 239, 115, 255), 3)
            m.pc(r, m.sp("Spirits/Vip/img_VIP_icon_lv.png"), 540, 700); m.txt(ImageDraw.Draw(r), (540, 700), "7", 100, (249, 223, 133, 255), 3)
            m.pc(r, m.sliced("Spirits/CommonNew/img_cm_anniu3_orange.png", 360, 120, 60, 0, 60, 0), 540, 1320)
            m.txt(ImageDraw.Draw(r), (540, 1320), "確定", 36, WHITE, 2)
            m.txt(ImageDraw.Draw(r), (540, 1480), "Vip/UIVipLevelUp 部件示意（非实机）", 30, (220, 220, 220, 255), 0)
        sc = 0.42; w, h = round(1080 * sc), round(1920 * sc); g = 16
        c = Image.new("RGB", (g + 3 * (w + g), h + 100), (28, 30, 34)); dd = ImageDraw.Draw(c)
        for i, (img, cap) in enumerate([(cur, "现状（prefab 静态拼）"), (new, "v4.5 原生化"), (r, "原生标杆")]):
            x = g + i * (w + g); c.paste(img.convert("RGB").resize((w, h), Image.LANCZOS), (x, 58))
            m.txt(dd, (x + w // 2, 30), cap, 22, (255, 214, 120, 255) if "v4" in cap else (220, 220, 220, 255))
        m.txt(dd, (g, h + 80), titles[k], 20, (180, 180, 180, 255), 0, "lm")
        c.save(HERE / f"v45_{k}_并排.png")
    (HERE / "parts_v45.json").write_text(json.dumps(PARTS, ensure_ascii=False, indent=1), encoding="utf-8")
    print("ok")


if __name__ == "__main__":
    main()
