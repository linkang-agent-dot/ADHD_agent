# -*- coding: utf-8 -*-
"""11 月黑五 · 皮肤抽奖 P1（艾琳娜）：整条福箱线克隆万圣 W3 夜玫瑰福箱线的现状终态（数值 1:1）。

克隆源 = feature/festival-202611 基线（dev_festival d2630d87ef4）上的万圣行：
  开箱 AO 101041 / ActvCrafting 1520 / 奖池组 119 / 阶段奖组 1019 / 全服榜 2029 / 本服榜 2030
  福箱BP AO 102262 / BPS 2264 / 组 170 · 集市 AO 101352 / Exchange 1352 · 累充 AO 100614 / CID 624
  每日豪礼 AO 103907 / KvkTask 115 组 3907 · 绑定 Schedule 10753 / Embedded 9 · hub ActvGroup 149
  钥匙/勋章 1234/1235 · 锚点包 130086-090 · BP 包 130084-085 · 连锁 ChainPack 716 = 212001-212013
  皮肤 104202/104203/104204（夜玫瑰 传说/至尊/私密）· 道具 5304202/5304211/5304212/5304204
  头衔道具 82027-029 / PlayerTitle 117-119 / 头像框 10097 · ItemObtain 100588/100589 · HeroClubInteract 60
新号全部 2026-10-16 跨 61 条分支（main + dev_festival* + feature/*）+ 本 worktree 并集查空，见 `_换皮清单.md`。

铁律（沿用 hw_common）：按原始文本行改字段再 join；保 LF；写前断言目标号不存在、源行必须存在；Reward 行 id 用本案专用段。
"""
import io, os, re, sys
sys.stdout.reconfigure(encoding="utf-8")

REPO = r"C:\x3-wt-bf202611\gdconfig\tsv"
assert os.path.isdir(REPO)
P = lambda f: os.path.join(REPO, f)


def read(f):
    return io.open(P(f), encoding="utf-8", newline="").read().split("\n")


def write(f, L):
    io.open(P(f), "w", encoding="utf-8", newline="").write("\n".join(L))


def idx(L, key, col=0, one=True):
    hit = [i for i, ln in enumerate(L) if len(ln.split("\t")) > col and ln.split("\t")[col] == str(key)]
    assert hit, "源行缺失 %s c%d" % (key, col)
    if one:
        assert len(hit) == 1, "多行命中 %s c%d" % (key, col)
        return hit[0]
    return hit


def absent(L, ids, label, col=0):
    s = set(str(x) for x in ids)
    bad = [ln.split("\t")[col] for ln in L if len(ln.split("\t")) > col and ln.split("\t")[col] in s]
    assert not bad, "%s 已存在: %s" % (label, bad[:5])


def row(L, key, col=0):
    return list(L[idx(L, key, col)].split("\t"))


def put(r, sets):
    for c, v in sets.items():
        assert c < len(r), "列越界 %d/%d" % (c, len(r))
        r[c] = str(v)
    return "\t".join(r)


def ins_after(L, anchor_i, rows):
    L[anchor_i + 1:anchor_i + 1] = rows


def append_tail(L, rows):
    tail = L.pop() if L and L[-1] == "" else None
    L.extend(rows)
    if tail is not None:
        L.append(tail)


def remap_tokens(v, m):
    return re.sub(r"\d+", lambda x: m.get(x.group(0), x.group(0)), v) if v else v


TXT = [("26万圣节", "26黑五节"), ("26万圣", "26黑五"), ("万圣夜钥匙", "黑五钥匙"), ("万圣纪念勋章", "黑五纪念勋章"),
       ("万圣福箱", "黑五福箱"), ("万圣珍宝集市", "黑五珍宝集市"), ("万圣累充", "黑五累充"), ("万圣狂欢", "黑五狂欢"),
       ("万圣夜", "黑五"), ("万圣节", "黑五节"), ("万圣", "黑五"),
       ("血月伪装·夜玫瑰·至尊", "月神阿尔忒弥斯·艾琳娜·至尊"), ("血月伪装·夜玫瑰", "月下猎手·艾琳娜"), ("血月假面", "月神降临"),
       ("血月伪装", "月神阿尔忒弥斯"), ("玫瑰私语·夜玫瑰", "月下私语·艾琳娜"), ("夜玫瑰", "艾琳娜"),
       ("血月", "月神"), ("W3", "P1")]


def txt(s):
    for a, b in TXT:
        s = s.replace(a, b)
    return s


# ======================================================================= 号段
KEY, MEDAL = "1242", "1243"
HUB = "168"
E_LEG, E_SUP, E_PRV = "104702", "104703", "104704"
X_LEG, X_SUP, X_PRV = "104403", "104404", "104405"
IT = dict(E_LEG="5304702", E_COMP="5304711", E_FRAME="5304712", E_PRV="5304704",
          X_LEG="5304403", X_COMP="5304411", X_FRAME="5304412", X_PRV="5304405")
