# -*- coding: utf-8 -*-
"""周年庆 块A 批次7：Item 1226 改名 + 珍宝集市 ×2（勋章出口）

用户 2026-08-24 拍板：「A 先做」+「庆典券可以改名为庆典钥匙」

## ① Item 1226「周年庆典券」→「周年庆典钥匙」
改名理由=它是**福箱的开箱钥匙**（ActvCrafting 1518/1519 的 Consume），叫「券」容易和
1228 周年寻宝券 / 1212 高级扭蛋券 混。
动到的地方（`TXT_Item_Name_1226` / `_Desc_1226` 两个 i18n key **目前还不存在**，建的时候直接用新名）：
  1. `Item__Item.tsv` 1226 的 col1 名 + col4 描述
  2. `ActvExchange` 里巡游集市 ×4 那个 1226 SKU 的展示名（col4）
⚠️ **Item 1226 这行归块B**（见台账 §三 分工协议），本脚本只改块A 侧；
   已同步通知块B 用完全一致的字符串改，否则 id 级 3-way merge 会冲突。

## ② 珍宝集市 ×2（任务书 A2#6）
福箱产出的 **1227 周年纪念勋章** 目前只产不消，本批建出口。

| 期 | AO | ContentID | 窗口 | 纪念卡 SKU | 回收 |
|---|---|---|---|---|---|
| 期1 | **101346** | ActvExchange **1346** | W1-W2（跟凌霜池） | 180084 月下定心 | 不配 |
| 期2 | **101347** | ActvExchange **1347** | W3-W4（跟柳柳池） | 180087 周年私誓 | **1227,2022** |

克隆源 = 马戏珍宝集市 `AO 101343 / ContentID 1343`（15 SKU）。改动：
- 消耗货币 `1210 马戏勋章` → **`1227 周年纪念勋章`**（14 个 SKU 全换）
- 顶部资源 c33 `1209|1210` → **`1226|1227`**
- 纪念卡 SKU 按期换；**马戏第二张卡 SKU（134315 鎏金魅影）整行丢掉**——周年每期只有一张卡，
  而且 180084 在两分支上是两张不同的卡（台账 §五），别再多引用一次
- hub → **148**（块B 主 hub）
- **Sort 全部显式沿用马戏的值且已去重**（马戏有 998 撞两次，丢掉 134315 后自然解决）。
  must-check 有条目：新增 SKU 漏填 Sort ⇒ 默认 0 ⇒ 排到列表最末（马戏 15000 勋章的顶级大奖就栽过）
"""
import io, os, sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
T = lambda n: os.path.join(REPO, "tsv", n)

NEW_NAME = "周年庆典钥匙"
NEW_DESC = "周年庆典钥匙，可开启周年福箱，赢取珍稀奖励！"
OLD_NAME = "周年庆典券"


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

# ============================================================
# ① Item 1226 改名
# ============================================================
p = T("Item__Item.tsv")
lines = read(p)
i = find(lines, "1226")
assert i > 0, "Item 1226 缺失"
f = lines[i].split("\t")
assert f[1] == OLD_NAME, "Item 1226 现名是 %r，不是预期的 %r（可能已改过或块B 改了别的）" % (f[1], OLD_NAME)
f[1] = NEW_NAME
f[3] = NEW_DESC
lines[i] = "\t".join(f)
write(p, lines)
report.append("Item 1226 改名: %s → %s（描述同步）" % (OLD_NAME, NEW_NAME))

# ActvExchange 里 1226 SKU 的展示名
p = T("ActvExchange__ActvExchange.tsv")
lines = read(p)
n = 0
for k, ln in enumerate(lines):
    fl = ln.split("\t")
    if len(fl) > 4 and fl[3] == "1226" and OLD_NAME in fl[4]:
        fl[4] = fl[4].replace(OLD_NAME, NEW_NAME)
        lines[k] = "\t".join(fl)
        n += 1
write(p, lines)
report.append("ActvExchange 1226 SKU 展示名同步 %d 处（巡游集市 ×4）" % n)

