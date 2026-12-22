# -*- coding: utf-8 -*-
"""周年庆 收口批：累充白名单（AO 100601/100602 col49）—— **发现式，不手抄清单**

任务书 §四 + must-check：新建的付费包必须追加进本节日累充白名单，
**漏了 = 玩家付了钱不计累充**（世界杯 ChainPack701 五档栽过、夏日也漏过）。

## 为什么写成「发现式」而不是手抄
马戏那版是手抄 66 个 ID 一次配全（circus_batch9）。问题：
  - 谁后加一个付费包，就得记得回来补这份手抄清单 —— 必漏
  - 块A/块B 并行时，两边各自知道一半，手抄必然对不齐
本脚本改成**从配置反查**：顺着周年庆各活动的引用链把付费包捞出来，
所以「新加了包」自动就进白名单，不依赖人记。

## ⚠️ 运行前提（2026-08-24 实测踩到）
块A 的付费包（BP 130057-130060 / 门票阶梯 81323-81325 / 寻宝豪礼 / 福箱连锁 / 扭蛋…）
**在块B 分支上根本不存在**（在块A 未推的 worktree 里）。
⇒ **必须等两边分支合并之后再跑本脚本**，否则圈进去的是一半，另一半照样不计累充。
   脚本会打印「发现 N 个包」并按类别列出，跑之前先看这个数对不对。

用法：
    python anniv_batch10_whitelist.py --dry-run     # 只报告
    python anniv_batch10_whitelist.py               # 写入 AO col49
"""
import sys, os, csv, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anniv_common import REPO, read, write, find_idx, GROUP

sys.stdout.reconfigure(encoding="utf-8")

FUND_AOS = ["100601", "100602"]          # 两套累充，白名单一致
ANNIV_ANCHOR_ITEMS = {"1057", "1226"}    # 大富翁罗盘 + 周年福箱钥匙


def tbl(f):
    p = os.path.join(REPO, "tsv", f)
    if not os.path.exists(p):
        return []
    return list(csv.reader(open(p, encoding="utf-8"), delimiter="\t"))


def rows(f, ds=6):
    return [x for x in tbl(f)[ds:] if x and x[0].strip()]


PACK = {x[0]: x for x in rows("Pack__Pack.tsv")}
AO = {x[0]: x for x in rows("ActvOnline__ActvOnline.tsv")}

# 周年庆的活动 = 挂在主 hub 148 或块A 子 hub 147 的全部 AO
ANNIV_AOS = {aid: r for aid, r in AO.items() if len(r) > 38 and r[38] in (GROUP, "147")}
ANNIV_CIDS = {r[4] for r in ANNIV_AOS.values() if len(r) > 4 and r[4]}

found = {}          # packId -> 来源说明
anchor_found = {}   # 本轮局部锚点补包专用；允许 --anchors-only 最小范围写入


def add(pid, why):
    pid = str(pid).strip()
    if not pid or pid not in PACK:
        return
    p = PACK[pid]
    # 只圈**真金白银**付费包：Price(c7) 非空 = 走 PackPrice 的 IAP/金砖。
    # 钻石购买走 useGem 分支不加累充（reference_x3_monetization_mechanics），圈了无意义。
    if not (len(p) > 7 and p[7].strip()):
        return
    found.setdefault(pid, why)


# --- 1) 每日礼包：ActvPack.PackList ---
for r in rows("ActvPack__ActvPack.tsv"):
    if r[0] in ANNIV_CIDS and len(r) > 2:
        for pid in r[2].split("|"):
            add(pid, "每日礼包 ActvPack %s" % r[0])

# --- 2) 周卡：ActvWeeklyCardTier.Pack ---
for r in rows("ActvWeeklyCard__ActvWeeklyCardTier.tsv"):
    if len(r) > 3 and r[1] in ANNIV_CIDS:
        add(r[3], "周卡 Tier %s" % r[0])

# --- 3) 连锁/装饰/门票阶梯/福箱连锁：ChainPack.PackList（AO col31 引用的链）---
chain_ids = {r[31] for r in ANNIV_AOS.values() if len(r) > 31 and r[31]}
for r in rows("Pack__ChainPack.tsv"):
    if r[0] in chain_ids and len(r) > 4:
        for pid in r[4].split("|"):
            add(pid, "连锁 ChainPack %s" % r[0])

# --- 4) 拜访门头包：ActvVisitPack.PackID ---
for r in rows("ActvVisitPack__ActvVisitPack.tsv"):
    if r[0] in ANNIV_CIDS and len(r) > 2:
        add(r[2], "拜访门头包 VisitPack %s" % r[0])

# --- 5) 限时抢购：只圈 PriceType=1（真金白银），钻石档跳过 ---
fs_groups = {r[10] for r in rows("ActvFlashSale__ActvFlashSale.tsv") if r[0] in ANNIV_CIDS and len(r) > 10}
for r in rows("ActvFlashSale__ActvFlashSalePack.tsv"):
    if len(r) > 3 and r[1] in fs_groups and r[3] == "1":
        add(r[2], "限时抢购直购档 %s" % r[0])