E_TIT_IT, X_TIT_IT = ["82037", "82038", "82039"], ["82040", "82041", "82042"]
E_TIT, X_TIT = ["126", "127", "128"], ["129", "130", "131"]
E_FRAME_ID, X_FRAME_ID = "10099", "10100"
RULE_BOX, RULE_RC = "16073", "16074"
AO_BOX, AO_BP, AO_EX, AO_RC, AO_DAILY = "101047", "102267", "101357", "100652", "103910"
CRAFT, POOL_G, STAGE_G = "1521", "120", "1020"
RANK_G, RANK_L = "2034", "2035"
CHAINPACK = "719"
BPS, BP_G = "2269", "175"
EX_G = "1357"
RC_CID = "629"
KVK_ID, KVK_G = "117", "3908"
SCHED, EMB = "10754", "15"
OBTAIN_ANCHOR, OBTAIN_RC = "100591", "100592"
HCI_E, HCI_X = "62", "63"
ANCHOR_SRC, ANCHOR_NEW = ["130086", "130087", "130088", "130089", "130090"], ["130109", "130110", "130111", "130112", "130113"]
BPPACK_SRC, BPPACK_NEW = ["130084", "130085"], ["130114", "130115"]
CHAIN_SRC = ["212001", "212002", "212003", "212004", "212005", "212006", "212007", "212008", "212009", "212010", "212011", "212012", "212013"]
CHAIN_NEW = [str(212139 + i) for i in range(13)]
CHAIN_MAP = dict(zip(CHAIN_SRC, CHAIN_NEW))
RW_SEQ0 = 16120000                       # 本案 Reward 行 id 专用段 16120000-16120999（61 分支并集查空）

# DK（福箱包装由主会话出图并注册；这里只写名字）
DK_BOX_CLOSE, DK_BOX_OPEN, DK_TABLE = "DK_img_Activity_bf_box_elina_close", "DK_img_Activity_bf_box_elina_open", "DK_img_Activity_bf_crafting_table_elina"
DK_TAB_ICON, DK_BOX_BG = "DK_img_Activity_bf_box_elina_icon", "DK_img_Activity_bf_crafting_bg_elina"
DK_KEY, DK_MEDAL = "DK_icon_global_bf_key", "DK_icon_global_bf_medal"

ITEM_MAP = {"1234": KEY, "1235": MEDAL, "5304202": IT["E_LEG"], "5304211": IT["E_COMP"], "5304212": IT["E_FRAME"],
            "5304204": IT["E_PRV"], "82027": E_TIT_IT[0], "82028": E_TIT_IT[1], "82029": E_TIT_IT[2]}
report = []

# ======================================================================= 1. Item
f = "Item__Item.tsv"; L = read(f)
absent(L, [KEY, MEDAL] + list(IT.values()) + E_TIT_IT + X_TIT_IT, "Item")
assert row(L, "1234")[10] == "100588|100589"
rows = [None]
rows[0] = put(row(L, "1234"), {0: KEY, 1: "黑五钥匙", 3: "黑五钥匙，可开启黑五福箱，赢取珍稀奖励！", 10: OBTAIN_ANCHOR + "|" + OBTAIN_RC, 20: DK_KEY})
rows.append(put(row(L, "1235"), {0: MEDAL, 1: "黑五纪念勋章", 3: "黑五的纪念勋章，可用于黑五活动商店兑换珍稀道具与外显。", 20: DK_MEDAL}))
ins_after(L, idx(L, "1235"), rows)


def skin_items(pfx, hero2, name_leg, name_sup, name_prv, leg_id, sup_id, prv_id, frame_id, frame_dk, sup_skin_no, leg_skin_no, prv_skin_no, sset_dk):
    hero = "艾琳娜" if hero2 == "47" else "星璃"
    out = []
    out.append(put(row(L, "5304202"), {0: IT[pfx + "_LEG"], 1: "%s·%s" % (name_leg, hero), 2: "黑五节", 3: "使用后可获得%s皮肤——%s。" % (hero, name_leg),
                                         8: leg_id + "|-1", 20: "DK_Img_C_H_%s_Skin%s" % (hero2, leg_skin_no)}))
    out.append(put(row(L, "5304211"), {0: IT[pfx + "_COMP"], 1: "%s·高级皮肤" % name_sup, 2: "黑五节-至尊套装组件",
                                         3: "「%s·%s」至尊套装组件。获得后自动解锁至尊形态皮肤。" % (name_sup, hero), 8: sup_id + "|-1", 20: sset_dk}))
    out.append(put(row(L, "5304212"), {0: IT[pfx + "_FRAME"], 1: "%s·主题头像框" % name_sup, 2: "黑五节-至尊套装组件",
                                         3: "「%s·%s」至尊套装组件。获得后自动解锁主题头像框。" % (name_sup, hero), 8: frame_id + "|-1",
                                         11: "通过黑五珍宝集市购买", 20: frame_dk}))
    out.append(put(row(L, "5304204"), {0: IT[pfx + "_PRV"], 1: "%s·%s" % (name_prv, hero), 2: "黑五节", 3: "使用后可获得%s皮肤——%s。" % (hero, name_prv),
                                         8: prv_id + "|-1", 20: "DK_Img_C_H_%s_Skin%s" % (hero2, prv_skin_no)}))
    return out


