# -*- coding: utf-8 -*-
"""远航赛效果图 v4.3：补 通行证购买 / 功勋页 / 段位介绍 / 名次奖励 四页（leader 11-16 清单 1~4 + PassShop）。
口径：页面型（功勋页）背景不改只换里面 UI；弹窗型（PassShop/段位介绍/名次奖励）的底板本身就是 UI 面板，换成原生弹窗框
（UIActvBattlePassPop：img_cm_bg_tanchu + img_cm_biaoti + img_cm_zhizuo_guanbianniu + img_cm_bg_ditu5/biaoti3），页上标「这页底板会换」。
道具/徽章/军衔/段位图标=实机截图原样（数据图）。文字=游戏字体重绘。只读工程。
"""
from pathlib import Path
import json, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageStat
import build_v3_main as m
import build_v3_pages as pg
import build_v4_native as v4

HERE = Path(__file__).parent
BR, BR2, RED, CRM, WHITE = v4.BR, v4.BR2, v4.RED, m.CREAM, v4.WHITE
PARTS = {}


def P(k, a, b, c=""): PARTS.setdefault(k, []).append({"部件": a, "来源": b, "说明": c})


def cut_auto(base, box, thr=38):
    """按裁剪框四角平均色抠掉底色（深蓝面板上的徽章/图标）。"""
    im = base.crop(box).convert("RGBA"); rgb = im.convert("RGB"); w, h = rgb.size
    cs = [rgb.getpixel(p) for p in [(1, 1), (w - 2, 1), (1, h - 2), (w - 2, h - 2)]]
    bg = tuple(sum(c[i] for c in cs) // 4 for i in range(3))
    diff = ImageChops.difference(rgb, Image.new("RGB", rgb.size, bg)).convert("L").point(lambda v: 255 if v > thr else 0)
    im.putalpha(diff.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1)))
    return im


def window(im, x0, y0, x1, y1, title, k):
    """原生弹窗：UIActvBattlePassPop/BG + BG/BG 标题 + btn_close。"""
    im.alpha_composite(m.sliced("Spirits/CommonNew/img_cm_bg_tanchu.png", x1 - x0, y1 - y0, 240, 120, 240, 120), (x0, y0))
    cx = (x0 + x1) // 2
    m.pc(im, m.sp("Spirits/CommonNew/img_cm_biaoti.png"), cx, y0 + 62)
    m.txt(ImageDraw.Draw(im), (cx, y0 + 62), title, 36, CRM, 2)
    m.pc(im, m.sp("Spirits/Common/Shared/img_cm_zhizuo_guanbianniu.png"), x1 - 50, y0 + 52)
    P(k, "弹窗底板 ⚠这页底板会换", "复用 Spirits/CommonNew/img_cm_bg_tanchu（UIActvBattlePassPop/BG，原生羊皮纸弹窗，九宫格 240/120）",
      "这是 UI 面板不是场景背景，按原生化换掉远航赛深蓝/金边自制面板")
    P(k, "弹窗标题条", "复用 Spirits/CommonNew/img_cm_biaoti（UIActvBattlePassPop/BG/BG）", "")
    P(k, "关闭钮", "复用 Spirits/Common/Shared/img_cm_zhizuo_guanbianniu（UIActvBattlePassPop/btn_close 104）", "")


