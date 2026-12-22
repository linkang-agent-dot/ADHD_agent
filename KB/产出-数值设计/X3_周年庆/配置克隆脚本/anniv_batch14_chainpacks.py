# -*- coding: utf-8 -*-
"""周年庆 块A 批次14：三条付费连锁链（寻宝豪礼 / 福箱连锁 / 扭蛋券礼包）+ 同步 4 个道具 DK 名

用户 2026-08-24：付费包「**这个不用变，用之前的就行了**」⇒ 档位与内容**照马戏 1:1**，
只做道具 ID 映射与去残留，不重定 ROI。

| 链 | ChainPack | 档数 | Pack | 挂在 | 马戏源 |
|---|---|---|---|---|---|
| 寻宝豪礼 | **712** | 10 | **81340-81349** | `AO 103103` 外圈内圈 c31 | ChainPack 705 |
| 福箱连锁 | **711** | 11 | **211109-211119** | `AO 101031/101032` 福箱 c31 | ChainPack 703 |
| 扭蛋券礼包 | **713** | 3 | **13042-13044** | `AO 101033/101035` 扭蛋 c31 | ChainPack 707 |

Pack 的 `content`(c13) 按源表惯例 = **自身 ID**，所以同时要建同号 Reward 组
（batch8 就是漏了这层导致导表 `depend_keys not existed`）。

## 逐组 dump 过的道具映射（守 must-check「复用前必须 dump」）
| 源组 | 含源节日件 | 处置 |
|---|---|---|
| 寻宝豪礼 81302-81306 / 81310（付费档 + 首免档） | 🔴 `1207 马戏团寻宝券` | → **1228 周年寻宝券** |
| 寻宝豪礼 81312-81315（免费档） | ✅ 无 | 原样 |
| 福箱连锁 211035-211045（全 11 档） | 🔴 `1209 马戏门票` | → **1226 周年庆典钥匙** |
| 扭蛋券礼包 13031-13033 | ✅ 无（1211/1212 是通用命名） | 原样 |

⚠️ Pack `c35` 主数据名（进 dim.iap）一律去马戏词：
「寻宝豪礼」→「周年寻宝豪礼」、「马戏门票礼包/马戏礼包N」→「周年庆典钥匙礼包/周年礼包N」、
「高级扭蛋券礼包」保持（本来无节日词）。

## 顺带：同步 4 个道具 DK 名（块B 2026-08-24 通知）
块B 也出了 1226-1229 的道具图，但**色板锚错了**（锚成场景包装套装的翡翠绿+海盗高帆，
而 1226 是开福箱的钥匙，福箱美术定稿是 `凌霜=黑/象牙白/香槟金·八芒星`、`柳柳=深蓝宝石/香槟金·蓝晶花`）。
块B 已废弃自己那批、改指块A 出的图，并统一了 DK 名 ⇒ 块A 侧同步改，保持两分支逐字一致：
```
1226 → DK_anniversary_key_icon
1227 → DK_anniversary_medal_icon
1228 → DK_anniversary_ticket_icon
1229 → DK_icon_global_anniversary_invitation
```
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


report = []

# 三条链定义：(新ChainPack, 源ChainPack, 链名, [(新Pack, 源Pack)...], 道具映射, 主数据名替换)
CHAINS = [
    ("712", "705", "周年寻宝豪礼",
     list(zip([str(81340 + i) for i in range(10)],
              "81310 81302 81312 81303 81313 81304 81314 81305 81315 81306".split())),
     {"1207": ("1228", "周年寻宝券")},
     [("寻宝豪礼", "周年寻宝豪礼")]),
    ("711", "703", "周年福箱连锁",
     list(zip([str(211109 + i) for i in range(11)], [str(211035 + i) for i in range(11)])),
     {"1209": ("1226", "周年庆典钥匙")},
     [("马戏门票礼包", "周年庆典钥匙礼包"), ("马戏礼包", "周年礼包")]),
    ("713", "707", "高级扭蛋券礼包",
     list(zip(["13042", "13043", "13044"], ["13031", "13032", "13033"])),
     {},
     []),
]

# ---------- 1. Reward：每个新 Pack 一个同号内容组 ----------
p = T("Reward__Reward.tsv")
lines = read(p)
lines, tail = tail_split(lines)
src_rw = {}
for ln in lines:
    f = ln.split("\t")
    if len(f) > 5:
        src_rw.setdefault(f[1], []).append(f)
exist = set(src_rw)
rid = 16103700
new, swapped = [], 0
for cp, cp_src, cname, packs, itemmap, _ in CHAINS:
    for np_, sp in packs:
        assert np_ not in exist, "Reward 组已存在 " + np_
        assert sp in src_rw, "源 Reward 组缺失 " + sp
        for r0 in src_rw[sp]:
            r = list(r0)
            r[0] = str(rid)
            r[1] = np_
            if r[3] in itemmap:
                r[3], r[4] = itemmap[r[3]][0], itemmap[r[3]][1]
                swapped += 1
            if len(r) > 14:
                r[14] = str(rid)
            new.append("\t".join(r))
            rid += 1
lines.extend(new)
write(p, lines + tail)
report.append("Reward OK: 24 个内容组 / %d 行，行 id 16103700+；源节日道具换了 %d 处" % (len(new), swapped))

# ---------- 2. Pack：24 个新礼包 ----------
p = T("Pack__Pack.tsv")
lines = read(p)
lines, tail = tail_split(lines)
allpacks = [(np_, sp, name_sub) for cp, cs, cn, packs, im, name_sub in CHAINS for np_, sp in packs]
for np_, sp, _ in allpacks:
    assert find(lines, np_) == -1, "Pack 已存在 " + np_
    assert find(lines, sp) > 0, "克隆源 Pack 缺失 " + sp
anchor = max(find(lines, sp) for _, sp, _ in allpacks)
ins = []
for np_, sp, name_sub in allpacks:
    r = lines[find(lines, sp)].split("\t")
    r = list(r)
    r[0] = np_
    r[13] = np_                                  # content = 自身（照源表惯例）
    if len(r) > 35:
        nm = r[35]
        for a, b in name_sub:
            nm = nm.replace(a, b)
        r[35] = nm
    ins.append("\t".join(r))
lines[anchor + 1:anchor + 1] = ins
write(p, lines + tail)
report.append("Pack OK: 24 档（81340-81349 / 211109-211119 / 13042-13044），主数据名已去马戏词")

# ---------- 3. ChainPack 711 / 712 / 713 ----------
p = T("Pack__ChainPack.tsv")
lines = read(p)
lines, tail = tail_split(lines)
ins = []
for cp, cp_src, cname, packs, im, _ in CHAINS:
    assert find(lines, cp) == -1, "ChainPack 已存在 " + cp
    i = find(lines, cp_src)
    assert i > 0, "克隆源 ChainPack 缺失 " + cp_src
    r = lines[i].split("\t")
    r[0] = cp
    r[1] = cname
    r[3] = "DK_img_Activity_anniv_chainpack_icon"     # 写目标名待出图
    r[4] = "|".join(np_ for np_, _ in packs)
    if len(r) > 8:
        r[8] = ""                                     # 视频 DK：不带马戏的
    if len(r) > 9:
        r[9] = "26周年庆-%s（克隆 ChainPack %s，档位与内容 1:1，道具已映射）" % (cname, cp_src)
    ins.append("\t".join(r))
lines[find(lines, "708") + 1:find(lines, "708") + 1] = ins
write(p, lines + tail)
report.append("ChainPack OK: 711 福箱连锁(11档) / 712 寻宝豪礼(10档) / 713 扭蛋券礼包(3档)")

# ---------- 4. 接到 AO 的 c31 ChainPackID ----------
p = T("ActvOnline__ActvOnline.tsv")
lines = read(p)
HOOK = {"101031": "711", "101032": "711", "103103": "712", "101033": "713", "101035": "713"}
for aid, cp in HOOK.items():
    i = find(lines, aid)
    assert i > 0, "缺 AO " + aid
    f = lines[i].split("\t")
    assert f[31] in ("", cp), "AO %s c31 已有值 %r" % (aid, f[31])
    f[31] = cp
    lines[i] = "\t".join(f)
write(p, lines)
report.append("AO c31 已接: 101031/101032→711 · 103103→712 · 101033/101035→713（白名单和 HUD 入口靠这条找到礼包）")

# ---------- 5. 同步 4 个道具 DK 名（与块B 对齐） ----------
DKMAP = {"1226": "DK_anniversary_key_icon", "1227": "DK_anniversary_medal_icon",
         "1228": "DK_anniversary_ticket_icon", "1229": "DK_icon_global_anniversary_invitation"}
p = T("Item__Item.tsv")
lines = read(p)
n = 0
for iid, dk in DKMAP.items():
    i = find(lines, iid)
    assert i > 0, "缺 Item " + iid
    f = lines[i].split("\t")
    if f[20] != dk:
        f[20] = dk
        lines[i] = "\t".join(f)
        n += 1
write(p, lines)
report.append("Item DK_Icon 同步块B 命名 %d 行（1226-1229）" % n)

print("== 周年庆 批次14（三条付费连锁链）完成 ==")
for x in report:
    print("  +", x)
print("""
付费包四块里的三块已建（档位与内容照马戏 1:1，用户 2026-08-24「用之前的就行」）：
  寻宝豪礼 712（10 档：免费首档 + 5 付费 $4.99/$9.99/$19.99/$49.99/$99.99 + 4 免费穿插）
  福箱连锁 711（11 档，同款免费/付费交替）
  扭蛋券礼包 713（3 档 $19.99/$49.99/$99.99）
第 4 块（特殊BP ×2 的高级/至尊包）仍等**特殊BP 挂载对象**拍板。

⚠️ 通知块B：付费包已建齐（除特殊BP），累充白名单可以在**两边分支合并后**跑收口批全量填。
   块A 侧付费包全表 = 130057-130060(巡游BP) + 81323-81325(门票阶梯) +
   81340-81349(寻宝豪礼) + 211109-211119(福箱连锁) + 13042-13044(扭蛋券) + 2801030-2801073(成就礼包44)
""")