rows = skin_items("E", "47", "月下猎手", "月神阿尔忒弥斯", "月下私语", E_LEG, E_SUP, E_PRV, E_FRAME_ID, "DK_Img_Player_AvatarFrame_bf_elina_supreme", "03", "02", "04",
                  "DK_img_hero_supremeset_icon_skin_elina")
rows += skin_items("X", "44", "星夜女巫", "魔法女神赫卡忒", "星夜私语", X_LEG, X_SUP, X_PRV, X_FRAME_ID, "DK_Img_Player_AvatarFrame_bf_celeste_supreme", "04", "03", "05",
                   "DK_img_hero_supremeset_icon_skin_celeste")
ins_after(L, idx(L, "5304212"), rows)
rows = []
for new_ids, tits, code, cn in ((E_TIT_IT, E_TIT, "elina", "月神"), (X_TIT_IT, X_TIT, "celeste", "秘法")):
    for (src, tier, tcn), nid, tid in zip((("82027", "radiant", "璀璨"), ("82028", "gold", "黄金"), ("82029", "silver", "白银")), new_ids, tits):
        rows.append(put(row(L, src), {0: nid, 1: "%s·%s冠（头衔）" % (cn, tcn), 2: "道具-黑五节",
                                      3: "使用后可获得传说级头衔。黑五福箱排行榜的荣耀印记，%s档。" % tcn, 8: tid + "|-1",
                                      11: "黑五福箱排行榜获取", 20: "DK_icon_global_blackfridaytitle_%s_%s" % (code, tier)}))
ins_after(L, idx(L, "82029"), rows)
write(f, L)
report.append("Item +18：钥匙 %s / 勋章 %s · 艾琳娜 %s · 星璃 %s · 头衔道具 %s / %s" % (KEY, MEDAL, [IT[k] for k in IT if k[0] == "E"], [IT[k] for k in IT if k[0] == "X"], E_TIT_IT, X_TIT_IT))

# ======================================================================= 2. HeroSkin
f = "Hero__HeroSkin.tsv"; L = read(f)
absent(L, [E_LEG, E_SUP, E_PRV, X_LEG, X_SUP, X_PRV], "HeroSkin")


def skins(hero2, code, leg, sup, prv, ln, sn, pn, buff, buff_txt, legno, supno, prvno, comp, frame_it, tit0):
    hero = "艾琳娜" if hero2 == "47" else "星璃"
    H = "10" + hero2
    base = {3: H, 8: "DK_Role_M_" + hero2, 12: buff, 16: buff_txt}
    a = put(row(L, "104202"), {**base, **{0: leg, 1: "节庆-黑五", 2: "%s·%s" % (ln, hero), 5: "DK_Img_C_H_%s_Skin%s" % (hero2, legno),
                                             6: "DK_Role_F_%s_Skin%s" % (hero2, legno), 9: "DK_Role_C_%s_Skin%s" % (hero2, legno), 11: IT[comp[0] + "_LEG"], 20: ""}})
    b = put(row(L, "104203"), {**base, **{0: sup, 1: "节庆-黑五-至尊进阶", 2: "%s·%s·至尊" % (sn, hero), 5: "DK_Img_C_H_%s_Skin%s" % (hero2, supno),
                                             6: "DK_Role_F_%s_Skin%s" % (hero2, supno), 9: "DK_Role_C_%s_Skin%s" % (hero2, supno),
                                             17: "DK_img_heros_card_skin_title_supreme_" + code, 19: "DK_img_heros_card_skin_frame_%s_%s" % (code, sup),
                                             20: "DK_video_%s_skin%s_entrance_sbs" % (code, supno), 22: leg,
                                             23: "%s|%s|%s" % (IT[comp[0] + "_COMP"], frame_it, tit0),
                                             24: "DK_img_heros_card_skin_bg_%s_%s" % (code, sup),
                                             25: "DK_img_heroclub_%s_%s_interact_drink_locked_firstframe" % (code, sup),
                                             26: "DK_img_heroclub_%s_%s_interact_whisper_locked_firstframe" % (code, sup),
                                             27: "DK_img_heroclub_%s_%s_interact_intimate_locked_firstframe" % (code, sup),
                                             28: "DK_img_heroclub_%s_%s_interact_frame_bg" % (code, sup)}})
    c = put(row(L, "104204"), {**base, **{0: prv, 1: "节庆-黑五-私密", 2: "%s·%s" % (pn, hero), 5: "DK_Img_C_H_%s_Skin%s" % (hero2, prvno),
                                             6: "DK_Role_F_%s_Skin%s" % (hero2, prvno), 9: "DK_Role_C_%s_Skin%s" % (hero2, prvno),
                                             11: IT[comp[0] + "_PRV"], 20: "DK_video_%s_skin%s_entrance_sbs" % (code, prvno)}})
    return [a, b, c]


