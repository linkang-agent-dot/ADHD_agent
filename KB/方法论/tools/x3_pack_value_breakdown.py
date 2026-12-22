# -*- coding: utf-8 -*-
r"""x3_pack_value_breakdown.py —— 「玩家实际为这个道具付了多少钱」

## 解决什么问题
「$19.99 给 10 个 = $2/个」是**名义单价**，会高估——因为那 $19.99 里还塞了钻石、VIP点数、
别的养成道具。真实口径是：**把包内每个道具折成钻石价值，算目标道具占多少，再按占比摊售价**。

    摊后 $/个 = 售价 × (该道具价值 / 养成道具总价值) ÷ 数量

## 三条口径（2026-09-03 与用户对齐后定的，别改）
1. **钻石和 VIP 点数不参与占比**，但要单列出来让人看见量。
   理由：钻石在 76% 的包里恰好把售价"兑付满"(占比≈100%)，算进去会把所有包冲成一个样；
   VIP 点数的锚(200钻/100点)没有纯直购包背书，可信度低。
2. **无法定价的道具单列一栏**，不要静默丢掉——它们的价值未计，会低估该包道具侧，
   看占比时要知道这个包"漏算了什么"。（☠ 这条是被用户纠正出来的，第一版就是漏了）
3. 单价锚只认「零钻·单一道具的纯直购包」反推（§九）。`--derive-anchors` 可重新扫一遍全站。

## 用法
    python x3_pack_value_breakdown.py --item 7002              # 异国美酒
    python x3_pack_value_breakdown.py --item 51001-51099       # 指定英雄信物(合并计)
    python x3_pack_value_breakdown.py --derive-anchors         # 重扫全站纯直购包，输出可用的锚
    python x3_pack_value_breakdown.py --item 7002 -o out.csv --top 50

依赖：配置来自 gdconfig（--branch 默认 origin/dev = 线上口径）；
      流水来自货架体检 `KB\产出-数据分析\X3_礼包货架体检\X3_全站SKU明细_2034条_FINAL.csv`。
☠ join key 是 `Pack__Pack.tsv` 的「列1/备注」列(idx2)，不是 Name 列 —— 见 x3_sku_item_join.py 的坑1。
"""
import argparse, collections, csv, io, os, subprocess, sys

try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception: pass

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）
REPO = RR.DEFAULT_REPO   # 2026-09-23 从禁用老仓 C:\x3\gdconfig 切到 x3-project
SKU_CSV = r"C:\ADHD_agent\KB\产出-数据分析\X3_礼包货架体检\X3_全站SKU明细_2034条_FINAL.csv"
EXCL = {"1002", "2022", "2021"}          # 钻石 / 100VIP点数 / 10VIP点数
TOOLDIR = os.path.dirname(os.path.abspath(__file__))


