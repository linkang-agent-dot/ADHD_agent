# -*- coding: utf-8 -*-
"""周年庆 块B 批次7：限时抢购 ×2 次（任务书 §三-18，W1 周末 / W3 周末）

克隆源 = 马戏 AO 101029 / ActvFlashSale 8202 / PackGroup 82021 全套 8 档。

新 ID（与块A 对号后确定，双分支验空）：
   W1  AO 101037 / ActvFlashSale **8205** / PackGroup 82051 / FlashSalePack 820501-820508
       Pack 211109-211116 / Reward 组 211109-211116
   W3  AO 101038 / ActvFlashSale **8206** / PackGroup 82061 / FlashSalePack 820601-820608
       Pack 211117-211124 / Reward 组 211117-211124

数值：**马戏 8 档 1:1**（钻档 4 个 ROI 3.0-3.2 / 直购档 4 个 ROI 3.43-8.00），
   档位价、全服限量、Sort、每场每档限购 1 次、每日 3 场 × 2h（UTC 2:00/10:00/18:00）全照源。
   唯一替换：**1207 马戏团寻宝券 → 1228 周年寻宝券**（严格对位，两者同为「外圈转盘入场券」
   角色，马戏自己的表里按 850 钻/张计价，价值守恒 ⇒ ROI 不变，符合换皮铁律）。

⚠️ 两期目前**内容完全相同**。W1 是否该改推「庆典券 1226（开箱钥匙）」而不是寻宝券，
   是投放决策不是配置决策 —— 等量换算表已算好交用户拍板（见台账 §九），本批不擅自改。

★ 修马戏的一个漏：**211101-211108 这 8 个礼包在 i18n 里一条 key 都没有**
   （`TXT_Pack_Name_2111xx` 全缺），礼包名在客户端渲染不出来。本批给新建的 16 个包
   全部补齐 Name（名字本身是「限时抢购特惠包N/直购包N」通用词，零节日语义）。

复用不克隆（通用件）：
   - RuleTips **40005**：正文纯机制（每日三场/每场2小时/全服限量/每场重置），零节日词零道具名 → 合法共用
   - 礼包弹窗五图（MainBg/BottomBg/OtherBottomBg/ContentBg/MallContentBg）＝通用 gift_bg 系列，非节日专属
   - MailID 101109（源行已有）
★ ServerMergeShield 显式填 1（政策：节日活动一律 1；源行本来就是 1）
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anniv_common import *

SRC_PACKS = list(range(211101, 211109))          # 马戏 8 档
PERIODS = (
    # (AO, FlashSaleId, PackGroup, pack_base, fsp_base, 期名, 备注)
    ("101037", "8205", "82051", 211126, 820501, "W1", "26周年庆-限时抢购(W1周末)"),
    ("101038", "8206", "82061", 211134, 820601, "W3", "26周年庆-限时抢购(W3周末)"),
)
PACK_NAMES = ["限时抢购特惠包一", "限时抢购特惠包二", "限时抢购特惠包三", "限时抢购特惠包四",
              "限时抢购直购包一", "限时抢购直购包二", "限时抢购直购包三", "限时抢购直购包四"]
PACK_NAME_16 = {
    "限时抢购特惠包一": ["限时抢购特惠包一", "Flash Sale Deal I", "Oferta Relámpago I", "Offre Éclair I",
        "Paket Kilat I", "Blitzangebot I", "타임세일 특가 I", "限時搶購特惠包一", "Молниеносная сделка I",
        "Блискавична угода I", "フラッシュセール特価 I", "Offerta Lampo I", "Błyskawiczna Oferta I",
        "Oferta Relâmpago I", "Şimşek Fırsatı I", "ดีลสายฟ้าแลบ I"],
}


def name16(base, roman):
    """按罗马数字派生 16 语（模板取自特惠包一）"""
    tpl = PACK_NAME_16["限时抢购特惠包一"]
    cn_map = {"一": "一", "二": "二", "三": "三", "四": "四"}
    out = []
    for i, s in enumerate(tpl):
        if i == 0:
            out.append(base)
        elif i == 7:                       # 繁中
            out.append(base.replace("时", "時").replace("抢", "搶").replace("购", "購"))
        else:
            out.append(s.replace(" I", " " + roman))
    return out


ROMAN = ["I", "II", "III", "IV", "I", "II", "III", "IV"]
DIRECT = ["", "", "", "", "Direct Pack ", "Direct Pack ", "Direct Pack ", "Direct Pack "]

# ---- 1. Reward 组（号段见 PERIODS[3]，现 211126-211141）（克隆马戏 8 组 ×2，1207→1228）----
f = "Reward__Reward.tsv"
lines = read(f)
new_groups = [str(p[3] + i) for p in PERIODS for i in range(8)]
assert_absent(lines, new_groups, "Reward组", col=1)
seq = reward_seq(lines)
assert 16103759 <= seq <= 16104999, "★Reward 行 id 越出块B 段位 16103759-16104999！当前 %d，找块A 重新对段" % seq
out = []
for _, _, _, pbase, _, tag, _ in PERIODS:
    for i, src in enumerate(SRC_PACKS):
        rows, seq = clone_reward_group(lines, src, pbase + i, seq, MAP_HUNT, "26周年-限时抢购%s" % tag)
        out += rows
assert seq <= 16104999, "★Reward 行 id 写超块B 段位上限"
append_block(f, lines, out)
print("Reward OK: 组%d-%d 共%d行 seq..%d（段位 16103759-16104999 内）"
      % (PERIODS[0][3], PERIODS[-1][3] + 7, len(out), seq - 1))

# ---- 2. Pack（号段见 PERIODS[3]）----
f = "Pack__Pack.tsv"
lines = read(f)
assert_absent(lines, [str(p[3] + i) for p in PERIODS for i in range(8)], "Pack")
rows = []
for _, _, _, pbase, _, tag, _ in PERIODS:
    for i, src in enumerate(SRC_PACKS):
        r = list(lines[find_idx(lines, src)].split("\t"))
        r[0] = str(pbase + i)
        r[2] = "26周年庆活动-限时抢购%s-%s" % (tag, "钻%d" % (i + 1) if i < 4 else "直购%d" % (i - 3))
        r[13] = str(pbase + i)          # Content = 同号奖励组
        r[35] = PACK_NAMES[i]           # c35 主数据名（dim.iap 用，纯中文，通用词）
        rows.append("\t".join(r))
anchor = find_idx(lines, 211108)
lines[anchor + 1:anchor + 1] = rows
write(f, lines)
print("Pack OK: 211126-211141（价位/限购/弹窗五图 全照马戏；c35 主数据名已填）")

# ---- 3. ActvFlashSale 8205 / 8206 ----
f = "ActvFlashSale__ActvFlashSale.tsv"
lines = read(f)
assert_absent(lines, [p[1] for p in PERIODS], "FlashSale")
rows = []
for _, fsid, grp, _, _, tag, _ in PERIODS:
    r = list(lines[find_idx(lines, 8202)].split("\t"))
    r[0] = fsid
    r[10] = grp
    r[11] = ("26周年庆限时抢购(%s周末)；单服开；每日3场 UTC 2:00/10:00/18:00 各持续2h；"
             "每人每档限购1次/场；档位与限量照马戏8202 1:1，寻宝券1207→周年寻宝券1228" % tag)
    rows.append("\t".join(r))
anchor = find_idx(lines, 8202)
lines[anchor + 1:anchor + 1] = rows
write(f, lines)
print("FlashSale OK: 8205(W1) / 8206(W3)  3场×2h 场次结构照源")

# ---- 4. ActvFlashSalePack 820501-08 / 820601-08 ----
f = "ActvFlashSale__ActvFlashSalePack.tsv"
lines = read(f)
assert_absent(lines, [str(p[4] + i) for p in PERIODS for i in range(8)], "FlashSalePack")
rows = []
for _, _, grp, pbase, fbase, tag, _ in PERIODS:
    for i in range(8):
        r = list(lines[find_idx(lines, 820201 + i)].split("\t"))
        r[0] = str(fbase + i)
        r[1] = grp
        r[2] = str(pbase + i)
        # PriceType/Price/GlobalLimit/Sort 全照源不动（数值 1:1）
        r[7] = r[7].replace("寻宝券1207", "周年寻宝券1228").replace("马戏", "周年")
        rows.append("\t".join(r))
anchor = find_idx(lines, 820208)
lines[anchor + 1:anchor + 1] = rows
write(f, lines)
print("FlashSalePack OK: 820501-08 / 820601-08（档位价·全服限量·Sort 全照马戏）")

# ---- 5. AO 101037 / 101038 ----
f = "ActvOnline__ActvOnline.tsv"
lines = read(f)
assert_absent(lines, [p[0] for p in PERIODS], "AO")
rows = []
for ao, fsid, _, _, _, tag, note in PERIODS:
    r = list(lines[find_idx(lines, 101029)].split("\t"))
    r[0] = ao
    r[1] = note
    r[4] = fsid
    r[17] = "101109"
    r[21] = "DK_img_Activity_anniv_flashsale_icon"
    r[22] = "DK_img_Activity_anniv_flashsale_bg"
    r[38] = GROUP
    r[43] = "1"                                    # ★政策：节日活动一律 shield=1
    rows.append("\t".join(r))
anchor = find_idx(lines, 101029)
lines[anchor + 1:anchor + 1] = rows
write(f, lines)
print("AO OK: 101037(W1) / 101038(W3)  RT40005沿用 / MailID101109 / shield=1 / grp=%s" % GROUP)

# ---- 6. i18n（含补马戏漏掉的礼包名）----
t = I18n()
fs = ["限时抢购", "Flash Sale", "Venta Relámpago", "Vente Éclair", "Obral Kilat", "Blitzverkauf",
      "타임세일", "限時搶購", "Молниеносная распродажа", "Блискавичний розпродаж", "フラッシュセール",
      "Vendita Lampo", "Wyprzedaż Błyskawiczna", "Venda Relâmpago", "Şimşek İndirimi", "เซลสายฟ้าแลบ"]
for ao in ("101037", "101038"):
    t.add("TXT_ActvOnline_ActvName_" + ao, fs)
    t.add2("TXT_ActvOnline_ActvDesc_" + ao,
           "每日三场限时开抢！全服限量、每场每档限购一次，抢到即赚，手慢无。",
           "Three flash sale windows daily! Server-wide limited stock, one purchase per tier per window "
           "— first come, first served.")
for _, _, _, pbase, _, _, _ in PERIODS:
    for i in range(8):
        t.add("TXT_Pack_Name_%d" % (pbase + i), name16(PACK_NAMES[i], ROMAN[i]))
t.flush()

# ---- 7. 收工断言 ----
FSP = read("ActvFlashSale__ActvFlashSalePack.tsv")
for _, _, grp, pbase, fbase, tag, _ in PERIODS:
    g = [ln.split("\t") for ln in FSP if len(ln.split("\t")) > 2 and ln.split("\t")[1] == grp]
    assert len(g) == 8, "%s 档位数不对: %d" % (tag, len(g))
    src = [ln.split("\t") for ln in FSP if len(ln.split("\t")) > 2 and ln.split("\t")[1] == "82021"]
    for a, b in zip(sorted(g, key=lambda x: int(x[6])), sorted(src, key=lambda x: int(x[6]))):
        assert (a[3], a[4], a[5], a[6]) == (b[3], b[4], b[5], b[6]), \
            "%s 档位 %s 的 价格/限量/Sort 与马戏不一致: %s vs %s" % (tag, a[0], a[3:7], b[3:7])
    # Sort 与价格同向（must-check：新增行漏填 Sort 会排到最末）
    assert [x[6] for x in sorted(g, key=lambda y: int(y[0]))] == [str(i + 1) for i in range(8)], \
        "%s Sort 不连续" % tag
print("断言 · 两期各 8 档 ✓ · 价格/全服限量/Sort 与马戏逐档一致 ✓")

RR = read("Reward__Reward.tsv")
# ★号段一律从 PERIODS 推导，**禁止硬编码** —— 2026-08-25 实踩：让号时只改了 PERIODS 的
#   pack_base（211109→211126），这两行断言还写着旧号段，于是数出 0 个寻宝券、白失败一轮。
GRPS = {p[3] + i for p in PERIODS for i in range(8)}
bad = [ln.split("\t")[1] for ln in RR
       if len(ln.split("\t")) > 3 and ln.split("\t")[1].isdigit()
       and int(ln.split("\t")[1]) in GRPS and ln.split("\t")[3] in ("1207", "1209", "1210")]
assert not bad, "奖励组仍有马戏道具残留: %s" % sorted(set(bad))
hunt = sum(1 for ln in RR if len(ln.split("\t")) > 3 and ln.split("\t")[1].isdigit()
           and int(ln.split("\t")[1]) in GRPS and ln.split("\t")[3] == IT_HUNT)
assert hunt == 4, "周年寻宝券应出现在 4 个坑（两期各 2 档），实际 %d" % hunt
print("断言 · 零马戏道具残留 ✓ · 周年寻宝券占 4 坑（两期 × 直购1/直购4）✓")

AO = read("ActvOnline__ActvOnline.tsv")
for ao, _, _, _, _, _, _ in PERIODS:
    row = [ln.split("\t") for ln in AO if ln.split("\t")[0] == ao][0]
    assert row[43] == "1", "%s shield 未填 1" % ao
    assert row[17] == "101109", "%s MailID 缺失" % ao
print("断言 · 两行 shield=1 + MailID=101109 ✓")
print("ALL DONE batch7")