ins_after(L, idx(L, "104701"), skins("47", "elina", E_LEG, E_SUP, E_PRV, "月下猎手", "月神阿尔忒弥斯", "月下私语", "220001", "猎人攻击 <color=#82b03d>{0}</color>",
                                     "02", "03", "04", "E", IT["E_FRAME"], E_TIT_IT[0]))
ins_after(L, idx(L, "104402"), skins("44", "celeste", X_LEG, X_SUP, X_PRV, "星夜女巫", "魔法女神赫卡忒", "星夜私语", "220002", "射手攻击 <color=#82b03d>{0}</color>",
                                     "03", "04", "05", "X", IT["X_FRAME"], X_TIT_IT[0]))
write(f, L)
report.append("HeroSkin +6：艾琳娜 %s/%s/%s · 星璃 %s/%s/%s（私密 c4=1 界面不展示，照 104204）" % (E_LEG, E_SUP, E_PRV, X_LEG, X_SUP, X_PRV))

# ======================================================================= 3. PlayerTitle（整行 11 列，末两列 Category=2 / Priority=0 照现役铭牌 113）
f = "PlayerTitle__PlayerTitle.tsv"; L = read(f)
absent(L, E_TIT + X_TIT, "PlayerTitle")
ref = row(L, "113")
assert len(ref) == 11 and ref[9] == "2" and ref[10] == "0", ref
rows = []
for tits, code, cn in ((E_TIT, "elina", "月神"), (X_TIT, "celeste", "秘法")):
    for src, tid, tier, tcn in zip(("117", "118", "119"), tits, ("radiant", "gold", "silver"), ("璀璨", "黄金", "白银")):
        r = row(L, src)
        while len(r) < 11:
            r.append("")
        rows.append(put(r, {0: tid, 1: "%s·%s冠" % (cn, tcn), 2: "DK_img_Activity_bf_title_%s_%s" % (code, tier), 5: "黑五福箱排行榜获取",
                            6: "DK_icon_global_blackfridaytitle_%s_%s" % (code, tier), 9: "2", 10: "0"}))
ins_after(L, max(idx(L, x) for x in ("117", "118", "119", "125") if any(ln.split("\t")[0] == x for ln in L)), rows)
write(f, L)

f = "Personalize__PersonalizeAvatarFrameCfg.tsv"; L = read(f)
absent(L, [E_FRAME_ID, X_FRAME_ID], "AvatarFrame")
ins_after(L, idx(L, "10098") if any(ln.split("\t")[0] == "10098" for ln in L) else idx(L, "10097"), [
    put(row(L, "10097"), {0: E_FRAME_ID, 4: "DK_Img_Player_AvatarFrame_bf_elina_supreme", 5: "黑五庆典获取", 9: "月神猎环"}),
    put(row(L, "10097"), {0: X_FRAME_ID, 4: "DK_Img_Player_AvatarFrame_bf_celeste_supreme", 5: "黑五庆典获取", 9: "秘法星环"})])
write(f, L)
report.append("PlayerTitle +6：艾琳娜 %s · 星璃 %s（11 列，Category=2/Priority=0）· AvatarFrame +2：%s/%s" % (E_TIT, X_TIT, E_FRAME_ID, X_FRAME_ID))

# ======================================================================= 4. ActvGroup hub + RuleTips
f = "ActvOnline__ActvGroup.tsv"; L = read(f)
absent(L, [HUB], "ActvGroup")
ins_after(L, idx(L, "149"), [put(row(L, "149"), {0: HUB, 2: "黑五狂欢"})])     # 入口 chrome 暂沿用万圣 149 整套（占位）
write(f, L)
f = "RuleTips__RuleTips.tsv"; L = read(f)
absent(L, [RULE_BOX, RULE_RC], "RuleTips")
rb = row(L, "16066"); rb[0] = RULE_BOX; rb[2] = "黑五福箱"; rb[3] = txt(rb[3])
rr = row(L, "16070"); rr[0] = RULE_RC; rr[3] = rr[3].replace("【万圣】", "【黑五】")
ins_after(L, idx(L, "16072") if any(ln.split("\t")[0] == "16072" for ln in L) else idx(L, "16070"), ["\t".join(rb), "\t".join(rr)])
write(f, L)
report.append("ActvGroup +1：%s 黑五狂欢（chrome 占位=万圣 149）· RuleTips +2：%s 福箱 / %s 累充" % (HUB, RULE_BOX, RULE_RC))

