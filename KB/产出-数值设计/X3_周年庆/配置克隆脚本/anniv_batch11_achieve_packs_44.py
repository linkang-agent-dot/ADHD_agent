# -*- coding: utf-8 -*-
"""周年庆 块A 批次11：大富翁四期成就礼包各建独立礼包组（44 个 Pack）

用户 2026-08-24 拍板：「**4期44包，因为内容会变**」

## 修的是什么
`AchievePack 107/108/109/111`（周年四期）的接线（Target / TriggerParameter）本来是对的，
但 `PackList` 全指向**马戏那套** `2801012-2801022`：
  - 主数据名 c35 = 「**马戏**寻宝礼包」/「**马戏**珍藏礼包」—— **这列进 dim.iap**，付费归因会算成马戏
  - 礼包内容装 `180083 幻紫魅影`（马戏卡）/ `180084`
⇒ 周年大富翁的成就礼包，玩家花真钱买到马戏纪念卡，账面还记成马戏收入。
**且那批礼包马戏 group 106 也在用，不能改名/改内容**（会破坏马戏），只能给周年克隆独立的。

## ID 分配（现查 dev + dev_festival 双分支都空）
| 期 | AchievePack 组 | Pack | 内容 Reward 组 | 本期纪念卡 |
|---|---|---|---|---|
| W1 凌霜 | 108 | **2801030-2801040** | **1028039-1028044** | `180084` 月下定心 |
| W2 赛米拉 | 107 | **2801041-2801051** | **1028045-1028050** | `180085` 星海私宴 |
| W3 柳柳 | 109 | **2801052-2801062** | **1028051-1028056** | `180087` 周年私誓 |
| W4 海盗 | 111 | **2801063-2801073** | **1028057-1028062** | **未建 → 该行不发卡** |

11 档 → 6 个内容组（照马戏映射：档1-5 各自一组，档6-11 共用最后一组）。
数量沿用马戏基线（罗盘 3/9/17/35/85/170、钻石 1000/2500/5000/10000/25000/50000、
VIP 5/10/25/50/100/250、卡 1/1/1/2/3/3）。**数值 1:1 未动，待用户过审。**

W4 按 D8-c「未建的外显不顶位」：**整行不发卡**（罗盘/钻石/VIP 照给），
海盗纪念卡建好后往 1028057-1028062 六组各补一行即可。
"""
import io, os, sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
T = lambda n: os.path.join(REPO, "tsv", n)


def read(p):
    with io.open(p, "r", encoding="utf-8", newline="") as f:
        return f.read().split("\n")


def write(p, lines):
    with io.open(p, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))


def find(lines, rid):
    for i, ln in enumerate(lines):
        if ln.startswith(rid + "\t"):
            return i
    return -1


def tail_split(lines):
    if lines and lines[-1] == "":
        return lines[:-1], [""]
    return lines, []


# 期定义：(AchievePack组, 期名, Pack起点, 内容组起点, 卡Item or None, 卡名)
PERIODS = [
    ("108", "W1凌霜",   2801030, 1028039, "180084", "月下定心（纪念卡）"),
    ("107", "W2赛米拉", 2801041, 1028045, "180085", "星海私宴（纪念卡）"),
    ("109", "W3柳柳",   2801052, 1028051, "180087", "周年私誓（纪念卡）"),
    ("111", "W4海盗",   2801063, 1028057, None,     None),
]
# 6 个内容组的数量（罗盘, 钻石, VIP, 卡）—— 马戏基线
TIER_CONTENT = [(3, 1000, 5, 1), (9, 2500, 10, 1), (17, 5000, 25, 1),
                (35, 10000, 50, 2), (85, 25000, 100, 3), (170, 50000, 250, 3)]
# 11 档 → 内容组下标（档1-5 各自，档6-11 共用第 6 组）
TIER_TO_GROUP = [0, 1, 2, 3, 4, 5, 5, 5, 5, 5, 5]
PACK_NAME = ["周年寻宝礼包", "周年寻宝礼包", "周年寻宝礼包", "周年寻宝礼包",
             "周年珍藏礼包", "周年至宝礼包", "周年至宝礼包", "周年至宝礼包",
             "周年至宝礼包", "周年至宝礼包", "周年至宝礼包"]
SRC_PACKS = [str(x) for x in range(2801012, 2801023)]      # 马戏 11 档，作克隆模板

report = []

