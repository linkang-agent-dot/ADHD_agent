# -*- coding: utf-8 -*-
r"""X3 道具投放全景反查：给几个道具 ID，一次出「它们被哪些 Reward 组发 + 每个组挂在哪个渠道」。

## 为什么要这个
换皮节日算投放总量时，人的本能是「看这张表配了多少」，但同一件外显往往同时挂在
**六个互不相干的渠道**上，漏掉任一个，算出来的坑深就是错的：
  福箱阶段奖 / 排行榜（还分本服·全服）/ 大富翁累计 / 成就礼包 / 签到 / 集市兑换
周年庆实测：三张高级纪念卡单人可得 43~72 张，而满级只需 16 张 —— 超发 3~4.5 倍，
就是因为几条渠道各自配的时候都只看了自己那张表。

## 两个容易算错的地方（工具已处理/已标注）
1. **榜奖的张数要乘名次数**：`RankRewardSlotCfg` 一行覆盖一个名次段。
   如「名次 4-5 发 3 张」= 实发 6 张，「名次 6-10 发 1 张」= 实发 5 张。
   工具会打印名次段与「段内实发总量」，同时给出「单人最多可得」（各渠道取最优名次）。
2. **人人可得 vs 竞争性**：阶段奖/累计/签到/礼包是人人可得（决定坑深），
   榜奖是竞争性（只影响头部）。工具分开统计，别混加。

## 用法
    python x3_item_drop_map.py 180090 180087 180085              # 默认 --repo C:\x3-project（读 gdconfig\tsv 磁盘）
    （2026-09-23 默认已切 x3-project；老仓 C:/x3/gdconfig 及 gdcfg-* worktree 2026-09-22 起全禁用（连查询都不许），传过来会直接拒绝）
    python x3_item_drop_map.py --repo <WT> --name 纪念卡        # 按道具名关键词
    python x3_item_drop_map.py --repo <WT> 5304302 --verbose   # 打印每组完整内容物
"""
import argparse
import collections
import csv
import io
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

# (表文件, 渠道标签, 存 RewardID 的列名, 是否人人可得)
CHANNELS = [
    ("ActvCrafting__ActvCraftingOtherReward.tsv", "福箱阶段奖", "RewardID", True),
    ("ActvVoyage__ActvVoyageOtherReward.tsv", "大富翁累计", "RewardID", True),
    ("ActvVoyage__ActvVoyageProgressReward.tsv", "大富翁进度奖", "RewardID", True),
    ("ActvLogin__ActvLogin.tsv", "签到", "Reward", True),
    ("Pack__Pack.tsv", "礼包内容", "Content", True),
    ("ActvBattlePass__BattlePassReward.tsv", "BP轨道", "RewardID", True),
    ("ActvBattlePassScore__BattlePassScoreReward.tsv", "BP积分轨", "RewardID", True),
    ("ActvPuzzle__ActvPuzzleReward.tsv", "拼图阶段奖", "RewardID", True),
    ("ActvWishingPool__ActvWishingPoolReward.tsv", "许愿池", "RewardID", True),
    ("Rank__RankRewardSlotCfg.tsv", "榜奖", "RewardID", False),
]


def load(repo, rel):
    p = os.path.join(repo, "tsv", rel)
    if not os.path.exists(p):
        return None
    rows = list(csv.reader(io.open(p, encoding="utf-8", newline=""), delimiter="\t"))
    ds = next((i for i, r in enumerate(rows) if r and r[0].strip().isdigit()), None)
    if ds is None or ds < 2:
        return None
    return {"name": rows[ds - 1], "data": [r for r in rows[ds:] if r and r[0].strip().isdigit()]}