def load_unit():
    """复用 x3_pack_rate_compare.py 的 UNIT，单价表只有一份，别各自维护。"""
    import importlib.util
    p = os.path.join(TOOLDIR, "x3_pack_rate_compare.py")
    spec = importlib.util.spec_from_file_location("_rate", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return {k: v for k, v in m.UNIT.items() if v}


def tsv(repo, branch, name, cache):
    p = os.path.join(cache, name + ".tsv")
    if not os.path.exists(p):
        if branch:
            io.open(p, "wb").write(subprocess.run(
                ["git", "-C", RR.resolve(repo), "show", "%s:%s%s.tsv" % (branch, RR.TSV, name)],
                capture_output=True).stdout)
        else:
            p = os.path.join(RR.gdconfig_dir(repo), "tsv", name + ".tsv")
    for l in io.open(p, encoding="utf-8", errors="replace"):
        yield l.rstrip("\n").split("\t")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--item", help="道具ID 或 区间 51001-51099（区间内合并计数）")
    ap.add_argument("--derive-anchors", action="store_true", help="重扫全站纯直购包，输出可用的钻价锚")
    ap.add_argument("--branch", default="origin/dev")
    ap.add_argument("--repo", default=REPO, help="x3-project 仓根/worktree（默认 %(default)s）")
    ap.add_argument("--sku-csv", default=SKU_CSV)
    ap.add_argument("--top", type=int, default=20)
    ap.add_argument("-o", "--out")
    a = ap.parse_args()
    cache = os.path.join(os.environ.get("TEMP", "."), "x3_pack_value_cache_x3p")   # _x3p：与老仓时代缓存隔离
    os.makedirs(cache, exist_ok=True)
    T = lambda n: tsv(a.repo, a.branch, n, cache)

    itname = {}
    for c in T("Item__Item"):
        if c and c[0].isdigit(): itname.setdefault(c[0], c[1] if len(c) > 1 else "")
    grp = collections.defaultdict(list)
    for c in T("Reward__Reward"):
        if len(c) > 6 and c[0].isdigit() and c[1].isdigit(): grp[c[1]].append((c[3], c[5]))
    price = {}
    for c in T("Pack__PackPrice"):
        if c and c[0].isdigit() and len(c) > 1 and c[1].lstrip("-").isdigit():
            price[c[0]] = int(c[1]) / 100.0
    memo = {}
    for c in T("Pack__Pack"):
        if c and c[0].isdigit() and len(c) > 36: memo.setdefault(c[2], (price.get(c[7]), c[13], c[0]))

    if a.derive_anchors:
        pure = collections.defaultdict(list)
        for m, (usd, ct, pid) in memo.items():
            if not usd: continue
            items = [(i, int(q)) for i, q in grp.get(ct, []) if q.isdigit() and int(q) > 0]
            if any(i == "1002" for i, _ in items): continue          # 含钻石的不算纯包
            core = [(i, q) for i, q in items if i not in EXCL]
            if len(core) == 1: pure[core[0][0]].append((usd, core[0][1], m))
        print("=== 零钻·单一道具纯直购包 → 可用的钻价锚（1USD=500钻）===")
        for iid, lst in sorted(pure.items(), key=lambda kv: -len(kv[1])):
            rates = sorted(round(q / u, 3) for u, q, _ in lst)
            if len(lst) >= 2 and len(set(rates)) <= 3:
                mid = rates[len(rates) // 2]
                print('    "%s": %-6.0f # %s  %d个包 恒 %.2f 个/$' % (
                    iid, 500 / mid, itname.get(iid, "?"), len(lst), mid))
        return

    if not a.item: ap.error("给 --item 或 --derive-anchors")
    if "-" in a.item:
        s, e = a.item.split("-"); rng = range(int(s), int(e) + 1)
        match = lambda i: i.isdigit() and int(i) in rng
    else:
        match = lambda i: i == a.item
    UNIT = load_unit()
    sku = list(csv.DictReader(io.open(a.sku_csv, encoding="utf-8-sig")))
    res = []
    for s in sku:
        m = memo.get(s["sku"])
        if not m or not m[0]: continue
        usd, ct, pid = m
        items = grp.get(ct, [])
        n = sum(int(q) for i, q in items if match(i) and q.isdigit())
        if n <= 0: continue
        vals, qty, unk, gem, vip, tgt = collections.Counter(), {}, [], 0, 0, 0
        for i, q in items:
            if not q.isdigit(): continue
            q = int(q); nm = itname.get(i, i)
            if i == "1002": gem += q; continue
            if i in ("2022", "2021"): vip += q * (100 if i == "2022" else 10); continue
            u = UNIT.get(i)
            if u is None: unk.append("%s×%d" % (nm, q)); continue
            v = q * u; vals[nm] += v; qty[nm] = qty.get(nm, 0) + q
            if match(i): tgt += v
        tv = sum(vals.values()) or 1
        res.append(dict(rank=int(s["rank"]), sku=s["sku"], usd=usd, revenue=int(s["revenue_usd"]),
                        buyers=int(s["buyers"]), qty=n, share_pct=round(100 * tgt / tv, 1),
                        paid_per_unit=round(usd * (tgt / tv) / n, 2), gem=gem, vip=vip,
                        composition=" | ".join("%s×%d %.0f%%" % (k, qty[k], 100 * v / tv)
                                               for k, v in vals.most_common()),
                        unanchored=" | ".join(unk) or "—", pack_id=pid))
    print("命中 %d 个付费 SKU，合计流水 $%s" % (len(res), format(sum(r["revenue"] for r in res), ",")))
    for r in res[:a.top]:
        print("#%-5d %-28s $%-7g 流水$%-9s 买家%-6d 数量%-5d 占比%5.1f%% 摊后$%.2f/个" % (
            r["rank"], r["sku"][:28], r["usd"], format(r["revenue"], ","), r["buyers"],
            r["qty"], r["share_pct"], r["paid_per_unit"]))
        print("      钻%d VIP%d | %s%s" % (r["gem"], r["vip"], r["composition"][:90],
                                          ("  ⚠️无锚:" + r["unanchored"][:40]) if r["unanchored"] != "—" else ""))
    if a.out and res:
        with io.open(a.out, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(res[0].keys())); w.writeheader(); w.writerows(res)
        print("已写", a.out)


if __name__ == "__main__":
    main()
