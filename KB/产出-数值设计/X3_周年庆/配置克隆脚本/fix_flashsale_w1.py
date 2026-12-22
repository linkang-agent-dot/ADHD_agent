# -*- coding: utf-8 -*-
"""限时抢购 W1 货架重构（D50 定稿，Group 82051）。

与 W3 的差异：
  - W1 的 820505/820508 已经是庆典钥匙（ca7934e1 改过），所以只需把 ×40→×25，×500 不动
  - 211143（$99.99 罗盘档）同样是纯罗盘单行，要补钻石+VIP

改动：
  A) Reward 改 3 组：211130 钥匙40→25 / 211131 罗盘45→50 / 211143 罗盘200→250
  B) Reward 给 211143 补钻50000+VIP500（原纯罗盘单行）
  C) Reward 新增 3 组 211151/211152/211153（行 id 16106191 起）
  D) Pack 新增 3 个 211151/211152/211153
  E) Pack+Reward 删 3 个：211127/211128/211129
  F) ActvFlashSalePack：删 820502/503/504，新增 820510/511/512，重排 Sort + 备注按工具锚重算
"""
import io, sys

R = sys.argv[1]
RW, PK, FS = R + "/tsv/Reward__Reward.tsv", R + "/tsv/Pack__Pack.tsv", R + "/tsv/ActvFlashSale__ActvFlashSalePack.tsv"
rd = lambda p: io.open(p, "r", encoding="utf-8", newline="").read().split("\n")
rw, pk, fs = rd(RW), rd(PK), rd(FS)

# ---------- A) 改 3 组 ----------
EDIT = {("211130", "1226"): "25", ("211131", "1057"): "50", ("211143", "1057"): "250"}
hit = 0
for i, ln in enumerate(rw):
    c = ln.split("\t")
    if len(c) > 6 and c[0].isdigit() and (c[1], c[3]) in EDIT:
        old = c[5]; c[5] = EDIT[(c[1], c[3])]
        rw[i] = "\t".join(c)
        print("  [A] 组%s %s(%s) x%s -> x%s" % (c[1], c[3], c[4][:8], old, c[5])); hit += 1
assert hit == 3, "A 应改 3 行，实为 %d" % hit

# ---------- B) 211143 补钻石+VIP（模板取 211133 的钻石/VIP 行） ----------
cur = [ln.split("\t") for ln in rw if ln.split("\t")[0].isdigit() and ln.split("\t")[1] == "211143"]
assert len(cur) == 1 and cur[0][3] == "1057", "211143 现态非预期: %s" % [c[:6] for c in cur]
tpl99 = {c[3]: c for c in (ln.split("\t") for ln in rw) if len(c) > 5 and c[0].isdigit() and c[1] == "211133" and c[3] in ("1002", "2022")}
assert set(tpl99) == {"1002", "2022"}
addB = []
for k, (iid, num) in enumerate((("1002", "50000"), ("2022", "500"))):
    r = list(tpl99[iid]); rid = 16106191 + k
    r[0] = str(rid); r[1] = "211143"; r[5] = num
    if r[-1].isdigit(): r[-1] = str(rid)
    addB.append("\t".join(r))
    print("  [B] 211143 + 行%s %s x%s" % (rid, iid, num))

# ---------- E-1) 删 Reward 3 组 ----------
DELG = {"211127", "211128", "211129"}
kept, d = [], 0
for ln in rw:
    c = ln.split("\t")
    if len(c) > 2 and c[0].isdigit() and c[1] in DELG: d += 1; continue
    kept.append(ln)
rw = kept
assert d == 3, "Reward 该删 3 行，实删 %d" % d
print("  [E] Reward 删 3 行（组 211127/128/129）")

# ---------- C) 新增 3 组 ----------
tpl19 = sorted([c for c in (ln.split("\t") for ln in rw) if len(c) > 5 and c[0].isdigit() and c[1] == "211131"], key=lambda c: int(c[0]))
tpl99l = sorted([c for c in (ln.split("\t") for ln in rw) if len(c) > 5 and c[0].isdigit() and c[1] == "211133"], key=lambda c: int(c[0]))
assert len(tpl19) == 3 and len(tpl99l) == 3
NEW = [("211151", tpl19,  [("1022", "永生玫瑰", "50"),  ("1002", "钻石", "10000"), ("2022", "100 VIP点数", "100")]),
       ("211152", tpl19,  [("7002", "异国美酒", "25"),  ("1002", "钻石", "10000"), ("2022", "100 VIP点数", "100")]),
       ("211153", tpl99l, [("1022", "永生玫瑰", "200"), ("1002", "钻石", "50000"), ("2022", "100 VIP点数", "500")])]