def cell(t, row, field):
    if field not in t["name"]:
        return ""
    i = t["name"].index(field)
    return row[i].strip() if i < len(row) else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("items", nargs="*", help="道具 ID")
    ap.add_argument("--repo", default=RR.DEFAULT_REPO,
                    help="x3-project 仓根/worktree 根或其 gdconfig 目录（默认 C:/x3-project，只读磁盘；老仓一律拒绝）")
    ap.add_argument("--name", help="按道具名关键词补充目标")
    ap.add_argument("--verbose", action="store_true", help="打印每组完整内容物")
    a = ap.parse_args()

    a.repo = RR.gdconfig_dir(a.repo)   # → <仓>/gdconfig（下面有 tsv/）
    it = load(a.repo, "Item__Item.tsv")
    iname = {r[0].strip(): cell(it, r, "Name") for r in it["data"]}
    targets = set(a.items)
    if a.name:
        targets |= {k for k, v in iname.items() if a.name in (v or "")}
    if not targets:
        ap.error("给道具 ID 或 --name")

    rw = load(a.repo, "Reward__Reward.tsv")
    ri, ii, mi = (rw["name"].index(x) for x in ("RewardID", "ItemID", "MinNum"))
    grp_target = collections.defaultdict(list)   # 组 -> [(道具, 数量)]
    grp_all = collections.defaultdict(list)
    for r in rw["data"]:
        g, iid = r[ri].strip(), r[ii].strip()
        num = r[mi].strip() if mi < len(r) else ""
        grp_all[g].append((iid, num))
        if iid in targets:
            grp_target[g].append((iid, int(num or 0)))

    # 组 -> [(渠道标签, 名次段/备注, 段内名次数, 人人可得)]
    where = collections.defaultdict(list)
    for rel, lbl, col, everyone in CHANNELS:
        t = load(a.repo, rel)
        if not t or col not in t["name"]:
            continue
        ci = t["name"].index(col)
        for r in t["data"]:
            g = r[ci].strip() if ci < len(r) else ""
            if g not in grp_target:
                continue
            slots, note = 1, ""
            if "RankSlotBegin" in t["name"]:
                b = int(cell(t, r, "RankSlotBegin") or 1)
                e = int(cell(t, r, "RankSlotEnd") or b)
                slots = max(1, e - b + 1)
                note = "榜%s 名次%s-%s" % (cell(t, r, "RankType"), b, e)
            where[g].append((lbl, note, slots, everyone))
    # 同一组被同一渠道的多行引用（如多个 Pack 发同一 Content 组）只算一次，另记引用份数
    for g in list(where):
        agg = {}
        for lbl, note, slots, everyone in where[g]:
            k = (lbl, note, slots, everyone)
            agg[k] = agg.get(k, 0) + 1
        where[g] = [(k[0], k[1], k[2], k[3], n) for k, n in agg.items()]

    # 集市兑换单独处理（不走 Reward 组，直接给道具）
    ex = load(a.repo, "ActvExchange__ActvExchange.tsv")
    exchange = []
    if ex:
        for r in ex["data"]:
            if cell(ex, r, "ChangeItem") in targets:
                exchange.append((cell(ex, r, "ContentID"), r[0].strip(), cell(ex, r, "ChangeItem"),
                                 cell(ex, r, "ChangeItemNum"), cell(ex, r, "NeedItem"),
                                 cell(ex, r, "NeedItemNum"), cell(ex, r, "Limit")))

    print("=" * 96)
    print("%-9s %-20s %-6s %-7s %s" % ("Reward组", "道具", "每份", "名次数", "渠道"))
    per_item_everyone = collections.Counter()
    per_item_rank_best = collections.defaultdict(int)
    per_item_rank_total = collections.Counter()
    for g in sorted(grp_target, key=lambda x: int(x)):
        for iid, num in grp_target[g]:
            wl = where.get(g) or [("(未反查到渠道)", "", 1, True, 1)]
            counted = False
            for lbl, note, slots, everyone, refs in wl:
                tag = lbl + ("（%s）" % note if note else "") + (" ×%d处引用" % refs if refs > 1 else "")
                print("%-9s %-20s %-6s %-7s %s" % (g, (iname.get(iid) or iid)[:20], num,
                                                   slots if not everyone else "-", tag))
                if everyone:
                    if not counted:          # 同一组只计一次，别被多处引用放大
                        per_item_everyone[iid] += num
                        counted = True
                else:
                    per_item_rank_total[iid] += num * slots
                    per_item_rank_best[iid] = max(per_item_rank_best[iid], num)

    if exchange:
        print("\n集市兑换（不走 Reward 组）:")
        for cid, row, iid, n, need, needn, lim in exchange:
            print("   组%-6s 行%-8s %-18s ×%-3s  需 %s×%-6s 限购%s"
                  % (cid, row, (iname.get(iid) or iid)[:18], n, (iname.get(need) or need)[:8], needn, lim))

    print("\n" + "-" * 96)
    print("按道具汇总（★人人可得那列才决定坑深；榜奖是竞争性，只影响头部）:")
    for iid in sorted(targets, key=lambda x: (x not in per_item_everyone, x)):
        if iid not in per_item_everyone and iid not in per_item_rank_total:
            continue
        e = per_item_everyone[iid]
        print("   %-20s ★人人可得 %-5d 榜奖单人最多 %-4d 榜奖全服实发 %-5d 单人上限≈%d"
              % ((iname.get(iid) or iid)[:20], e, per_item_rank_best[iid],
                 per_item_rank_total[iid], e + per_item_rank_best[iid]))
    if a.verbose:
        print("\n各组完整内容物:")
        for g in sorted(grp_target, key=lambda x: int(x)):
            body = " , ".join("%s×%s" % ((iname.get(i) or i)[:14], n) for i, n in grp_all[g])
            print("   组%-9s %s" % (g, body[:150]))
    print("\n提示：改投放前先对齐「满级需要多少张」（MemorialCardLevel 的 Num 累加），"
          "人人可得总量 > 满级需求 = 全民满级零深度。")


if __name__ == "__main__":
    main()
