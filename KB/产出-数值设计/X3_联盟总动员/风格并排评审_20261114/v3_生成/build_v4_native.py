# -*- coding: utf-8 -*-
"""远航赛效果图 v4（用户 11-16 反馈：任务/排名「背景不改、改里面的 UI 和字体」；奖励页、BP 页「大改」）。
做法：内部控件全部换成 X3 现役原生件重新排版（标杆=MuMu 实机 N03 公會集結令 BP / N05 排名獎勵 / N07 榮耀榜），
信息与交互不变；道具/徽章/头像等数据图从实机截图裁出原样复用；文字用游戏字体重绘。只读工程。
"""
from pathlib import Path
import json, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import build_v3_main as m
import build_v3_pages as pg

HERE = Path(__file__).parent
BR = (92, 60, 32, 255); BR2 = (140, 98, 58, 255); RED = (205, 60, 40, 255); GREEN = (70, 160, 40, 255)
CRM = m.CREAM; WHITE = (255, 255, 255, 255)
PARTS = {}


def P(page, part, src, note=""):
    PARTS.setdefault(page, []).append({"部件": part, "来源": src, "说明": note})


def cut(base, box, bg=None, thr=40):
    """从实机截图裁数据图（道具/徽章/头像）；bg 给定时把接近底色的像素抠掉。"""
    im = base.crop(box)
    if bg is None:
        return im
    rgb = im.convert("RGB")
    diff = ImageChops.difference(rgb, Image.new("RGB", rgb.size, bg)).convert("L").point(lambda v: 255 if v > thr else 0)
    im.putalpha(diff.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1)))
    return im


def card(w, h, rel="Spirits/CommonNew/img_ledger_bg_taizhangliebiao4.png", b=(36, 36, 36, 36)):
    return m.sliced(rel, w, h, *b)


ROW = ("Spirits/Common/Shared/img_ledger_bg_taizhangliebiao.png", (51, 47, 51, 45))   # l,t,r,b
CARD4 = ("Spirits/CommonNew/img_ledger_bg_taizhangliebiao4.png", (36, 36, 36, 36))
CARD2 = ("Spirits/CommonNew/img_ledger_bg_taizhangliebiao2.png", (53, 46, 50, 46))


def sl(spec, w, h): return m.sliced(spec[0], w, h, *spec[1])


def gold_btn(im, cx, cy, w, h, label):
    pc = m.sliced("Spirits/CommonNew/img_cm_anniu_gold.png", w, h, 36, 0, 36, 0)
    m.pc(im, pc, cx, cy); m.txt(ImageDraw.Draw(im), (cx, cy), label, 30, BR, 0)


def progress(im, x, y, w, h, frac):
    im.alpha_composite(m.sliced("Spirits/WorldTend/img_TXDS_pd_5.png", w, h, 0, 6, 0, 7), (x, y))
    if frac > 0:
        im.alpha_composite(m.sliced("Spirits/WorldTend/img_TXDS_pd_1.png", max(28, int(w * frac)), h, 13, 3, 14, 4), (x, y))


