r"""挖孔成就礼包（AchievePack 121，15 档）转化：每档 解锁关 / 价格 / 内容 / 有资格人数（全部挖孔玩家 & 付费玩家）/ 买家 / 转化率；每人买了几档。
依赖同目录 level_exact.json（q_level_exact.py 出）与 q_dig.json（sku 段）。跑法：在 C:\ADHD_agent\skills\x3-festival-monitor 下 `python <本文件> <输出目录>`。"""
import sys, json, os, subprocess, csv, collections
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]
def git(p): return subprocess.run(["git", "-C", "C:/x3-project", "show", f"origin/master:gdconfig/tsv/{p}"], capture_output=True).stdout.decode("utf-8")
ap = [r for r in csv.reader(git("Pack__AchievePack.tsv").splitlines(), delimiter="\t") if r and r[0] == "121"][0]
packs, unlock = ap[4].split("|"), [int(x) for x in ap[7].split("|")]
pk = {r[0]: r for r in csv.reader(git("Pack__Pack.tsv").splitlines(), delimiter="\t") if r and r[0].isdigit()}
rw = collections.defaultdict(list)
for r in csv.reader(git("Reward__Reward.tsv").splitlines(), delimiter="\t"):
    if len(r) > 5 and r[1].isdigit(): rw[r[1]].append((r[3], r[4], r[5]))
ex = json.load(open(os.path.join(OUT, "level_exact.json"), encoding="utf-8"))
def elig(n, payer=None, key="payer"):   # 通关 ≥ n 关：cur>n，或 cur==n 且已通
    return sum((r["u"] if r["cur"] > n else (r["cur_cleared"] if r["cur"] == n else 0)) for r in ex if payer is None or r[key] == payer)
sku = {r["iap_id"]: r for r in json.load(open(os.path.join(OUT, "q_dig.json"), encoding="utf-8"))["sku"]}
rows = []
for p, n in zip(packs, unlock):
    c = rw.get(pk[p][13], [])
    sh = sum(int(x[2]) for x in c if x[0] == "8501001"); card = sum(int(x[2]) for x in c if x[0] == "180092")
    s = sku.get(p, {}); b = s.get("buyers", 0); price = float(s.get("price") or pk[p][6] or 0)  # 实收价优先：Pack col6 只是美元备注（208517 备注 99.99、实为 $49.99）
    ea, ep, eg = elig(n), elig(n, True), elig(n, True, "gpayer")
    rows.append({"pack": p, "unlock": n, "price": price, "shovel": sh, "card": card, "sh_per_usd": round(sh / price, 1) if price else None,
                 "elig_all": ea, "elig_pay": ep, "elig_gpay": eg, "conv_gpay": round(100 * b / eg, 1) if eg else None, "buyers": b, "rev": s.get("rev", 0),
                 "conv_all": round(100 * b / ea, 1) if ea else None, "conv_pay": round(100 * b / ep, 1) if ep else None})
ids = ",".join(f"'{p}'" for p in packs)
k = m.query(f"""SELECT n, count(*) u FROM (SELECT o.user_id, count(distinct o.iap_id) n FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0
  AND o.partition_date BETWEEN '2026-09-27' AND '2026-10-06' AND o.created_at >= TIMESTAMP '2026-09-28 08:00:00' AND o.created_at < TIMESTAMP '2026-10-05 08:00:00'
  AND o.user_id<>'2105947' AND o.iap_id IN ({ids}) {m.SERVER_FILTER} GROUP BY 1) GROUP BY 1 ORDER BY 1""")
json.dump({"tiers": rows, "tiers_per_buyer": k}, open(os.path.join(OUT, "q_ach.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
for r in rows: print(r)
print(k)
