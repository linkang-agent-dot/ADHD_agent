# -*- coding: utf-8 -*-
"""限时抢购 W3 货架重构（D50 定稿，只动 W3 / Group 82061）。

钻石档 4→1（只留钻500 加速），直购档 5→8（$19.99 和 $99.99 各扩成三条线），总数 9→9。

改动：
  A) Reward 改 4 组：211138 寻宝券10→钥匙25 / 211139 罗盘45→50
                     211141 寻宝券125→钥匙500 / 211144 罗盘200→250
  B) Reward 新增 3 组 211148/211149/211150（行 id 16106180 起）
  C) Pack 新增 3 个 211148/211149/211150（克隆 211139/211141 结构）
  D) Pack + Reward 删 3 个：211135/211136/211137（钻2500/钻5000/钻10000）
  E) ActvFlashSalePack：删 820602/820603/820604，新增 820610/820611/820612，
     重排 Sort，并把备注 ROI 按 x3_pack_rate_compare 内置锚重算
"""
import io, sys, collections

REPO = sys.argv[1]
RW = REPO + "/tsv/Reward__Reward.tsv"
PK = REPO + "/tsv/Pack__Pack.tsv"
FS = REPO + "/tsv/ActvFlashSale__ActvFlashSalePack.tsv"

# ---------- 读 ----------
def readlines(p):
    return io.open(p, "r", encoding="utf-8", newline="").read().split("\n")

rw = readlines(RW)
pk = readlines(PK)
fs = readlines(FS)

# ---------- A) 改 4 组 ----------
# (组, 旧itemid, 新itemid, 新名字, 新数量)
EDIT = {
    ("211138", "1228"): ("1226", "周年庆典钥匙", "25"),
    ("211139", "1057"): ("1057", "航海罗盘", "50"),
    ("211141", "1228"): ("1226", "周年庆典钥匙", "500"),
    ("211144", "1057"): ("1057", "航海罗盘", "250"),
}
hitA = 0
for i, ln in enumerate(rw):
    if not ln:
        continue
    c = ln.split("\t")
    if len(c) < 7 or not c[0].isdigit():
        continue
    key = (c[1], c[3])
    if key in EDIT:
        nid, nname, nnum = EDIT[key]
        old = "%s(%s)x%s" % (c[3], c[4][:8], c[5])
        c[3], c[4], c[5] = nid, nname, nnum
        rw[i] = "\t".join(c)
        print("  [A] 组%s 行%s  %s -> %s(%s)x%s" % (c[1], c[0], old, nid, nname, nnum))
        hitA += 1
assert hitA == 4, "A 应改 4 行，实为 %d" % hitA

# ---------- D-1) 删 Reward 3 组 ----------
DELG = {"211135", "211136", "211137"}
before = len(rw)
kept = []
delrows = 0
for ln in rw:
    c = ln.split("\t")
    if len(c) > 2 and c[0].isdigit() and c[1] in DELG:
        delrows += 1
        continue
    kept.append(ln)
rw = kept
assert delrows == 3, "Reward 该删 3 行(每组1行)，实删 %d" % delrows
print("  [D] Reward 删 %d 行（组 211135/136/137）" % delrows)

# ---------- B) 新增 3 组 ----------
# 拿 211139 的三行做模板（罗盘/钻石/VIP 结构）
tpl = [ln.split("\t") for ln in rw if ln.split("\t")[0].isdigit() and ln.split("\t")[1] == "211139"]
tpl.sort(key=lambda c: int(c[0]))
assert len(tpl) == 3, "模板组 211139 应 3 行，实为 %d" % len(tpl)
tpl99 = [ln.split("\t") for ln in rw if ln.split("\t")[0].isdigit() and ln.split("\t")[1] == "211141"]
tpl99.sort(key=lambda c: int(c[0]))
assert len(tpl99) == 3

NEW = [
    ("211148", tpl,   [("1022", "永生玫瑰", "50"),  ("1002", "钻石", "10000"), ("2022", "100 VIP点数", "100")]),
    ("211149", tpl,   [("7002", "异国美酒", "25"),  ("1002", "钻石", "10000"), ("2022", "100 VIP点数", "100")]),
    ("211150", tpl99, [("1022", "永生玫瑰", "200"), ("1002", "钻石", "50000"), ("2022", "100 VIP点数", "500")]),
]
rid = 16106180
newrw = []
for grp, base, items in NEW:
    for k, (iid, nm, num) in enumerate(items):
        r = list(base[k])
        r[0] = str(rid); r[1] = grp; r[3] = iid; r[4] = nm; r[5] = num
        if r[-1].isdigit():
            r[-1] = str(rid)
        newrw.append("\t".join(r))
        print("  [B] 新 Reward 行%s 组%s %s(%s)x%s" % (rid, grp, iid, nm, num))
        rid += 1
while rw and rw[-1] == "":
    rw.pop()
rw += newrw + [""]

# ---------- C) 新增 3 Pack + D-2) 删 3 Pack ----------
pkidx = {}
for i, ln in enumerate(pk):
    c = ln.split("\t")
    if len(c) > 2 and c[0].isdigit():
        pkidx[c[0]] = (i, c)