# ======================= 任务页：背景不动，里面重做 =======================
def task():
    base = m.live("R02b_任务选中面板_zhTW.png"); im = base.copy(); d = ImageDraw.Draw(im); pgk = "task"
    P(pgk, "页面背景/海图板/绳索边", "远航赛现役原件", "按用户 11-16 意见：背景不改")
    # 小节标题：原生铜色标题条 img_cm_biaoti（排名獎勵/确认窗标题件）
    for cy, lab, pcx, pw, n in [(271, "個人任務", 828, 278, "5"), (617, "公會任務", 799, 342, "60")]:
        clean = base.crop((101, cy - 40, 976, cy - 34)).resize((875, 74))
        im.paste(clean, (101, cy - 37))
        m.pc(im, m.fit(m.sp("Spirits/CommonNew/img_cm_biaoti.png"), w=420).resize((420, 62)), 320, cy)
        m.txt(d, (320, cy), lab, 32, CRM, 2)
        pg.capsule(im, pcx, cy, pw, 50, [], "", "")
        m.txt(d, (pcx + 10, cy), "刷新剩餘 ", 26, CRM, 2, "rm"); m.txt(d, (pcx + 10, cy), n, 26, (140, 235, 100, 255), 2, "lm")
    P(pgk, "小节标题条", "复用 Spirits/CommonNew/img_cm_biaoti（UIRankReward 标题线，原生铜色标题条）", "替换 img_regatta_section_header；舵轮小图标并入标题条")
    P(pgk, "刷新剩余胶囊", "复用 HighQualitySprite/Common_frame_blackBg", "")
    # 参赛次数
    clean = base.crop((300, 120, 780, 136)).resize((480, 110)); im.paste(clean, (300, 120))
    pg.capsule(im, 540, 175, 415, 64, [], "", "")
    m.txt(d, (515, 175), "參賽次數: ", 28, CRM, 2, "rm"); m.txt(d, (515, 175), "15/15", 28, (140, 235, 100, 255), 2, "lm")
    m.pc(im, m.fit(m.sp("NewSprite/Common/button/Common_Button_GraphicBg.png"), w=55), 708, 175)
    m.pc(im, m.fit(m.sp("NewSprite/Common/WhiteImg/Common_WhiteImg_Add.png"), w=30), 708, 175)
    P(pgk, "参赛次数 + 加号", "复用 Common_frame_blackBg + Common_Button_GraphicBg + Common_WhiteImg_Add（IPO）", "")
    # 任务格：原生米色卡 + 品质道具方块 + 卡内棕字状态
    caps = [["+90", "+300", "+50"], ["進行中", "+110", "+110"], ["+50", "+90", "+170"]]
    cols = [(113, 384), (403, 672), (696, 965)]; rows = [(660, 924), (948, 1207), (1236, 1469)]
    bgfill = base.crop((400, 930, 680, 946)).resize((880, 830))
    im.paste(bgfill, (100, 650))
    for ri, (y0, y1) in enumerate(rows):
        for ci, (x0, x1) in enumerate(cols):
            w, h = x1 - x0, 264
            cd = sl(CARD4, w, h); im.alpha_composite(cd, (x0, y0))
            icon = base.crop((x0 + 16, y0 + 16, x1 - 16, y0 + 214)).resize((w - 56, 170))
            im.alpha_composite(icon.convert("RGBA"), (x0 + 28, y0 + 22))
            cap = caps[ri][ci]
            if cap == "進行中":
                av = cut(base, (x0 + 8, y0 + 85, x0 + 92, y0 + 170))
                im.alpha_composite(av, (x0 + 12, y0 + 70))
                m.txt(d, (x0 + w // 2, y0 + 222), "進行中", 28, BR, 0)
            else:
                coin = m.fit(m.sp("Spirits/ActvGuildRegatta/img_regatta_merit_coin.png"), w=40)
                im.alpha_composite(coin, (x0 + w // 2 - 58, y0 + 202))
                m.txt(d, (x0 + w // 2 - 12, y0 + 222), cap, 30, BR, 0, "lm")
    P(pgk, "任务格底", "复用 Spirits/CommonNew/img_ledger_bg_taizhangliebiao4（原生米色卡，九宫格 36）", "替换 img_regatta_task_q* 外框发光")
    P(pgk, "任务图标+品质方块", "实机截图原样（数据图）", "品质色（蓝/金/紫）保留在图标方块上")
    P(pgk, "格内状态/功勋", "游戏字体棕字（原生卡上文字色）+ 远航赛功勋币", "进行中/+N 信息不变；头像保留")
    # 详情面板：原生米色面板 + 原生进度条 + 原生金按钮
    pnl = sl(CARD2, 900, 252); im.alpha_composite(pnl, (90, 1466))
    ic = base.crop((113 + 16, 660 + 16, 384 - 16, 660 + 214)).resize((130, 112)); im.alpha_composite(ic.convert("RGBA"), (122, 1500))
    m.txt(d, (290, 1515), "使用170,000個馴養經驗", 30, BR, 0, "lm")
    progress(im, 290, 1545, 640, 30, 0.0); m.txt(d, (610, 1560), "0/170,000", 24, WHITE, 2)
    pg.capsule(im, 400, 1612, 220, 46, [], "", "")
    m.pc(im, m.tint(m.fit(m.sp("NewSprite/Common/WhiteImg/Common_WhiteImg_time.png"), h=26), (255, 241, 185)), 320, 1612)
    m.txt(d, (340, 1612), "08:00:00", 26, CRM, 1, "lm")
    coin = m.fit(m.sp("Spirits/ActvGuildRegatta/img_regatta_merit_coin.png"), w=40); im.alpha_composite(coin, (130, 1640)); m.txt(d, (176, 1660), "+90", 28, BR, 0, "lm")
    gold_btn(im, 820, 1660, 260, 80, "接取任務")
    P(pgk, "底部详情面板", "复用 img_ledger_bg_taizhangliebiao2（原生带边米色面板）", "位置/内容/按钮不变")
    P(pgk, "进度条", "复用 Spirits/WorldTend/img_TXDS_pd_5 / pd_1（UIActvBattlePass Slider）", "")
    P(pgk, "接取按钮", "复用 Spirits/CommonNew/img_cm_anniu_gold（原生金按钮）", "文字棕色，接取/前往/领奖切换不变")
    pg.bar_b2(im, 1, PARTS[pgk])
    return base, im


# ======================= 排名页：背景不动，里面重做 =======================
def rank():
    base = m.live("R05_排名_zhTW.png"); im = base.copy(); d = ImageDraw.Draw(im); k = "rank"
    P(k, "页面背景/海图板", "远航赛现役原件", "背景不改")
    # （背景不动：新行和本人条正好盖住旧件，不再整块补底）     # 清掉内部旧件（取同板空白区）
    im.paste(base.crop((200, 120, 880, 215)), (200, 120))                                         # 公会/个人切换（原生件）保留
    im.paste(base.crop((930, 135, 995, 200)), (930, 135))
    P(k, "公会/个人排名切换", "现役 img_cm_anniu_fenye1/2（原本就是原生件）", "不动")
    pg.keep_masked(im, base, (55, 320, 352, 735)); pg.keep_masked(im, base, (368, 268, 712, 735)); pg.keep_masked(im, base, (748, 330, 1040, 735))
    P(k, "前三名领奖台", "远航赛现役原件（用户 11-16：1/2/3 这块不用换）", "原样保留")
    # 第4名行
    im.alpha_composite(sl(ROW, 870, 160), (105, 770))
    m.txt(d, (190, 850), "4", 46, BR, 0)
    e4 = cut(base, (340, 795, 450, 920), (247, 240, 225)); e4 = m.fit(e4, h=110); m.pc(im, e4, 400, 850)
    im.alpha_composite(base.crop((495, 800, 530, 830)), (495, 805))
    m.txt(d, (545, 818), "[EFF]TheDevs", 32, BR, 0, "lm")
    coin = m.fit(m.sp("Spirits/ActvGuildRegatta/img_regatta_merit_coin.png"), w=42); im.alpha_composite(coin, (495, 860)); m.txt(d, (548, 882), "110", 30, BR2, 0, "lm")
    P(k, "第4名起行", "复用 Spirits/Common/Shared/img_ledger_bg_taizhangliebiao（UIRankTemplate/Bg 原生排行行）", "名次/会徽/国旗/会名/功勋不变")
    # 本人条：照榮耀榜底部「未上榜」行
    im.alpha_composite(sl(CARD2, 940, 100), (70, 1480))
    m.txt(d, (540, 1530), "我的公會暫未上榜", 32, BR, 0)
    P(k, "我的公会名次条", "复用 img_ledger_bg_taizhangliebiao2（原生带边米色条）", "替换 img_regatta_pill_bg")
    im.paste(base.crop((355, 1588, 725, 1682)), (355, 1588))
    P(k, "名次奖励按钮", "现役 img_cm_anniu_gold（原生件）", "不动")
    pg.bar_b2(im, 3, PARTS[k])
    return base, im


# ======================= 奖励页：大改（照 排名獎勵 原生列表） =======================
def reward():
    base = m.live("R04_奖励_zhTW.png"); im = base.copy(); d = ImageDraw.Draw(im); k = "reward"
    P(k, "页面背景/海图板/绳索边", "远航赛现役原件", "按用户 11-16 意见：背景不改（v4 铺的羊皮纸大面板已退回）")
    m.pc(im, m.fit(m.sp("Spirits/CommonNew/img_cm_biaoti.png"), w=860).resize((860, 84)), 538, 258)
    m.txt(d, (540, 258), "公會積分 0 · 個人功勳 0", 32, CRM, 2)
    P(k, "汇总条", "复用 Spirits/CommonNew/img_cm_biaoti（原生铜色标题条）", "")
    data = [("750", None, "還差 750 積分"), ("1,800", None, "還差 1,800 積分"), ("3,000", "50", "還差 3,000 積分"),
            ("4,200", "50", "還差 4,200 積分"), ("5,700", "100", "還差 5,700 積分"), ("7,200", "100", "還差 7,200 積分")]
    for i, (gs, pm, left) in enumerate(data):
        y = 308 + i * 200; cy = y + 90                      # 行位置/尺寸与现役 Row 879×182 一致，盖住旧行
        im.alpha_composite(sl(ROW, 884, 184), (98, y - 2))
        item = base.crop((592, y + 38, 700, y + 146)).convert("RGBA")
        m.pc(im, item, 646, cy)
        if pm:
            m.txt(d, (140, cy - 22), f"公會積分 {gs}", 32, BR, 0, "lm")
            m.txt(d, (140, cy + 24), "需個人功勳 ", 26, BR2, 0, "lm"); m.txt(d, (292, cy + 24), pm, 26, RED, 0, "lm")
        else:
            m.txt(d, (140, cy), f"公會積分 {gs}", 32, BR, 0, "lm")
        m.txt(d, (860, cy - 18), left.split(" ", 1)[0], 24, BR2, 0)
        m.txt(d, (860, cy + 16), left.split(" ", 1)[1], 28, BR, 0)
    part = sl(ROW, 884, 184).crop((0, 0, 884, 66)); im.alpha_composite(part, (98, 1506))   # 第 7 行露出部分（列表视口裁切）
    P(k, "奖励行", "复用 Spirits/Common/Shared/img_ledger_bg_taizhangliebiao（排名獎勵/榮耀榜原生米色行）", "替换 img_regatta_row_panel 深蓝金边行")
    P(k, "行内文字", "游戏字体，原生棕字色（米色底）", "门槛/需个人功勋/还差 信息不变；可领时为原生金按钮 BtnClaim（本账号无可领行，未实机）")
    P(k, "道具图标", "实机截图原样（数据图，含数量）", "")
    P(k, "一键领取 BtnClaimAll", "现役 img_cm_anniu_gold（原生件）", "在列表下方，本截图视口外，不画")
    pg.bar_b2(im, 2, PARTS[k])
    return base, im


# ======================= BP（船队通行证）页：大改（照 公會集結令 原生 BP） =======================
def fleet():
    base = m.live("R03_船队_zhTW.png"); im = base.copy(); d = ImageDraw.Draw(im); k = "fleet"
    P(k, "页面背景、船只展示卡（Lv.0 未改装 / Hellwheel 號）", "远航赛现役原件", "船只展示是远航赛专属，X3 无同类可替，不动")
    # 阶段轨：原生进度条 + BP 菱形节点
    im.paste(base.crop((60, 455, 1020, 470)).resize((960, 130)), (60, 455))
    progress(im, 150, 478, 780, 24, 0.0)
    for i, (x, lab) in enumerate([(160, "配色升級"), (410, "船體升級"), (665, "船體進階"), (915, "特效升級")]):
        m.pc(im, m.fit(m.sp("Spirits/Activity/ui_battlepass_point_2.png"), w=64), x, 490)
        m.txt(d, (x, 490), str(i + 1), 28, CRM, 2)
        m.txt(d, (x, 548), lab, 30, CRM, 2)
    P(k, "船队阶段轨 1~4", "复用 img_TXDS_pd_5/pd_1（原生进度条）+ Spirits/Activity/ui_battlepass_point_2（BP 未达成菱形）", "替换 img_regatta_stage_track/dot；4 阶段与文案不变")
    # 公会增益 + 船长数
    im.paste(base.crop((60, 585, 1020, 595)).resize((960, 140)), (60, 585))
    m.pc(im, m.sliced("HighQualitySprite/Common_frame_blackBg.png", 900, 60, 16, 16, 16, 15), 540, 630)
    m.txt(d, (110, 630), "公會增益 Lv.0", 30, (140, 235, 100, 255), 2, "lm"); m.txt(d, (340, 630), "全會每人任務刷新 +0", 28, CRM, 2, "lm")
    m.txt(d, (540, 700), "0 位船長 · 再 1 位升 Lv.1", 26, CRM, 2)
    P(k, "公会增益条", "复用 Common_frame_blackBg", "")
    # 船长通行证专属：原生米色面板 + 铜色标题条
    im.alpha_composite(sl(CARD4, 890, 200), (95, 735))
    m.pc(im, m.fit(m.sp("Spirits/CommonNew/img_cm_biaoti.png"), w=420).resize((420, 56)), 540, 745)
    m.txt(d, (540, 745), "船長通行證專屬", 28, CRM, 2)
    for x, lab, box in [(215, "船隻升級", (175, 785, 255, 865)), (410, "船長頭像框(限時)", (370, 785, 450, 865)),
                        (645, "船長標識", (605, 785, 685, 865)), (860, "船長銘牌(限時)", (815, 785, 905, 865))]:
        ic = cut(base, box, (25, 55, 105), 60); m.pc(im, ic, x, 830)
        m.txt(d, (x, 895), lab, 26, BR, 0)
    P(k, "船长通行证专属 4 权益", "复用 img_ledger_bg_taizhangliebiao4 + img_cm_biaoti；权益图标为实机原样", "替换 img_regatta_perk_frame/title")
    # 通行证区：照 UIActvBattlePass 结构
    P(k, "通行证区羊皮纸板", "远航赛现役原件（撕边羊皮纸）", "按「背景不改」保留；⚠ 它算 UI 面板还是背景待用户确认，v4 曾换成米色面板")
    # 擦掉旧通行证 UI：用同一块羊皮纸右侧空白边（x950~990）横向平铺补底，羊皮纸板本身不换
    tile = base.crop((622, 972, 682, 1030))                      # 同一块羊皮纸上的干净区域（旧「当前功勋」胶囊右侧）
    for yy in range(968, 1615, tile.height):
        for xx in range(122, 958, tile.width):
            t = tile.crop((0, 0, min(tile.width, 958 - xx), min(tile.height, 1615 - yy))); im.paste(t, (xx, yy))
    p2 = base.crop((625, 968, 665, 1032))
    for x in range(126, 640, 40):
        im.paste(p2.crop((0, 0, min(40, 640 - x), p2.height)), (x, 968))
    # 等级条：照 公會集結令（UIActvBattlePassScore/Content/Level）——圆形卷轴钮 + 木条 + N級 + 进度条（用户 11-16：不要「当前功勋」胶囊，就是这个布局）
    im.alpha_composite(m.sliced("Spirits/Activity/img_Activity_woodenstake_jdt_1.png", 790, 66, 15, 13, 16, 16), (165, 967))
    m.pc(im, m.fit(m.sp("Spirits/Activity/img_Activity_yjrq_rule.png"), w=112), 168, 1000)
    m.txt(d, (262, 1000), "0級", 34, CRM, 2, "lm")
    im.alpha_composite(m.sliced("Spirits/Common/Shared/img_VIP_bg_jindutiao_1.png", 590, 40, 12, 12, 12, 12), (345, 980))
    m.txt(d, (640, 1000), "0 / 50", 28, WHITE, 2)
    P(k, "等级条（替换「当前功勋」胶囊）", "复用 UIActvBattlePassScore/Content/Level：img_Activity_yjrq_rule（圆钮）+ img_Activity_woodenstake_jdt_1（木条）+ img_VIP_bg_jindutiao_1 / img_TXDS_jindutiao1（进度条）", "显示 0級 0/50（功勋达 50 升 1 级）；原生右侧「+」买级按钮远航赛没有该功能，不加")
    # 列顺序（用户 11-16）：等级 → 免费 → 远航 → 船长，照 UIActvBattlePass 等级列在最左
    LVX = 165
    colx = {"free": (213, 455), "voy": (463, 705), "cap": (713, 955)}
    for key, bgrel, bd, icon, lab, lock in [("free", "img_Activity_bg_integral_2.png", (28, 0, 4, 0), "img_Activity_icon_integral_1.png", "免費", False),
                                            ("voy", "img_Activity_bg_integral_4.png", (4, 0, 4, 0), "img_Activity_icon_integral_2.png", "遠航通行證", True),
                                            ("cap", "img_Activity_bg_integral_3.png", (4, 0, 28, 0), "img_Activity_icon_integral_3.png", "船長通行證", True)]:
        x0, x1 = colx[key]; cx = (x0 + x1) // 2
        band = m.sliced("Spirits/Activity/" + bgrel, x1 - x0 + 8, 112, *bd)
        under = Image.new("RGBA", band.size, (236, 214, 170, 255)); under.putalpha(band.split()[3].point(lambda a: 255 if a > 10 else 0))
        im.alpha_composite(under, (x0 - 4, 1042)); im.alpha_composite(band, (x0 - 4, 1042))
        m.pc(im, m.fit(m.sp("Spirits/Activity/" + icon), h=88), cx, 1096)
        if lock:
            m.pc(im, m.fit(m.sp("Spirits/Activity/img_battlepass_icon_lock.png"), h=34), cx + 40, 1118)
    lv = m.fit(m.sp("Spirits/Activity/img_battlepass_bg_2.png"), w=78); m.pc(im, lv, LVX, 1095)
    m.txt(d, (LVX, 1079), "等級", 20, CRM, 1); m.txt(d, (LVX, 1111), "0", 28, CRM, 1)
    P(k, "三轨表头", "复用 UIActvBattlePassScore/Content/Title：img_Activity_bg_integral_2/4/3 色带 + img_Activity_icon_integral_1/2/3 铜/银/金船图标 + img_battlepass_icon_lock", "照 公會集結令：只留船图标和锁，不加文字（用户 11-16）")
    P(k, "等级徽", "复用 Spirits/Activity/img_battlepass_bg_2（UIActvBattlePass Title/Value/Bg）", "")
    # 轨道竖线 + 节点
    d.rectangle((LVX - 6, 1155, LVX + 6, 1612), fill=(70, 45, 25, 255))
    srcrows = [1155, 1335, 1515]
    for ri, y in enumerate([1160, 1320, 1480]):
        h = 158 if ri < 2 else 134
        m.pc(im, m.fit(m.sp("Spirits/Activity/ui_battlepass_point_2.png"), w=58), LVX, y + h // 2)
        m.txt(d, (LVX, y + h // 2), ["50", "100", "150"][ri], 20, CRM, 1)
        for key, rel, b in [("free", "Spirits/Activity/ui_battlepass_bg_3.png", (177, 0, 24, 0)), ("voy", "Spirits/Activity/ui_battlepass_bg_4.png", (201, 0, 23, 0)),
                            ("cap", "Spirits/Activity/ui_battlepass_bg_4.png", (201, 0, 23, 0))]:
            x0, x1 = colx[key]
            im.alpha_composite(m.sliced(rel, x1 - x0, h - 10, *b), (x0, y))
            sx = {"free": 200, "voy": 500, "cap": 760}[key]
            it = base.crop((sx, srcrows[ri], sx + 115, min(srcrows[ri] + 108, 1610))).convert("RGBA")
            m.pc(im, it, (x0 + x1) // 2, y + (h - 10) // 2)
            if key != "free":
                # 照 公會集結令 / BattlePassRwdItem/Lock：锁压在道具图标左上角
                icx, icy = (x0 + x1) // 2, y + (h - 10) // 2
                m.pc(im, m.fit(m.sp("Spirits/Memory/img_remember_icon_lock.png"), w=32), icx - 50, icy - 44)
    P(k, "奖励格", "复用 Spirits/Activity/ui_battlepass_bg_3（免费）/ ui_battlepass_bg_4（付费）（UIActvBattlePass BattlePassItem/Bg）", "替换 img_regatta_bp_cell_*；道具图为实机原样")
    P(k, "等级节点", "复用 Spirits/Activity/ui_battlepass_point_2（BP 未达成菱形）", "替换 img_regatta_bp_node；门槛 50/100/150 不变；等级列移到最左（用户 11-16）")
    P(k, "锁", "复用 Spirits/Memory/img_remember_icon_lock（BattlePassRwdItem/Lock）", "压在道具图标左上角（照 公會集結令，用户 11-16 指正）")
    gold_btn(im, 540, 1680, 740, 84, "解鎖通行證 · 成為船長 ›")
    P(k, "解锁按钮", "现役 img_cm_anniu_gold（原生件）", "文案/交互不变")
    pg.bar_b2(im, 4, PARTS[k])
    return base, im


def sbs(name, cur, new, ref, title):
    sc = 0.42; w, h = round(1080 * sc), round(1920 * sc); g = 16
    cols = [(cur, "现状（MuMu 11-16）"), (new, "v4 原生重做"), (ref, "原生标杆（MuMu 实机）")]
    c = Image.new("RGB", (g + 3 * (w + g), h + 100), (28, 30, 34)); dd = ImageDraw.Draw(c)
    for i, (im, cap) in enumerate(cols):
        x = g + i * (w + g); c.paste(im.convert("RGB").resize((w, h), Image.LANCZOS), (x, 58))
        m.txt(dd, (x + w // 2, 30), cap, 22, (255, 214, 120, 255) if "v4" in cap else (220, 220, 220, 255))
    m.txt(dd, (g, h + 80), title, 20, (180, 180, 180, 255), 0, "lm")
    p = HERE / f"v4_{name}_并排.png"; c.save(p); return p


def main():
    refs = {"task": "N03_原生_公會集結令_zhTW.png", "rank": "N07_原生_荣耀榜_zhTW.png", "reward": "N05_原生_赛季奖励_zhTW.png", "fleet": "N03_原生_公會集結令_zhTW.png"}
    titles = {"task": "任务页：背景不改；格子/标题/详情面板/字体换原生件", "rank": "排名页：背景不改；领奖台/行/本人条换原生件（照 榮耀榜）",
              "reward": "奖励页：大改，照 排名獎勵 原生列表重排", "fleet": "船队通行证页：大改，照 公會集結令 原生 BP 重排"}
    for key, fn in [("task", task), ("rank", rank), ("reward", reward), ("fleet", fleet)]:
        cur, new = fn()
        new.convert("RGB").save(HERE / f"v4_{key}.png")
        sbs(key, cur, new, m.live(refs[key]), titles[key])
    (HERE / "parts_v4.json").write_text(json.dumps(PARTS, ensure_ascii=False, indent=1), encoding="utf-8")
    print("ok")


if __name__ == "__main__":
    main()