def section(im, x0, x1, y, h, label):
    """原生小节：img_cm_bg_ditu5 底 + img_cm_bg_biaoti3 标题（UIActvBattlePassPop RewardAll/Title）。"""
    im.alpha_composite(m.sliced("Spirits/Common/Shared/img_cm_bg_ditu5.png", x1 - x0, h, 44, 44, 44, 44), (x0, y))
    im.alpha_composite(m.sliced("Spirits/Common/Shared/img_cm_bg_biaoti3.png", x1 - x0 - 24, 48, 19, 17, 19, 16), (x0 + 12, y + 10))
    m.txt(ImageDraw.Draw(im), ((x0 + x1) // 2, y + 34), label, 28, CRM, 1)


def dim_page(base):
    """弹窗后面的页面：沿用实机截图（已有遮罩）。"""
    return base.copy()


# ======================= 通行证购买 PassShop =======================
def passshop():
    base = m.live("S07_通行证购买_zhTW.png"); k = "passshop"
    under = m.live("R03_船队_zhTW.png").convert("RGB"); under = Image.blend(under, Image.new("RGB", under.size, (0, 0, 0)), 0.6).convert("RGBA")
    im = under; d = ImageDraw.Draw(im)                              # 弹窗下面＝船队页压暗（原生弹窗遮罩）
    window(im, 24, 150, 1056, 1560, "遠航通行證", k)

    m.txt(d, (540, 300), "解鎖更多遠航獎勵，成為船長助力全會", 30, BR, 0)
    P(k, "万圣插画底图 img_regatta_shop_bg", "去掉（码头/满月/幽灵船/南瓜/蝙蝠整张）", "原生购买弹窗无插画；南瓜问题随之消失")
    # 左：远航通行证
    section(im, 70, 520, 360, 860, "遠航通行證")
    m.txt(d, (295, 450), "解鎖遠航檔全部獎勵", 28, BR, 0)
    im.alpha_composite(m.sliced("Spirits/Common/Shared/img_cm_bg_biaoti3.png", 400, 48, 19, 17, 19, 16), (95, 500)); m.txt(d, (295, 524), "可獲得獎勵", 28, CRM, 1)
    for i, (x, y) in enumerate([(167, 1003), (300, 1003), (431, 1003), (167, 1157), (300, 1157), (431, 1157)]):
        it = base.crop((x - 50, y - 50, x + 50, y + 50)); m.pc(im, it, [170, 295, 420][i % 3], 640 + (i // 3) * 130)
    # 右：船长通行证
    section(im, 560, 1010, 360, 860, "船長通行證")
    im.alpha_composite(m.sliced("Spirits/Common/Shared/img_cm_bg_biaoti3.png", 400, 44, 19, 17, 19, 16), (585, 416)); m.txt(d, (785, 438), "包含遠航通行證全部內容", 24, (255, 220, 120, 255), 1)
    for i, (y, lab) in enumerate([(842, "船隻升級"), (894, "船長頭像框(限時)"), (946, "船長標識"), (998, "船長銘牌(限時)")]):
        ic = base.crop((590, y - 26, 642, y + 26)); m.pc(im, ic, 620, 500 + i * 54)
        m.txt(d, (660, 500 + i * 54), lab, 28, BR, 0, "lm")
    im.alpha_composite(m.sliced("Spirits/Common/Shared/img_cm_bg_biaoti3.png", 400, 48, 19, 17, 19, 16), (585, 712)); m.txt(d, (785, 736), "可獲得獎勵", 28, CRM, 1)
    for i, (x, y) in enumerate([(623, 1165), (725, 1165), (828, 1165), (932, 1165), (623, 1285), (725, 1285), (828, 1285), (932, 1285)]):
        it = base.crop((x - 42, y - 42, x + 42, y + 42)); m.pc(im, it, [630, 730, 840, 940][i % 4], 830 + (i // 4) * 100)
    # 推荐：原生折扣角标
    m.pc(im, m.fit(m.sp("Spirits/Common/Shared/img_gift_bg_Discount.png"), w=130), 985, 380); m.txt(d, (985, 380), "推薦", 30, WHITE, 2)
    P(k, "两档卡片", "复用 img_cm_bg_ditu5 + img_cm_bg_biaoti3（UIActvBattlePassPop RewardAll / RewardNow）", "两档并排、权益/奖励内容不变")
    P(k, "「推薦」角标", "复用 Spirits/Common/Shared/img_gift_bg_Discount（UIActvBattlePassPop/Discount，原生红色角标）", "替换 img_regatta_shop_tag")
    P(k, "道具/权益图标", "实机截图原样（数据图）", "")
    # 价格按钮：原生金按钮 + 代币（同 UIActvBattlePassPop 底部）
    for cx, price, tok in [(295, "$9.99", "100"), (785, "$29.99", "300")]:
        v4.gold_btn(im, cx, 1340, 300, 96, price)
        tk = base.crop((cx - 120 + (0 if cx < 500 else 0), 1600, cx + 120, 1650)) if False else None
        pg.capsule(im, cx, 1420, 170, 44, [], "", ""); m.txt(d, (cx + 10, 1420), tok, 26, CRM, 1)
        m.pc(im, m.fit(m.sp("Spirits/ActvGuildRegatta/img_regatta_merit_coin.png"), w=34), cx - 40, 1420)
    P(k, "价格按钮", "复用 img_cm_anniu_gold（原生金按钮，UIActvBattlePassPop 同款）", "价格/代币信息不变；⚠ 代币图标此处用功勋币示意，实装用原代币图")
    return base, im


# ======================= 功勋页（页面型：背景不改） =======================
def merit():
    base = m.live("S05_功勋页_zhTW.png"); im = base.copy(); d = ImageDraw.Draw(im); k = "merit"
    P(k, "页面背景/海图板", "远航赛现役原件", "背景不改")
    im.alpha_composite(m.sliced(v4.CARD2[0], 960, 274, *v4.CARD2[1]), (60, 136))
    md = cut_auto(base, (140, 160, 270, 400)); m.pc(im, md, 205, 272)
    m.txt(d, (330, 190), "未授銜", 38, BR, 0, "lm")
    coin = m.fit(m.sp("Spirits/ActvGuildRegatta/img_regatta_merit_coin.png"), w=40); im.alpha_composite(coin, (330, 232)); m.txt(d, (380, 252), "本期個人功勳: 0", 28, BR, 0, "lm")
    v4.progress(im, 330, 292, 650, 30, 0.0)
    m.txt(d, (330, 360), "距「見習水手」還差 100", 28, BR2, 0, "lm")
    P(k, "当前军衔卡", "复用 img_ledger_bg_taizhangliebiao2（原生带边米色面板）+ img_TXDS_pd_5/pd_1 进度条", "替换深蓝金边卡；军衔徽章实机原样")
    rows = [(446, 617, "見習水手", "100"), (638, 809, "熟練水手", "300"), (830, 1001, "大副", "600"), (1025, 1193, "航海長", "900"), (1217, 1387, "傳奇船長", "1,200")]
    for y0, y1, name, need in rows:
        cy = (y0 + y1) // 2
        md = cut_auto(base, (130, y0 + 6, 245, y1 - 6))
        im.alpha_composite(m.sliced(v4.ROW[0], 930, y1 - y0 + 6, *v4.ROW[1]), (75, y0 - 3))
        m.pc(im, md, 188, cy)
        m.txt(d, (300, cy - 22), name, 34, BR, 0, "lm"); m.txt(d, (300, cy + 24), f"個人功勳達 {need}", 28, BR2, 0, "lm")
        m.txt(d, (930, cy), "未達成", 28, BR2, 0)
    P(k, "军衔行", "复用 Spirits/Common/Shared/img_ledger_bg_taizhangliebiao（原生米色行）", "替换深蓝金边行；军衔名/门槛/状态不变")
    P(k, "「查看个人功勋榜」按钮", "现役 img_cm_anniu_gold（原生件）", "不动")
    pg.bar_b2(im, 5, PARTS[k])
    return base, im


# ======================= 段位介绍 League（弹窗） =======================
def league():
    base = m.live("S09_排名页叹号_段位介绍_zhTW.png"); im = dim_page(base); d = ImageDraw.Draw(im); k = "league"
    window(im, 24, 200, 1056, 1800, "段位介紹", k)
    m.txt(d, (540, 360), "每期結束按組內名次與積分結算升降段，下一期生效；", 26, BR, 0)
    m.txt(d, (540, 396), "段位屬於公會，跨期保留", 26, BR, 0)
    rows = [(588, "傳奇聯賽", ["已是最高段位", "組內後 2 名且積分 ≤ 20,000 降段"]),
            (804, "史詩聯賽", ["組內前 2 名且積分 ≥ 15,000 升段", "組內後 2 名且積分 ≤ 15,000 降段"]),
            (1022, "黃金聯賽", ["組內前 2 名且積分 ≥ 10,000 升段", "組內後 4 名且積分 ≤ 10,000 降段"]),
            (1241, "白銀聯賽", ["組內前 4 名且積分 ≥ 6,000 升段", "組內後 2 名且積分 ≤ 6,000 降段"]),
            (1457, "青銅聯賽", ["積分達 3,000 直接升段", "不降段"])]
    for cy, name, lines in rows:
        bd = cut_auto(base, (104, cy - 82, 234, cy + 78))
        im.alpha_composite(m.sliced(v4.ROW[0], 930, 196, *v4.ROW[1]), (75, cy - 98))
        m.pc(im, bd, 168, cy)
        m.txt(d, (270, cy - 52), name, 32, BR, 0, "lm")
        for j, ln in enumerate(lines):
            m.txt(d, (270, cy + 2 + j * 38), ln, 26, BR2, 0, "lm")
        m.txt(d, (985, cy + 66), "查看名次獎勵 ›", 24, (60, 130, 40, 255), 0, "rm")
        if name == "青銅聯賽":
            pg.capsule(im, 760, cy - 52, 160, 42, [], "", ""); m.txt(d, (760, cy - 52), "本期段位", 24, (140, 235, 100, 255), 1)
    m.txt(d, (540, 1640), "本組參賽公會不足 6 家時本期不升降段", 26, BR, 0)
    P(k, "段位行", "复用 img_ledger_bg_taizhangliebiao（原生米色行）", "5 段位规则文字不变；段位徽章实机原样")
    P(k, "「查看名次奖励」链接", "原生绿色链接字（同 UIHelper 链接样式）", "交互不变")
    P(k, "「本期段位」标签", "复用 Common_frame_blackBg", "")
    return base, im


# ======================= 名次奖励 RankReward（弹窗，照 排名獎勵） =======================
def rankreward():
    base = m.live("S04_名次奖励_zhTW.png"); im = dim_page(base); d = ImageDraw.Draw(im); k = "rankreward"
    window(im, 24, 140, 1056, 1800, "名次獎勵", k)
    for i, x in enumerate([163, 348, 540, 725, 912]):
        ic = cut_auto(base, (x - 70, 300, x + 70, 430)); m.pc(im, ic, x, 360)
    m.txt(d, (163, 440), "本期", 24, (60, 130, 40, 255), 0)
    P(k, "段位页签 5 个", "段位徽章实机原样；选中框照原生", "本期段位标识不变")
    m.pc(im, m.sliced("Spirits/CommonNew/img_cm_anniu_fenye2.png", 300, 74, 36, 0, 36, 0), 390, 500); m.txt(d, (390, 500), "公會排名", 30, BR, 0)
    m.pc(im, m.sliced("Spirits/CommonNew/img_cm_anniu_fenye1.png", 300, 74, 36, 0, 36, 0), 690, 500); m.txt(d, (690, 500), "個人排名", 30, CRM, 1)
    P(k, "公会/个人切换", "复用 img_cm_anniu_fenye1/2（原生页签，排名页同款）", "")
    m.txt(d, (540, 572), "公會榜：活動結束按組內名次發給首個公會是本會的成員", 24, BR, 0)
    medal = {1: "img_cm_rank_icon_1st.png", 2: "img_cm_rank_icon_2ed.png", 3: "img_cm_rank_icon_3th.png"}
    band = {1: "img_cm_rankbg_icon_1st.png", 2: "img_cm_rankbg_icon_2ed.png", 3: "img_cm_rankbg_icon_3th.png"}
    rows = [(689, 1, [420, 571]), (869, 2, [420, 571]), (1049, 3, [420]), (1234, "4~6", [420]), (1416, "7~12", [420])]
    for cy, r, xs in rows:
        im.alpha_composite(m.sliced(v4.ROW[0], 930, 160, *v4.ROW[1]), (75, cy - 80))
        if isinstance(r, int):
            bg = m.fit(m.sp("Spirits/Common/Shared/" + band[r]), h=156); im.alpha_composite(bg.crop((0, 0, min(bg.width, 240), bg.height)), (80, cy - 78))
            m.pc(im, m.fit(m.sp("Spirits/Common/Shared/" + medal[r]), h=120), 170, cy)
        else:
            m.txt(d, (175, cy), r, 40, BR, 0)
        for j, x in enumerate(xs):
            it = base.crop((x - 48, cy - 48, x + 48, cy + 48)); m.pc(im, it, 400 + j * 120, cy)
    P(k, "名次行", "复用 img_ledger_bg_taizhangliebiao + img_cm_rankbg_icon_1st/2ed/3th（缎带）+ img_cm_rank_icon_1st/2ed/3th（奖章）", "照魔海回聲「排名獎勵」原生；奖励道具实机原样")
    im.alpha_composite(m.sliced(v4.CARD2[0], 940, 84, *v4.CARD2[1]), (70, 1640))
    m.txt(d, (540, 1682), "我的公會 · 青銅聯賽 · 當前組內第 5 名", 28, BR, 0)
    P(k, "我的名次条", "复用 img_ledger_bg_taizhangliebiao2（原生带边米条，同排名獎勵底部「我的排名」）", "")
    return base, im


def sbs(name, cur, new, ref, title):
    sc = 0.42; w, h = round(1080 * sc), round(1920 * sc); g = 16
    cols = [(cur, "现状（MuMu 11-16）"), (new, "v4.3 原生化"), (ref, "原生标杆（MuMu 实机）")]
    c = Image.new("RGB", (g + 3 * (w + g), h + 100), (28, 30, 34)); dd = ImageDraw.Draw(c)
    for i, (im, cap) in enumerate(cols):
        x = g + i * (w + g); c.paste(im.convert("RGB").resize((w, h), Image.LANCZOS), (x, 58))
        m.txt(dd, (x + w // 2, 30), cap, 22, (255, 214, 120, 255) if "v4" in cap else (220, 220, 220, 255))
    m.txt(dd, (g, h + 80), title, 20, (180, 180, 180, 255), 0, "lm")
    p = HERE / f"v43_{name}_并排.png"; c.save(p); return p


def main():
    refs = {"passshop": "N08_原生BP购买弹窗_公會集結令_zhTW.png", "merit": "N05_原生_赛季奖励_zhTW.png",
            "league": "N05_原生_赛季奖励_zhTW.png", "rankreward": "N05_原生_赛季奖励_zhTW.png"}
    titles = {"passshop": "通行证购买弹窗：⚠底板会换（弹窗面板）→ 原生 BP 购买弹窗；万圣插画随之去掉",
              "merit": "功勋页：背景不改；军衔卡/军衔行换原生米色件",
              "league": "段位介绍弹窗：⚠底板会换（弹窗面板）→ 原生弹窗 + 米色行",
              "rankreward": "名次奖励弹窗：⚠底板会换（弹窗面板）→ 照 排名獎勵 原生"}
    for key, fn in [("passshop", passshop), ("merit", merit), ("league", league), ("rankreward", rankreward)]:
        cur, new = fn()
        new.convert("RGB").save(HERE / f"v43_{key}.png")
        sbs(key, cur, new, m.live(refs[key]), titles[key])
    (HERE / "parts_v43.json").write_text(json.dumps(PARTS, ensure_ascii=False, indent=1), encoding="utf-8")
    print("ok")


if __name__ == "__main__":
    main()
