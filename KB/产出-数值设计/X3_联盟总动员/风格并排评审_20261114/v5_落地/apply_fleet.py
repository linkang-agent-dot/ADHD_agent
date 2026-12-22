# -*- coding: utf-8 -*-
"""船队 BP 页 UIActvGuildRegattaFleet 原生化（照 v4.4：公會集結令 BP 排法）。
列顺序 等级 → 免费 → 远航 → 船长（只改 x，代码按节点名找格子）；表头 = integral 色带 + 铜/银/金船 + 锁（不加字）；
「当前功勋」胶囊 → 木条进度条（cur/下一档门槛，代码 RefreshRoute 写）；锁压道具左上角。藏宝图底板 Img_Map 当背景不改。
"""
import sys, json
sys.stdout.reconfigure(encoding="utf-8")
from native_lib import *

G.update({
    "bp3": "9513d90cbbfb86446abb0d5bfb1abec0", "bp4": "803509184140696468d424fcceac12fa",          # ui_battlepass_bg_3 / 4（格子）
    "int2": "22fd45b3b2aaed9419b5dd9baae8a476", "int3": "1020118ddca92b947978f1c607e8be29", "int4": "77d912a686d745c4b8078605571a510c",
    "ship1": "f1f8be4958b9f6a4cba1ebffa904dfeb", "ship2": "2a7e6457791770c41ae4dba510e1c250", "ship3": "b59673123333e664789afc45cbbc2570",
    "lockR": "837f73c0a335676409d979ed07035daf",     # Memory/img_remember_icon_lock（BattlePassRwdItem/Lock）
    "lockBP": "c3442b67dc10c514da82d77e239c088d",    # Activity/img_battlepass_icon_lock
    "pt1": "5a7eeba89f023ae41bf7737ae18d00f8", "pt2": "73632ca6c086ab74f8b821e54471b470",
    "lvbadge": "295f2a0230d50784782e595e3a58bc1b",   # Activity/img_battlepass_bg_2
    "wood1": "602a6ccef0c2c9148a8a648c3d220292", "wood2": "bd2e790d43ed8504591167958826da5a",
})
LVX, COLX = -350, {"Free": -180, "Voyage": 50, "Captain": 280}
e = Ed("UIActvGuildRegattaFleet"); P = e.P

def mv(path, x=None, size=None):
    r = e.rt(path)
    if x is not None:
        y = P.getf(r, "m_AnchoredPosition").split("y:")[1].strip(" }")
        P.setf(r, "m_AnchoredPosition", Prefab.V(x, y))
    if size: P.setf(r, "m_SizeDelta", Prefab.V(*size))
    LOG.append((e.name, path, "Rect", f"x={x} size={size}"))

# ---- 船卡 / 增益条 / 特权盒 ----
e.sprite("Root/ShipCard/Img_LvTag", "blackBg"); e.sprite("Root/ShipCard/Img_NamePlate", "blackBg")
e.sprite("Root/Img_BuffBg", "blackBg")
e.sprite("Root/Img_StageTrack", "pd5"); e.sprite("Root/Img_StageTrack/Img_StageFill", "pd1")
e.sprite("Root/PerkBox", "card2")
e.sprite("Root/PerkBox/Img_PerkRibbon", "biaoti3"); e.tcolor("Root/PerkBox/Img_PerkRibbon/Txt_PerkTitle", CREAM, outline=True)
for k in ("PerkShip", "PerkFrame", "PerkMark", "PerkTitle"):
    e.tcolor(f"Root/PerkBox/{k}/Txt", BR, outline=False)

# ---- 「当前功勋」胶囊 → 木条进度条 ----
e.sprite("Root/Img_MeritBg", "wood1"); mv("Root/Img_MeritBg", -120, (540, 52))
mv("Root/Img_MeritBg/Img_MeritCoin", -262)
mv("Root/Img_MeritBg/Txt_MyMerit", 20, (420, 46)); e.tcolor("Root/Img_MeritBg/Txt_MyMerit", CREAM, outline=True)
merit_rt = e.rt("Root/Img_MeritBg")
coin_idx = P.children(merit_rt).index(e.rt("Root/Img_MeritBg/Img_MeritCoin"))
fill_go, fill_rt = P.new_image_node("Img_LvFill", merit_rt, G["wood2"], anchor=(0, 0), anchor_max=(0, 1), pivot=(0, 0.5),
                                    pos=(0, 0), size=(0, -12), index=coin_idx, img_type=1)
P.setf(fill_rt, "m_AnchoredPosition", Prefab.V(18, 0)); P.setf(fill_rt, "m_SizeDelta", Prefab.V(-36, -12))
P.set_active(fill_go, 0)
LOG.append((e.name, "Root/Img_MeritBg/Img_LvFill", "新增节点", "img_Activity_woodenstake_jdt_2 进度填充，代码按 anchorMax.x 写"))

# ---- 等级徽 → 原生等级徽，挪到等级列 ----
e.sprite("Root/Img_Badge", "lvbadge", sliced=False); mv("Root/Img_Badge", LVX, (78, 84))
e.tcolor("Root/Img_Badge/Txt_BadgeTitle", CREAM, 18, outline=True); e.tcolor("Root/Img_Badge/Txt_BadgeNum", CREAM, 28, outline=True)

# ---- 三轨表头：色带 + 船 + 锁，不加字 ----
for col, band, ship, lock in (("Free", "int2", "ship1", False), ("Voyage", "int4", "ship2", True), ("Captain", "int3", "ship3", True)):
    h = f"Root/Img_Hdr{col}"
    e.sprite(h, band); mv(h, COLX[col], (226, 64))
    e.active(f"{h}/Txt_Col{col}", False)
    hrt = e.rt(h)
    P.new_image_node("Img_Ship", hrt, G[ship], pos=(0, 6), size=(86, 80))
    LOG.append((e.name, h + "/Img_Ship", "新增节点", ship))
    if lock:
        lg, _ = P.new_image_node("Img_HdrLock", hrt, G["lockBP"], pos=(34, -14), size=(28, 36))
        LOG.append((e.name, h + "/Img_HdrLock", "新增节点", "img_battlepass_icon_lock，代码按 passLevel 显隐"))

# ---- 奖励行：等级列最左，格子底换原生 BP 格，锁压左上 ----
for col, bg in (("Free", "bp3"), ("Voyage", "bp4"), ("Captain", "bp4")):
    e.sprite(f"PassRow/Img_{col}Bg", bg); mv(f"PassRow/Img_{col}Bg", COLX[col], (226, 168))
    mv(f"PassRow/Cell{col}", COLX[col])
    e.sprite(f"PassRow/Cell{col}/Img_Lock", "lockR", sliced=False); e.rect(f"PassRow/Cell{col}/Img_Lock", (32, 40), (-50, 44))
for n in ("NodeOff", "NodeOn", "LineTopOff", "LineTopOn", "LineBotOff", "LineBotOn", "Txt_Need"):
    mv("PassRow/" + n, LVX)
e.sprite("PassRow/NodeOff", "pt2", sliced=False); mv("PassRow/NodeOff", None, (76, 76))
e.sprite("PassRow/NodeOn", "pt1", sliced=False); mv("PassRow/NodeOn", None, (80, 80))
e.tcolor("PassRow/Txt_Need", CREAM)
e.save()
json.dump(LOG, open("log_fleet.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(LOG), "ops")