# ---------- 1. Reward：24 个内容组 ----------
p = T("Reward__Reward.tsv")
lines = read(p)
lines, tail = tail_split(lines)
exist = {ln.split("\t")[1] for ln in lines if len(ln.split("\t")) > 1}
rid = 16103300
new = []
for grp, label, pk0, cg0, card, cardname in PERIODS:
    for k, (compass, gem, vip, cardnum) in enumerate(TIER_CONTENT):
        g = str(cg0 + k)
        assert g not in exist, "Reward 组已存在 " + g
        rowset = [("1057", "航海罗盘", compass), ("1002", "钻石", gem), ("2022", "VIP点数", vip)]
        if card:
            rowset.append((card, cardname, cardnum))
        for it, nm, num in rowset:
            new.append("\t".join([str(rid), g, "1", it, "%s-%s" % (label, nm), str(num),
                                  "", "1", "10000", "", "", "", "", "", str(rid)]))
            rid += 1
lines.extend(new)
write(p, lines + tail)
report.append("Reward OK: 内容组 1028039-1028062（24 组 / %d 行），行 id 16103300+；W4 六组不含卡" % len(new))

# ---------- 2. Pack：44 个档位礼包 ----------
p = T("Pack__Pack.tsv")
lines = read(p)
lines, tail = tail_split(lines)
src = {}
for s in SRC_PACKS:
    i = find(lines, s)
    assert i > 0, "克隆源 Pack %s 缺失" % s
    src[s] = lines[i].split("\t")
for grp, label, pk0, cg0, card, cardname in PERIODS:
    for k in range(11):
        assert find(lines, str(pk0 + k)) == -1, "Pack 已存在 %d" % (pk0 + k)
anchor = max(find(lines, s) for s in SRC_PACKS)
ins = []
for grp, label, pk0, cg0, card, cardname in PERIODS:
    for k in range(11):
        r = list(src[SRC_PACKS[k]])
        r[0] = str(pk0 + k)
        r[13] = str(cg0 + TIER_TO_GROUP[k])          # content = 本期该档的内容组
        if len(r) > 35:
            r[35] = "%s-%s" % (PACK_NAME[k], label)  # c35 主数据名（进 dim.iap），去掉马戏词
        ins.append("\t".join(r))
lines[anchor + 1:anchor + 1] = ins
write(p, lines + tail)
report.append("Pack OK: 44 个档位礼包 2801030-2801073（价格档位沿用马戏；主数据名已去马戏词）")

# ---------- 3. AchievePack 四组 PackList 重指 ----------
p = T("Pack__AchievePack.tsv")
lines = read(p)
for grp, label, pk0, cg0, card, cardname in PERIODS:
    i = find(lines, grp)
    assert i > 0, "AchievePack 组 %s 缺失" % grp
    f = lines[i].split("\t")
    old = f[4]
    f[4] = "|".join(str(pk0 + k) for k in range(11))
    if len(f) > 11:
        f[11] = "26周年庆-大富翁%s-成就礼包（独立礼包组，不再共用马戏 2801012-022）" % label
    lines[i] = "\t".join(f)
    report.append("AchievePack %s(%s) PackList: %s… → %d-%d" % (grp, label, old[:22], pk0, pk0 + 10))
write(p, lines)

# ---------- 4. 复验：四组不再引用马戏礼包 ----------
lines = read(p)
bad = []
for grp, label, *_ in PERIODS:
    i = find(lines, grp)
    for pid in lines[i].split("\t")[4].split("|"):
        if pid in SRC_PACKS:
            bad.append("%s 仍引用马戏 %s" % (grp, pid))
report.append("复验：%s" % ("✅ 四组全部改用周年独立礼包" if not bad else "🔴 " + "; ".join(bad)))

print("== 周年庆 批次11（成就礼包 44 包）完成 ==")
for x in report:
    print("  +", x)
print("""
🔴 W4 海盗期六组内容不含纪念卡（海盗卡未建）——建好后往 1028057-1028062 各补一行，
   数量照其余三期：档1-3 各 1 张、档4 2 张、档5-6 各 3 张。

数值仍是马戏 1:1 基线（罗盘 3/9/17/35/85/170、钻石 1000→50000、VIP 5→250、卡 1/1/1/2/3/3），
按任务书 §五 待用户过审。

⚠️ 这 44 个包是**真金白银付费包**，建完要通知块B 填进累充白名单
（AO 100601/100602 col49）—— 但块B 已实测：**白名单要等两边分支真合并后才能填**，
它现在在自己分支上查不到这些 ID。
""")