tplP19 = list(pkidx["211139"][1])
tplP99 = list(pkidx["211141"][1])
NEWP = [
    ("211148", tplP19, "26周年庆活动-限时抢购W3-直购2b玫瑰", "限时抢购直购包二"),
    ("211149", tplP19, "26周年庆活动-限时抢购W3-直购2c美酒", "限时抢购直购包二"),
    ("211150", tplP99, "26周年庆活动-限时抢购W3-直购4b玫瑰", "限时抢购直购包四"),
]
addP = []
for pid, base, note, mallname in NEWP:
    r = list(base)
    r[0] = pid; r[2] = note; r[13] = pid; r[35] = mallname
    addP.append("\t".join(r))
    print("  [C] 新 Pack %s  %s  PackPrice=%s" % (pid, note, r[7]))
DELP = {"211135", "211136", "211137"}
kept = []
delp = 0
for ln in pk:
    c = ln.split("\t")
    if len(c) > 2 and c[0].isdigit() and c[0] in DELP:
        delp += 1
        continue
    kept.append(ln)
pk = kept
assert delp == 3, "Pack 该删 3 个，实删 %d" % delp
print("  [D] Pack 删 %d 个（211135/136/137）" % delp)
while pk and pk[-1] == "":
    pk.pop()
pk += addP + [""]

# ---------- E) ActvFlashSalePack ----------
# 新 Sort 与备注（ROI 按 x3_pack_rate_compare 内置锚：罗盘500/美酒1000/玫瑰472/钥匙125/加速800/VIP200）
SORT = {"820601": ("1", "钻-1 钻500:1小时通用加速11004x2 = 1600钻 ROI3.20"),
        "820605": ("2", "直购-1 $4.99(PackPrice105):周年庆典钥匙1226x25+钻石2500+VIP点数2022x25 = 10625钻 ROI4.26"),
        "820606": ("3", "直购-2 $19.99(PackPrice111):航海罗盘1057x50+钻石10000+VIP点数2022x100 = 55000钻 ROI5.50"),
        "820610": ("4", "直购-2b $19.99(PackPrice111):永生玫瑰1022x50+钻石10000+VIP点数2022x100 = 53600钻 ROI5.36"),
        "820611": ("5", "直购-2c $19.99(PackPrice111):异国美酒7002x25+钻石10000+VIP点数2022x100 = 55000钻 ROI5.50"),
        "820607": ("6", "直购-3 $49.99(PackPrice116):万能传奇信物52003x25+钻石25000+VIP点数2022x250 = 100000钻 ROI4.00"),
        "820608": ("7", "直购-4 $99.99(PackPrice115):周年庆典钥匙1226x500+钻石50000+VIP点数2022x500 = 212500钻 ROI4.25"),
        "820612": ("8", "直购-4b $99.99(PackPrice115):永生玫瑰1022x200+钻石50000+VIP点数2022x500 = 244400钻 ROI4.89"),
        "820609": ("9", "直购-5 $99.99(PackPrice115):航海罗盘1057x250+钻石50000+VIP点数2022x500 = 275000钻 ROI5.50"),
        }
DELF = {"820602", "820603", "820604"}
fsidx = {}
for i, ln in enumerate(fs):
    c = ln.split("\t")
    if len(c) > 6 and c[0].isdigit():
        fsidx[c[0]] = (i, c)
# 新增行以 820606 为模板（$19.99）/ 820608（$99.99）
def mkfs(newid, tplid, packid, sort, note):
    r = list(fsidx[tplid][1])
    r[0] = newid; r[2] = packid; r[6] = sort; r[7] = note
    return "\t".join(r)
addF = [mkfs("820610", "820606", "211148", "4", SORT["820610"][1]),
        mkfs("820611", "820606", "211149", "5", SORT["820611"][1]),
        mkfs("820612", "820608", "211150", "8", SORT["820612"][1])]
kept = []
delf = 0
for ln in fs:
    c = ln.split("\t")
    if len(c) > 6 and c[0].isdigit():
        if c[0] in DELF:
            delf += 1
            continue
        if c[0] in SORT:
            c[6], c[7] = SORT[c[0]]
            ln = "\t".join(c)
            print("  [E] %s Sort=%s  %s" % (c[0], c[6], c[7][:58]))
    kept.append(ln)
fs = kept
assert delf == 3, "FlashSalePack 该删 3 行，实删 %d" % delf
print("  [E] FlashSalePack 删 3 行（820602/603/604）")
while fs and fs[-1] == "":
    fs.pop()
fs += addF + [""]
for x in addF:
    c = x.split("\t")
    print("  [E] 新增 %s Sort=%s PackId=%s" % (c[0], c[6], c[2]))

# ---------- 写回 ----------
io.open(RW, "w", encoding="utf-8", newline="").write("\n".join(rw))
io.open(PK, "w", encoding="utf-8", newline="").write("\n".join(pk))
io.open(FS, "w", encoding="utf-8", newline="").write("\n".join(fs))
print("  OK")
