"""累充线改造模拟（12-10 用户提案）：把「节日总累充 $800 送私密皮」改成「累计 10 天、每天白名单充值 ≥$50 → 最后领大奖 + 每天有充值奖励」，包装成路线。
用黑五真实订单回放：旧规则达成人数、新规则（N 天 × $X）达成人数、两者重叠、差 1–3 天就能达成的人、旧规则在 $800 附近凑单的人。
白名单 = ActvOnline 100657 RechargePointPackWhitelist（origin/dev_festival）；任务 65301：8000 点 = $800。→ route_sim_output.txt"""
import os, csv, json, subprocess, collections
from fetch import q, FESTS, HERE, inl
F = FESTS["黑五"]; st, nd = F["start"], F["days"]
raw = subprocess.run(["git", "-C", r"C:\x3-project", "show", "origin/dev_festival:gdconfig/tsv/ActvOnline__ActvOnline.tsv"], capture_output=True).stdout.decode("utf-8")
rows = list(csv.reader(raw.splitlines(), delimiter="\t")); hdr = next(r for r in rows if r and r[0] == "ID")
wl = next(r for r in rows if r and r[0] == "100657")[hdr.index("RechargePointPackWhitelist")].split("|")
agg = q(f"""SELECT uid, array_join(array_agg(concat(cast(d AS varchar),':',cast(a AS varchar))), ',') s FROM (
 SELECT user_id uid, CAST(floor(date_diff('second', TIMESTAMP '{st}', created_at)/86400.0) AS INTEGER) d, round(sum(pay_price),2) a
 FROM v1090.ods_user_order WHERE pay_status=1 AND actual_charge>0 AND iap_id IN ({inl(wl)}) AND TRY_CAST(server_id AS INTEGER) IN ({F['sv']})
 AND partition_date BETWEEN date_format(TIMESTAMP '{st}' - INTERVAL '1' DAY,'%Y-%m-%d') AND date_format(TIMESTAMP '{st}' + INTERVAL '{nd+1}' DAY,'%Y-%m-%d')
 AND created_at >= TIMESTAMP '{st}' AND created_at < TIMESTAMP '{st}' + INTERVAL '{nd}' DAY GROUP BY 1,2) t GROUP BY 1""", 49000)
U = {a["uid"]: {int(x.split(":")[0]): float(x.split(":")[1]) for x in a["s"].split(",")} for a in agg}
xr = json.load(open(os.path.join(HERE, "raw.json"), encoding="utf-8")); payers = {r["uid"] for r in xr["黑五"]["orders"]}
tot = {u: sum(d.values()) for u, d in U.items()}
L = [f"黑五 {nd} 天 · 白名单 {len(wl)} 个 iap · 白名单付费 {len(U)} 人（节日期全游戏付费 {len(payers)} 人）· 白名单收入 ${sum(tot.values()):.0f}"]
old = {u for u in U if tot[u] >= 800}
L.append(f"== 旧规则 累计 $800：达成 {len(old)} 人；在 $800–900 刚好凑到的 {sum(800<=tot[u]<900 for u in U)} 人；差一点（$600–800）{sum(600<=tot[u]<800 for u in U)} 人")
for X in (30, 50, 100):
    days = {u: sum(1 for a in d.values() if a >= X) for u, d in U.items()}
    dist = collections.Counter(min(v, 15) for v in days.values() if v > 0)
    L.append(f"== 每天 ≥${X} 的天数分布（人数）：" + " · ".join(f"{k}{'+' if k==15 else ''}天:{dist[k]}" for k in range(1, 16)))
    for N in (5, 7, 10):
        new = {u for u, v in days.items() if v >= N}; near = {u for u, v in days.items() if N - 3 <= v < N}
        L.append(f"   N={N}天：达成 {len(new)} 人（其中旧规则也达成 {len(new & old)}；旧达成但新不达成 {len(old - new)}）· 差 1–3 天 {len(near)} 人 · 达成者现累计中位 ${sorted(tot[u] for u in new)[len(new)//2] if new else 0:.0f}")
# 旧达成者的节奏：几天凑到 $800、达成那天之前付了几天
cross = []
for u in old:
    c = 0
    for k, d in enumerate(sorted(U[u]), 1):
        c += U[u][d]
        if c >= 800: cross.append((d, k)); break
L.append(f"== 旧达成者：第几天达成中位 D{sorted(x[0] for x in cross)[len(cross)//2]+1} · 达成时已付费天数中位 {sorted(x[1] for x in cross)[len(cross)//2]}")
open(os.path.join(HERE, "route_sim_output.txt"), "w", encoding="utf-8").write("\n".join(L)); print("\n".join(L))
# —— 用户定性（12-10）：目标就是要「现在达不成」，达不成才有提升空间 → 估每个人离 10×$50 还差多少钱（最省路径：先把已付费但不足 $50 的天补齐，再新开天数）
L.append("== 提升空间（达成 10 天 × ≥$50 还差多少钱，按现在每天 ≥$50 的天数分组）")
def gap(d, N=10, X=50):
    full = sum(1 for a in d.values() if a >= X); part = sorted((X - a for a in d.values() if a < X))
    need = max(0, N - full); cost = sum(part[:need]); need -= min(need, len(part)); return cost + need * X
grp = collections.defaultdict(list)
for u, d in U.items():
    k = sum(1 for a in d.values() if a >= 50)
    if k >= 1: grp["10+" if k >= 10 else "7-9" if k >= 7 else "5-6" if k >= 5 else "3-4" if k >= 3 else "1-2"].append((u, gap(d)))
for g in ("1-2", "3-4", "5-6", "7-9", "10+"):
    xs = grp[g]; gs = sorted(x[1] for x in xs)
    L.append(f"  {g} 天：{len(xs)} 人 · 现在人均白名单 ${sum(tot[u] for u,_ in xs)/max(1,len(xs)):.0f} · 还差中位 ${gs[len(gs)//2] if gs else 0:.0f} · 全员达成合计还差 ${sum(gs):.0f} · 其中旧 $800 达成者 {sum(1 for u,_ in xs if u in old)} 人")
open(os.path.join(HERE, "route_sim_output.txt"), "w", encoding="utf-8").write("\n".join(L)); print("\n".join(L[-6:]))
