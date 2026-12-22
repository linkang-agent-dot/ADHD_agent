# -*- coding: utf-8 -*-
"""x3_sku_item_join.py —— 「含某类道具的礼包/通行证，在真实流水里排第几」一条命令出表。

把**配置侧投放**（哪些 SKU 产这个道具）和**流水侧表现**（卖了多少钱）join 起来，
省掉回数仓：流水直接用货架体检那份全站 SKU 明细 CSV。

用法:
  python x3_sku_item_join.py --name 信物                      # 按道具名关键词圈
  python x3_sku_item_join.py --ids 51001-51999                # 按道具ID区间圈
  python x3_sku_item_join.py --name 信物 --top 20 -o out.csv   # 出前20 + 落盘全量

☠ 三个必须知道的坑（都实测踩过）：
 1. **流水表的 `sku` 名 = 配置 `Pack__Pack.tsv` 的「列1/备注」列(index 2)，不是 `Name` 列(index 35)**。
    用 Name 去 join 命中数是 **0**；换成备注列才对上（2026-09-03 实测 236 条）。
 2. **通行证要单独走一条路**：BP 的信物在战令轨道里，`Pack.Content` 扫不到。
    链 = `BattlePassScoreReward`(奖励组含目标道具) → `BattlePassScore[5]=奖励组` → `[4]=Pack(高级|至尊)`。
    只扫 Pack.Content 会漏掉全部通行证。
 3. **流水数字是两位有效数字四舍五入**，能排序不能当精确值外报；**同名≠同一个SKU**，
    要改数值必须回到 Pack ID 复核。
"""
import io, os, sys, csv, argparse, collections, subprocess

try: sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception: pass

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）
REPO = RR.DEFAULT_REPO   # 2026-09-23 从禁用老仓切到 x3-project
SKU_CSV = r"C:\ADHD_agent\KB\产出-数据分析\X3_礼包货架体检\X3_全站SKU明细_2034条_FINAL.csv"
TABLES = ["Item__Item", "Reward__Reward", "Pack__Pack", "Pack__PackPrice",
          "ActvBattlePassScore__BattlePassScore", "ActvBattlePassScore__BattlePassScoreReward"]