# ======================================================================= 5. Reward（按源组克隆；组号映射表 GMAP）
f = "Reward__Reward.tsv"; L = read(f)
GMAP = {}
TR = read("ActvCrafting__ActvCraftingOtherReward.tsv")
stage_src = sorted((ln.split("\t") for ln in TR if len(ln.split("\t")) > 2 and ln.split("\t")[1] == "1019"), key=lambda c: int(c[0]))
assert len(stage_src) == 13
for i, c in enumerate(stage_src):
    GMAP.setdefault(c[2], str(67001 + i))
SL = read("Rank__RankRewardSlotCfg.tsv")
for rk, base in (("2029", 67021), ("2030", 67031)):
    src = sorted((ln.split("\t") for ln in SL if len(ln.split("\t")) > 4 and ln.split("\t")[1] == rk), key=lambda c: int(c[0]))
    assert len(src) == 8, (rk, len(src))
    for i, c in enumerate(src):
        assert c[4] not in GMAP, "榜奖组重复引用 %s" % c[4]
        GMAP[c[4]] = str(base + i)
PK = read("Pack__Pack.tsv")
for i, s in enumerate(ANCHOR_SRC):
    g = PK[idx(PK, s)].split("\t")[13]
    assert g and g not in GMAP
    GMAP[g] = str(67041 + i)
BR = read("ActvBattlePassScore__BattlePassScoreReward.tsv")
bp_src = sorted((ln.split("\t") for ln in BR if len(ln.split("\t")) > 6 and ln.split("\t")[1] == "170"), key=lambda c: int(c[2]))
assert len(bp_src) == 20
k = 0
for c in bp_src:
    for col in (4, 5, 6):
        assert c[col] not in GMAP
        GMAP[c[col]] = str(67051 + k); k += 1
AT = read("ActvTask__ActvTask.tsv")
rc_src = sorted((ln.split("\t") for ln in AT if len(ln.split("\t")) > 8 and ln.split("\t")[2] == "624"), key=lambda c: int(c[0]))
assert len(rc_src) == 10
for i, c in enumerate(rc_src):
    assert c[8] not in GMAP
    GMAP[c[8]] = str(67111 + i)
KV = read("ActvKVKTask__ActvKvkTask.tsv")
dg = KV[idx(KV, "115")].split("\t")[8]
GMAP[dg] = "67121"
for s in CHAIN_SRC:
    g = PK[idx(PK, s)].split("\t")[13]
    assert g == s, "连锁包 %s 奖励组不自指" % s
    GMAP[s] = CHAIN_MAP[s]
assert len(set(GMAP.values())) == len(GMAP)
absent(L, GMAP.values(), "Reward 组", col=1)
absent(L, range(RW_SEQ0, RW_SEQ0 + 1000), "Reward 行 id 段")
seq = RW_SEQ0
out = []
for s, d in GMAP.items():
    src = [ln.split("\t") for ln in L if len(ln.split("\t")) > 1 and ln.split("\t")[1] == s]
    assert src, "源奖励组空 %s" % s
    for r in src:
        r = list(r)
        r[0], r[1] = str(seq), d
        if r[3] in ITEM_MAP:
            r[3] = ITEM_MAP[r[3]]
        for c in (4, 11):
            if len(r) > c and r[c]:
                r[c] = txt(r[c])
        if len(r) > 14:
            r[14] = str(seq)
        out.append("\t".join(r)); seq += 1
assert seq < RW_SEQ0 + 1000
append_tail(L, out)
write(f, L)
report.append("Reward +%d 组 / %d 行（行 id %d-%d；组 67001-67121 + 连锁 %s-%s）" % (len(GMAP), len(out), RW_SEQ0, seq - 1, CHAIN_NEW[0], CHAIN_NEW[-1]))

# ======================================================================= 6. Rank
f = "Rank__RankCfg.tsv"; L = read(f)
absent(L, [RANK_G, RANK_L], "RankCfg")
a = row(L, "2029"); a[0] = RANK_G; a[1] = txt(a[1])
b = row(L, "2030"); b[0] = RANK_L; b[1] = txt(b[1])
ins_after(L, idx(L, "2033") if any(ln.split("\t")[0] == "2033" for ln in L) else idx(L, "2030"), ["\t".join(a), "\t".join(b)])
write(f, L)
f = "Rank__RankRewardSlotCfg.tsv"; L = read(f)
new_slots = [str(1006064 + i) for i in range(16)]
absent(L, new_slots, "RankRewardSlot")
rows = []; n = 0
for rk, nrk in (("2029", RANK_G), ("2030", RANK_L)):
    for c in sorted((ln.split("\t") for ln in L if len(ln.split("\t")) > 4 and ln.split("\t")[1] == rk), key=lambda c: int(c[0])):
        c = list(c); c[0] = new_slots[n]; n += 1; c[1] = nrk; c[4] = GMAP[c[4]]; c[5] = txt(c[5])
        rows.append("\t".join(c))