# --- 5b) 许愿池：ActvWishingPool.PackID（1002001 = $4.99 许愿礼包，马戏白名单里也有）---
for r in rows("ActvWishingPool__ActvWishingPool.tsv"):
    if r[0] in ANNIV_CIDS and len(r) > 5:
        add(r[5], "许愿池礼包 WishingPool %s" % r[0])

# --- 5c) 大富翁成就礼包：Pack__AchievePack，靠 col9 TriggerParameter = 活动 cfgID 关联 ---
#     ⚠️ must-check 点名：成就礼包是**独立表**，不在 ActvVoyage 主表里，只搬主表会整块漏掉。
for r in rows("Pack__AchievePack.tsv"):
    if len(r) > 9 and r[9] in ANNIV_CIDS | set(ANNIV_AOS):
        for pid in (r[4].split("|") if len(r) > 4 else []):
            add(pid, "大富翁成就礼包 AchievePack %s" % r[0])

# --- 5d) 道具获取途径锚点包：Item.ObtainID -> ItemObtain(type=10) -> Pack ---
#     大富翁罗盘 1057 是跨节日共用道具，锚点包 ContentID 仍挂尼罗 102808，客户端按同 ActvType
#     回退到当前周年大富翁；因此不能只按 Pack.ContentID 是否属于周年活动来发现，必须从目标道具反查。
item_rows = {r[0]: r for r in rows("Item__Item.tsv")}
obtain_rows = {r[0]: r for r in rows("ItemObtain__ItemObtain.tsv")}
for item_id in ANNIV_ANCHOR_ITEMS:
    item = item_rows.get(item_id)
    if not item or len(item) <= 10:
        continue
    for obtain_id in item[10].split("|"):
        obtain = obtain_rows.get(obtain_id)
        if not obtain or len(obtain) <= 5 or obtain[4] != "10":
            continue
        for pid in obtain[5].split("|"):
            why = "锚点礼包 Item %s/Obtain %s" % (item_id, obtain_id)
            add(pid, why)
            if pid in found:
                anchor_found[pid] = why

# --- 6) BP 付费包：BattlePassScore 的付费包列（块A 建，合并后才有）---
for f, col in (("ActvBattlePassScore__BattlePassScore.tsv", None),
               ("ActvBattlePass__BattlePass.tsv", None)):
    for r in rows(f):
        if len(r) > 1 and r[0] in ANNIV_CIDS:
            for cell in r:
                for pid in str(cell).split("|"):
                    if pid.strip().isdigit() and pid.strip() in PACK:
                        add(pid, "BP 付费包 %s" % r[0])

# --- 7) AO 自身绑定的礼包列（c51 ActivityBoundPacks）---
for aid, r in ANNIV_AOS.items():
    if len(r) > 51 and r[51]:
        for pid in r[51].split("|"):
            add(pid, "AO %s 绑定包" % aid)

# ---------- 报告 ----------
ap = argparse.ArgumentParser()
ap.add_argument("--dry-run", action="store_true")
ap.add_argument("--anchors-only", action="store_true",
                help="只把大富翁/周年钥匙锚点包增量并入现有白名单，不触碰其它包")
a = ap.parse_args()
selected = anchor_found if a.anchors_only else found

print("=" * 68)
print("周年庆累充白名单 · 发现式收集")
print("=" * 68)
print("周年庆活动（hub %s + 147）: %d 个 → ContentID %d 个" % (GROUP, len(ANNIV_AOS), len(ANNIV_CIDS)))
print("发现付费包: **%d 个**%s\n" %
      (len(selected), "（anchors-only）" if a.anchors_only else ""))
by = {}
for pid, why in sorted(selected.items()):
    by.setdefault(why.split()[0], []).append(pid)
for k, v in sorted(by.items()):
    print("  %-16s %3d 个  %s" % (k, len(v), sorted(v)))

print("\n⚠️ 参照：马戏 AO 100599 圈了 **66** 个包。若本次明显偏少，")
print("   多半是块A 的分支还没合进来（BP/寻宝豪礼/福箱连锁/扭蛋的包都在他那边）。")

new_ids = sorted(selected, key=lambda x: (len(x), x))
if a.dry_run:
    print("\n[dry-run] 不写盘。将增量并入 AO %s 的 col49：" % "/".join(FUND_AOS))
    print("  " + "|".join(new_ids))
    sys.exit(0)

f = "ActvOnline__ActvOnline.tsv"
lines = read(f)
for aid in FUND_AOS:
    i = find_idx(lines, aid)
    r = lines[i].split("\t")
    while len(r) <= 49:
        r.append("")
    existing = [x for x in r[49].split("|") if x]
    r[49] = "|".join(existing + [x for x in new_ids if x not in existing])
    lines[i] = "\t".join(r)
write(f, lines)
print("\n✅ 已增量写入 AO %s 的 col49（本轮发现 %d 个包，保留原白名单）" %
      ("/".join(FUND_AOS), len(selected)))
print("   收工必跑：python anniv_scan.py  +  本地 ExportTable.py")