rid = 16106193
addC = []
for grp, base, items in NEW:
    for k, (iid, nm, num) in enumerate(items):
        r = list(base[k]); r[0] = str(rid); r[1] = grp; r[3] = iid; r[4] = nm; r[5] = num
        if r[-1].isdigit(): r[-1] = str(rid)
        addC.append("\t".join(r)); print("  [C] 新 行%s 组%s %s×%s" % (rid, grp, nm, num)); rid += 1
while rw and rw[-1] == "": rw.pop()
rw += addB + addC + [""]

# ---------- D) 新增 3 Pack + E-2) 删 3 Pack ----------
pkm = {c[0]: c for c in (ln.split("\t") for ln in pk) if len(c) > 13 and c[0].isdigit()}
NEWP = [("211151", pkm["211131"], "26周年庆活动-限时抢购W1-直购2b玫瑰", "限时抢购直购包二"),
        ("211152", pkm["211131"], "26周年庆活动-限时抢购W1-直购2c美酒", "限时抢购直购包二"),
        ("211153", pkm["211133"], "26周年庆活动-限时抢购W1-直购4b玫瑰", "限时抢购直购包四")]
addP = []
for pid, base, note, mall in NEWP:
    r = list(base); r[0] = pid; r[2] = note; r[13] = pid; r[35] = mall
    addP.append("\t".join(r)); print("  [D] 新 Pack %s %s" % (pid, note))
DELP = {"211127", "211128", "211129"}
kept, d = [], 0
for ln in pk:
    c = ln.split("\t")
    if len(c) > 2 and c[0].isdigit() and c[0] in DELP: d += 1; continue
    kept.append(ln)
pk = kept
assert d == 3
print("  [E] Pack 删 3 个")
while pk and pk[-1] == "": pk.pop()
pk += addP + [""]

# ---------- F) FlashSalePack ----------
SORT = {
 "820501": ("1", "钻-1 钻500:1小时通用加速11004x2 = 1600钻 ROI3.20"),
 "820505": ("2", "直购-1 $4.99(PackPrice105):周年庆典钥匙1226x25+钻石2500+VIP点数2022x25 = 10625钻 ROI4.26"),
 "820506": ("3", "直购-2 $19.99(PackPrice111):航海罗盘1057x50+钻石10000+VIP点数2022x100 = 55000钻 ROI5.50"),
 "820510": ("4", "直购-2b $19.99(PackPrice111):永生玫瑰1022x50+钻石10000+VIP点数2022x100 = 53600钻 ROI5.36"),
 "820511": ("5", "直购-2c $19.99(PackPrice111):异国美酒7002x25+钻石10000+VIP点数2022x100 = 55000钻 ROI5.50"),
 "820507": ("6", "直购-3 $49.99(PackPrice116):万能传奇信物52003x25+钻石25000+VIP点数2022x250 = 100000钻 ROI4.00"),
 "820508": ("7", "直购-4 $99.99(PackPrice115):周年庆典钥匙1226x500+钻石50000+VIP点数2022x500 = 212500钻 ROI4.25"),
 "820512": ("8", "直购-4b $99.99(PackPrice115):永生玫瑰1022x200+钻石50000+VIP点数2022x500 = 244400钻 ROI4.89"),
 "820509": ("9", "直购-5 $99.99(PackPrice115):航海罗盘1057x250+钻石50000+VIP点数2022x500 = 275000钻 ROI5.50"),
}
fsm = {c[0]: c for c in (ln.split("\t") for ln in fs) if len(c) > 6 and c[0].isdigit()}
def mk(nid, tid, pid, srt):
    r = list(fsm[tid]); r[0] = nid; r[2] = pid; r[6] = srt; r[7] = SORT[nid][1]
    return "\t".join(r)
addF = [mk("820510", "820506", "211151", "4"), mk("820511", "820506", "211152", "5"), mk("820512", "820508", "211153", "8")]
DELF = {"820502", "820503", "820504"}
kept, d = [], 0
for ln in fs:
    c = ln.split("\t")
    if len(c) > 6 and c[0].isdigit():
        if c[0] in DELF: d += 1; continue
        if c[0] in SORT:
            c[6], c[7] = SORT[c[0]]; ln = "\t".join(c)
            print("  [F] %s Sort=%s" % (c[0], c[6]))
    kept.append(ln)
fs = kept
assert d == 3
print("  [F] FlashSalePack 删 3 行 + 新增 820510/511/512")
while fs and fs[-1] == "": fs.pop()
fs += addF + [""]

io.open(RW, "w", encoding="utf-8", newline="").write("\n".join(rw))
io.open(PK, "w", encoding="utf-8", newline="").write("\n".join(pk))
io.open(FS, "w", encoding="utf-8", newline="").write("\n".join(fs))
print("  OK")