append_tail(L, rows)
write(f, L)
report.append("RankCfg +2：%s 全服 / %s 本服 · Slot +16：%s-%s" % (RANK_G, RANK_L, new_slots[0], new_slots[-1]))

# ======================================================================= 7. ActvCrafting 三表
f = "ActvCrafting__ActvCrafting.tsv"; L = read(f)
absent(L, [CRAFT], "ActvCrafting")
r = row(L, "1520")
assert (r[1], r[3], r[4], r[5], r[6], r[13]) == ("1234", "1235", "119", "1019", "2030", "104203"), r
ins_after(L, idx(L, "1520"), [put(r, {0: CRAFT, 1: KEY, 3: MEDAL, 4: POOL_G, 5: STAGE_G, 6: RANK_L, 7: DK_BOX_CLOSE, 8: DK_BOX_OPEN, 9: DK_TABLE,
                                       10: "26黑五节-黑五福箱(艾琳娜 P1)", 11: "", 12: "DK_video_elina_skin03_entrance_sbs", 13: E_SUP})])
write(f, L)
f = "ActvCrafting__ActvCraftingReward.tsv"; L = read(f)
new = [str(12001 + i) for i in range(10)]
absent(L, new, "CraftingReward")
src = sorted((ln.split("\t") for ln in L if len(ln.split("\t")) > 2 and ln.split("\t")[1] == "119"), key=lambda c: int(c[0]))
assert len(src) == 10
rows = []
for i, c in enumerate(src):
    c = list(c); c[0], c[1] = new[i], POOL_G
    if c[2] in ITEM_MAP:
        c[2] = ITEM_MAP[c[2]]
    c[3] = txt(c[3]).replace("月神阿尔忒弥斯·艾琳娜", "月下猎手·艾琳娜")   # 奖池大奖位 = 传说皮道具
    rows.append("\t".join(c))
ins_after(L, idx(L, "11910"), rows)
write(f, L)
f = "ActvCrafting__ActvCraftingOtherReward.tsv"; L = read(f)
new = [str(10346 + i) for i in range(13)]
absent(L, new, "CraftingOtherReward")
rows = []
for i, c in enumerate(stage_src):
    c = list(c); c[0], c[1], c[2] = new[i], STAGE_G, GMAP[c[2]]
    rows.append("\t".join(c))
ins_after(L, max(idx(L, c[0]) for c in stage_src), rows)
write(f, L)
report.append("ActvCrafting %s · 奖池组 %s(12001-12010) · 阶段奖组 %s(10346-10358) · 大奖 %s" % (CRAFT, POOL_G, STAGE_G, E_SUP))

# ======================================================================= 8. Pack + ChainPack
f = "Pack__Pack.tsv"; L = read(f)
absent(L, ANCHOR_NEW + BPPACK_NEW + CHAIN_NEW, "Pack")
rows = []
for s, d in zip(ANCHOR_SRC, ANCHOR_NEW):
    r = row(L, s)
    assert r[11] == "101041"
    r[0], r[11], r[13] = d, AO_BOX, GMAP[r[13]]
    r[2], r[35] = txt(r[2]), txt(r[35])
    if r[27] == "DK_icon_global_hw_key_nightrose":
        r[27] = DK_KEY
    rows.append("\t".join(r))
for s, d in zip(BPPACK_SRC, BPPACK_NEW):
    r = row(L, s); r[0] = d; r[2], r[35] = txt(r[2]), txt(r[35]); rows.append("\t".join(r))
ins_after(L, idx(L, "130090"), rows)
rows = []
for s in CHAIN_SRC:
    r = row(L, s)
    r[0] = r[13] = CHAIN_MAP[s]; r[2], r[35] = txt(r[2]), txt(r[35])
    rows.append("\t".join(r))
ins_after(L, idx(L, "212013"), rows)
write(f, L)
f = "Pack__ChainPack.tsv"; L = read(f)
absent(L, [CHAINPACK], "ChainPack")
r = row(L, "716")
r[0] = CHAINPACK
r[4] = "|".join(CHAIN_MAP[x] for x in r[4].split("|"))
r[9] = "26黑五节-黑五福箱连锁（克隆 ChainPack 716 万圣福箱连锁，档位与内容 1:1，钥匙换 %s）" % KEY
ins_after(L, idx(L, "718") if any(ln.split("\t")[0] == "718" for ln in L) else idx(L, "716"), ["\t".join(r)])
write(f, L)
report.append("Pack +20：锚点 %s · BP %s · 连锁 %s-%s · ChainPack %s" % (ANCHOR_NEW, BPPACK_NEW, CHAIN_NEW[0], CHAIN_NEW[-1], CHAINPACK))