def load(repo, branch, name, cache):
    """优先读 worktree 的 tsv；给了 --branch 就从该分支 git show（不动工作区）。"""
    p = os.path.join(cache, name + ".tsv")
    if not os.path.exists(p):
        if branch:
            out = subprocess.run(["git", "-C", RR.resolve(repo), "show", f"{branch}:{RR.TSV}{name}.tsv"],
                                 capture_output=True).stdout
            io.open(p, "wb").write(out)
        else:
            p = os.path.join(RR.gdconfig_dir(repo), "tsv", name + ".tsv")
    for l in io.open(p, encoding="utf-8", errors="replace"):
        yield l.rstrip("\n").split("\t")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", help="道具名关键词，如 信物")
    ap.add_argument("--ids", help="道具ID区间，如 51001-51999")
    ap.add_argument("--branch", default="origin/dev", help="从哪个分支读配置(默认 origin/dev=线上口径)")
    ap.add_argument("--repo", default=REPO, help="x3-project 仓根/worktree（默认 %(default)s）")
    ap.add_argument("--sku-csv", default=SKU_CSV)
    ap.add_argument("--top", type=int, default=20)
    ap.add_argument("-o", "--out", help="全量结果落 CSV")
    a = ap.parse_args()
    if not a.name and not a.ids:
        ap.error("至少给 --name 或 --ids")

    cache = os.path.join(os.environ.get("TEMP", "."), "x3_sku_item_join_cache_x3p")   # _x3p：与老仓时代缓存隔离
    os.makedirs(cache, exist_ok=True)
    L = lambda n: load(a.repo, a.branch, n, cache)

    itname = {}
    for c in L("Item__Item"):
        if c and c[0].isdigit():
            itname.setdefault(c[0], c[1] if len(c) > 1 else "")
    lo, hi = (0, 10**9)
    if a.ids:
        s, _, e = a.ids.partition("-"); lo, hi = int(s), int(e or s)
    target = {i for i, n in itname.items()
              if i.isdigit() and lo <= int(i) <= hi and (not a.name or a.name in n)}

    grp = collections.defaultdict(list); tokgrp = set()
    for c in L("Reward__Reward"):
        if len(c) > 6 and c[0].isdigit() and c[1].isdigit():
            grp[c[1]].append((c[3], itname.get(c[3], "?"), c[5]))
            if c[3] in target: tokgrp.add(c[1])

    price = {}
    for c in L("Pack__PackPrice"):
        if c and c[0].isdigit() and len(c) > 1 and c[1].lstrip("-").isdigit():
            price[c[0]] = int(c[1]) / 100.0

    # 坑1：join key 是「列1/备注」(index 2)，不是 Name(index 35)
    memo2pack = collections.defaultdict(list); direct = {}
    for c in L("Pack__Pack"):
        if c and c[0].isdigit() and len(c) > 36:
            memo2pack[c[2]].append(dict(id=c[0], price=price.get(c[7]), gem=c[8], content=c[13]))
            if c[13] in tokgrp: direct[c[2]] = c[13]

    # 坑2：通行证单独一条链
    bpg = collections.defaultdict(set)
    for c in L("ActvBattlePassScore__BattlePassScoreReward"):
        if not (c and c[0].isdigit()): continue
        for v in c[2:8]:
            if v in tokgrp:
                for iid, n, q in grp[v]:
                    if iid in target: bpg[c[1]].add((n, q))
    bp_pack = {}
    for c in L("ActvBattlePassScore__BattlePassScore"):
        if c and c[0].isdigit() and len(c) > 5 and c[5] in bpg:
            for p in [x for x in c[4].replace("|", ",").split(",") if x.strip().isdigit()]:
                bp_pack[p] = c[5]
    bpmemo = {m: g for p, g in bp_pack.items()
              for m, lst in memo2pack.items() if any(x["id"] == p for x in lst)}

    sku = list(csv.DictReader(io.open(a.sku_csv, encoding="utf-8-sig")))
    res = []
    for s in sku:
        m = s["sku"]
        kind = "礼包" if m in direct else ("通行证" if m in bpmemo else None)
        if not kind: continue
        pk = memo2pack.get(m, [{}])[0]
        pz = ("$%.2f" % pk["price"]) if pk.get("price") else (("钻%s" % pk["gem"]) if pk.get("gem") else "")
        if kind == "礼包":
            items = grp.get(direct[m], [])
            t = "; ".join(f"{n}x{q}" for i, n, q in items if i in target)
            o = "; ".join(f"{n}x{q}" for i, n, q in items if i not in target)
        else:
            t = "; ".join(f"{n}x{q}" for n, q in sorted(bpg[bpmemo[m]]))
            o = "(战令轨道)"
        res.append(dict(rank=s["rank"], kind=kind, sku=m, price=pz, buyers=s["buyers"],
                        aov_usd=s["aov_usd"], revenue_usd=s["revenue_usd"],
                        pack_id=pk.get("id", ""), target_items=t, other_items=o))
    tot = sum(int(r["revenue_usd"]) for r in res)
    print(f"命中 SKU: {len(res)} 个 | 合计流水 ${tot:,} | 全站 $5,993,695 的 {100*tot/5993695:.1f}%")
    for r in res[:a.top]:
        print(f"#{r['rank']:<5}{r['kind']:<5}{r['sku'][:30]:<32}{r['price']:<9}"
              f"买家{r['buyers']:<6}客单${r['aov_usd']:<6}流水${r['revenue_usd']}")
        print(f"      {r['target_items'][:110]}")
    if a.out:
        with io.open(a.out, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(res[0].keys())); w.writeheader(); w.writerows(res)
        print("已写", a.out)


if __name__ == "__main__":
    main()