# ============================================================
# ② 珍宝集市 ×2
# ============================================================
PERIODS = [
    # AO, ContentID, 期名, 纪念卡Item, 卡名, 回收
    ("101346", "1346", "期1 凌霜 W1-W2", "180084", "月下定心（纪念卡）", ""),
    ("101347", "1347", "期2 柳柳 W3-W4", "180087", "周年私誓（纪念卡）", "1227,2022"),
]
# 货架：照马戏 1343 的 14 行（丢掉第二张卡 134315），Sort 沿用且已无重复
# (ChangeItem, 展示名, ChangeItemNum, 需要数量, 限购, Sort, 标签)  —— CARD 占位符按期替换
SHELF = [
    ("1216",   "返场船只皮肤自选宝箱", "1", 15000, 1,    1000, "专属"),
    ("52003",  "万能传奇信物",       "1", 100,   5,    999,  "<size=40>50%</size>"),
    ("1080",   "头像框自选礼包",      "1", 1000,  1,    998,  "专属"),
    ("CARD",   "CARD",             "1", 150,   5,    997,  "专属"),
    ("154002", "幸运家具木匣",        "1", 1000,  1,    996,  ""),
    ("166004", "传奇英雄装备宝箱",     "1", 700,   3,    993,  ""),
    ("55000",  "通用技能碎片",        "1", 200,   100,  992,  ""),
    ("52003",  "万能传奇信物",       "1", 200,   100,  991,  ""),
    ("166006", "幸运英雄装备宝箱",     "1", 50,    300,  990,  "83%"),
    ("19003",  "传奇技能书",         "1", 20,    300,  989,  ""),
    ("55101",  "神秘金属",           "1", 25,    100,  988,  ""),
    ("55100",  "高级木板",           "1", 8,     300,  987,  ""),
    ("1015",   "硬木板",            "1000", 1,   9999, 986,  ""),
    ("1008",   "冒险阅历",           "1000", 1,   9999, 985,  ""),
]
assert len({s[5] for s in SHELF}) == len(SHELF), "Sort 有重复"

# AO
p = T("ActvOnline__ActvOnline.tsv")
lines = read(p)
src_i = find(lines, "101343")
assert src_i > 0, "克隆源 AO 101343 缺失"
for ao, cid, label, card, cardname, rec in PERIODS:
    assert find(lines, ao) == -1, "AO 已存在 " + ao
ins = []
for ao, cid, label, card, cardname, rec in PERIODS:
    r = lines[src_i].split("\t")
    r[0] = ao
    r[1] = "26周年庆-周年珍宝集市-%s" % label
    r[4] = cid
    r[7] = "0"                                        # ActvType 13 在 TC 豁免名单里
    r[21] = "DK_img_Activity_anniv_market_icon"       # 写目标名待出图
    r[22] = "DK_img_Activity_anniversary_bg_2"
    r[33] = "1226|1227"                               # 顶部资源：钥匙|勋章
    r[38] = "148"                                     # 块B 主 hub
    r[44] = rec                                       # 回收只配期2
    ins.append("\t".join(r))
lines[src_i + 1:src_i + 1] = ins
write(p, lines)
report.append("AO OK: 101346/101347（c33=1226|1227 / hub=148 / 回收只配 101347）")

# ActvExchange 行
p = T("ActvExchange__ActvExchange.tsv")
lines = read(p)
lines, tail = tail_split(lines)
exist_cid = set(ln.split("\t")[1] for ln in lines if len(ln.split("\t")) > 1)
proto = None
for ln in lines:
    fl = ln.split("\t")
    if len(fl) > 9 and fl[1] == "1343":
        proto = fl
        break
assert proto, "找不到 ActvExchange 1343 原型行"
NC = len(proto)
new = []
for ao, cid, label, card, cardname, rec in PERIODS:
    assert cid not in exist_cid, "ActvExchange ContentID 已存在 " + cid
    for seq, (item, name, num, need, limit, sort, tag) in enumerate(SHELF):
        it = card if item == "CARD" else item
        nm = cardname if name == "CARD" else name
        r = [""] * NC
        r[0] = cid + "%02d" % seq
        r[1] = cid
        r[2] = "1"
        r[3] = it
        r[4] = nm
        r[5] = num
        r[6] = "1227"                 # 消耗 = 周年纪念勋章
        r[7] = str(need)
        r[8] = str(limit)
        r[9] = str(sort)
        if NC > 11:
            r[11] = tag
        new.append("\t".join(r))
lines.extend(new)
write(p, lines + tail)
report.append("ActvExchange OK: 1346 / 1347 各 %d SKU，共 %d 行（消耗全换 1227；Sort 显式且无重复）"
              % (len(SHELF), len(new)))

print("== 周年庆 批次7（改名 + 珍宝集市×2）完成 ==")
for x in report:
    print("  +", x)
print("""
勋章闭环：福箱 1518/1519 产出 1227 → 珍宝集市 1346/1347 消耗 1227 → 期2 结束回收。

要同步给块B：Item 1226 名字/描述已改成「周年庆典钥匙」，那行归块B，
请用完全一致的字符串改一遍（否则合并冲突）：
  col1  = 周年庆典钥匙
  col4  = 周年庆典钥匙，可开启周年福箱，赢取珍稀奖励！
i18n `TXT_Item_Name_1226` / `TXT_Item_Desc_1226` 两边都还没建，建的时候用新名。

待补：
  - 集市入口图标 DK_img_Activity_anniv_market_icon（图未跑）
  - 每期的「皮肤」SKU：马戏那版有 1216 返场船只皮肤自选宝箱（通用件，已保留）；
    周年专属皮（二周年主城皮等）未建 ID，不上架
""")