# ======================================================================= 9. BP / 集市 / 累充 / 每日
f = "ActvBattlePassScore__BattlePassScore.tsv"; L = read(f)
absent(L, [BPS], "BattlePassScore")
r = row(L, "2264"); assert r[4] == "130084|130085" and r[5] == "170"
ins_after(L, idx(L, "2264"), [put(r, {0: BPS, 1: "26黑五节-福箱通行证-P1 艾琳娜", 4: "|".join(BPPACK_NEW), 5: BP_G})])
write(f, L)
f = "ActvBattlePassScore__BattlePassScoreReward.tsv"; L = read(f)
new_ids = [str(int(BP_G) * 100 + lv) for lv in range(1, 21)]
absent(L, new_ids, "BattlePassScoreReward")
rows = []
for c in bp_src:
    c = list(c); lv = int(c[2]); c[0], c[1] = str(int(BP_G) * 100 + lv), BP_G
    for col in (4, 5, 6):
        c[col] = GMAP[c[col]]
    if len(c) > 8 and c[8]:
        c[8] = txt(c[8])
    rows.append("\t".join(c))
ins_after(L, max(idx(L, c[0]) for c in bp_src), rows)
write(f, L)
f = "ActvExchange__ActvExchange.tsv"; L = read(f)
src = sorted((ln.split("\t") for ln in L if len(ln.split("\t")) > 6 and ln.split("\t")[1] == "1352"), key=lambda c: int(c[0]))
assert len(src) == 13
new = [str(int(EX_G) * 100 + 1 + i) for i in range(13)]
absent(L, new, "ActvExchange")
rows = []
for i, c in enumerate(src):
    c = list(c); c[0], c[1] = new[i], EX_G
    for col in (3, 6, 13):
        if len(c) > col and c[col] in ITEM_MAP:
            c[col] = ITEM_MAP[c[col]]
    assert c[6] == MEDAL, "集市货币没换到勋章 %s" % c[0]
    rows.append("\t".join(c))
ins_after(L, max(idx(L, c[0]) for c in src), rows)
write(f, L)
f = "ActvTask__ActvTask.tsv"; L = read(f)
new = [str(int(RC_CID) * 100 + 1 + i) for i in range(10)]
absent(L, new, "ActvTask")
assert not [ln for ln in L if len(ln.split("\t")) > 2 and ln.split("\t")[2] == RC_CID]
rows = []
for i, c in enumerate(rc_src):
    c = list(c); assert c[5] == "624"
    c[0], c[2], c[5], c[8] = new[i], RC_CID, RC_CID, GMAP[c[8]]
    rows.append("\t".join(c))
ins_after(L, max(idx(L, c[0]) for c in rc_src), rows)
write(f, L)
f = "ActvKVKTask__ActvKvkTask.tsv"; L = read(f)
absent(L, [KVK_ID], "ActvKvkTask")
assert not [ln for ln in L if len(ln.split("\t")) > 1 and ln.split("\t")[1] == KVK_G]
ins_after(L, idx(L, "116") if any(ln.split("\t")[0] == "116" for ln in L) else idx(L, "115"), [put(row(L, "115"), {0: KVK_ID, 1: KVK_G, 8: GMAP[dg]})])
write(f, L)
report.append("福箱BP：BPS %s / 组 %s(%s01-%s20) · 集市 Exchange %s · 累充 CID %s · 每日 KvkTask %s 组 %s" % (BPS, BP_G, BP_G, BP_G, EX_G, RC_CID, KVK_ID, KVK_G))

# ======================================================================= 10. ActvOnline ×5
f = "ActvOnline__ActvOnline.tsv"; L = read(f)
absent(L, [AO_BOX, AO_BP, AO_EX, AO_RC, AO_DAILY], "ActvOnline")
wl_src = row(L, "100614")[49].split("|")
WLMAP = dict(zip(ANCHOR_SRC + BPPACK_SRC + CHAIN_SRC, ANCHOR_NEW + BPPACK_NEW + CHAIN_NEW))
mine = [x for x in wl_src if x in WLMAP]
assert len(mine) == 13, mine          # 万圣累充白名单里属于福箱线自己的 13 包（锚点5 + BP2 + 连锁付费6）
wl_new = "|".join(WLMAP[x] for x in mine)
spec = [
    ("101041", AO_BOX, {1: "26黑五节-黑五福箱(艾琳娜 P1)", 2: "黑五福箱", 3: "开启黑五福箱，有机会赢取黑五至尊外显！", 4: CRAFT, 13: RULE_BOX,
                        20: RANK_G, 21: DK_TAB_ICON, 22: DK_BOX_BG, 31: CHAINPACK, 50: "DK_video_elina_skin03_entrance_sbs"}),
    ("102262", AO_BP, {1: "26黑五节-福箱通行证-P1 艾琳娜", 2: "福箱通行证", 3: "开启黑五福箱，解锁通行证豪华奖励！", 4: BPS}),
    ("101352", AO_EX, {1: "26黑五节-黑五珍宝集市 艾琳娜 P1", 2: "黑五珍宝集市", 3: "消耗黑五纪念勋章，兑换珍稀道具与外显！", 4: EX_G}),
    ("100614", AO_RC, {1: "26黑五节-黑五累充(P1 送黑五钥匙)", 2: "黑五累充", 3: "累计充值领取黑五节珍稀奖励！", 4: RC_CID, 13: RULE_RC, 49: wl_new}),
    ("103907", AO_DAILY, {1: "26黑五节-每日充值任务(随黑五累充 P1)", 2: "每日豪礼", 3: "每日购买任意礼包，即可领取黑五钥匙好礼！次日刷新。", 4: KVK_G}),
]
TOK = {"1234": KEY, "1235": MEDAL}
for s, d, sets in spec:
    r = row(L, s)
    r[0] = d
    for c, v in sets.items():
        r[c] = v
    r[33] = remap_tokens(r[33], TOK)
    r[44] = remap_tokens(r[44], TOK)
    r[38] = HUB
    assert r[43] == "1", "%s shield 不是 1" % s
    assert r[7] == "0"
    ins_after(L, idx(L, s), ["\t".join(r)])
write(f, L)
report.append("ActvOnline +5：开箱 %s / BP %s / 集市 %s / 累充 %s（白名单 %d 包=本线自有，11 月其他模块建完要追加）/ 每日 %s；TC=0 走 iGame；hub %s" %
              (AO_BOX, AO_BP, AO_EX, AO_RC, len(mine), AO_DAILY, HUB))

f = "ActvOnline__ActvGroupSchedule.tsv"; L = read(f)
absent(L, [SCHED], "GroupSchedule")
ins_after(L, idx(L, "10753"), [put(row(L, "10753"), {0: SCHED, 2: AO_RC, 3: "26黑五节-黑五累充", 4: AO_DAILY, 5: "每日豪礼-黑五钥匙"})])
write(f, L)
f = "ActvOnline__ActvEmbeddedTask.tsv"; L = read(f)
absent(L, [EMB], "EmbeddedTask")
ins_after(L, idx(L, "14") if any(ln.split("\t")[0] == "14" for ln in L) else idx(L, "9"), [put(row(L, "9"), {0: EMB, 2: AO_RC, 3: AO_DAILY})])
write(f, L)
report.append("GroupSchedule %s（%s→%s）· EmbeddedTask %s" % (SCHED, AO_RC, AO_DAILY, EMB))

# ======================================================================= 11. ItemObtain + HeroClubInteract
f = "ItemObtain__ItemObtain.tsv"; L = read(f)
absent(L, [OBTAIN_ANCHOR, OBTAIN_RC], "ItemObtain")
a = row(L, "100588"); assert a[5] == "130086|130087|130088|130089|130090"
a = put(a, {0: OBTAIN_ANCHOR, 1: "26黑五-黑五钥匙锚点快捷购买", 5: "|".join(ANCHOR_NEW), 6: DK_TAB_ICON, 7: "黑五钥匙"})  # c10 FunctionUnlockID 保留克隆源（100588=1042 / 100589=1022），10-16 二扫修复
b = row(L, "100589"); assert b[5] == "100614"
b = put(b, {0: OBTAIN_RC, 1: "26黑五-黑五钥匙(跳黑五累充)", 5: AO_RC, 7: "黑五钥匙"})  # c10 FunctionUnlockID 保留克隆源（100588=1042 / 100589=1022），10-16 二扫修复
ins_after(L, idx(L, "100590") if any(ln.split("\t")[0] == "100590" for ln in L) else idx(L, "100589"), [a, b])
write(f, L)
f = "HeroClubInteract__HeroClubInteract.tsv"; L = read(f)
absent(L, [HCI_E, HCI_X], "HeroClubInteract")
src = L[idx(L, "60")]
assert src.split("\t")[1] == "1042" and src.split("\t")[2] == "104203"
rows = []
for nid, hero, skin in ((HCI_E, "1047", E_SUP), (HCI_X, "1044", X_SUP)):
    r = src.replace("_1042_", "_%s_" % hero).split("\t")
    r[0], r[1], r[2] = nid, hero, skin
    rows.append("\t".join(r))
ins_after(L, idx(L, "61") if any(ln.split("\t")[0] == "61" for ln in L) else idx(L, "60"), rows)
write(f, L)
report.append("ItemObtain +2：%s 锚点快捷购买 / %s 跳累充 · HeroClubInteract +2：%s(%s) / %s(%s)" % (OBTAIN_ANCHOR, OBTAIN_RC, HCI_E, E_SUP, HCI_X, X_SUP))

print("\n".join(report))
