"""老虎机三个驱动回验（12-10，用户假设：理解玩法 / 折扣券 / 皮肤累计奖励 vs 榜）→ slot_drivers_output.txt
配置（origin/dev_festival）：累计消耗币 25/125/250/500/1000/2000/3000/4000/5000 档，3000 币送皮肤「星夜女巫·星璃」，5000 币送「星夜私语·星璃」；
跨服积分榜 RankID 103791，前 20 送「赫卡忒」皮肤，上榜门槛 2500；连锁包 3791101-105/111 挂折扣券（Allowance 105-109），福箱连锁不挂。"""
import json, os, collections
from fetch import q, FESTS, HERE, BF, inl
F = FESTS["黑五"]; st = F["start"]; L = []
xr = json.load(open(os.path.join(HERE, "raw.json"), encoding="utf-8")); tot = collections.Counter(); nd = xr["黑五"]["meta"]["days"]
for r in xr["黑五"]["orders"]: tot[r["uid"]] += float(r["a"])
tier = lambda u: "大R" if tot[u] / nd * 7 >= 500 else "中R" if tot[u] / nd * 7 >= 100 else "小R" if tot[u] > 0 else "免费"
agg = q(f"""SELECT uid, array_join(array_agg(concat(cast(d AS varchar),':',cast(s AS varchar))), ',') s FROM (
 SELECT user_id uid, CAST(floor(date_diff('second', TIMESTAMP '{st}', created_at)/86400.0) AS INTEGER) d, sum(CAST(change_count AS BIGINT)) s
 FROM v1090.ods_user_asset WHERE asset_id='Item_3791001' AND change_type='2' AND partition_date BETWEEN '2026-11-29' AND '2026-12-07'
 AND TRY_CAST(server_id AS INTEGER) IN ({F['sv']}) GROUP BY 1,2) t GROUP BY 1""", 49000)
cons = {a["uid"]: {int(x.split(":")[0]): int(x.split(":")[1]) for x in a["s"].split(",")} for a in agg}
T = {u: sum(d.values()) for u, d in cons.items()}
# ① 皮肤累计档：到达人数、停在门槛附近的比例（越过门槛后 ≤10% 就不再转）
L.append("== ① 皮肤累计奖励（3000 / 5000 币）vs 榜（门槛 2500）")
for t in ("大R", "中R", "小R", "免费"):
    us = [T[u] for u in T if tier(u) == t]
    L.append(f"  {t}：转动 {len(us)} 人 · ≥2500 {sum(x>=2500 for x in us)} · ≥3000 {sum(x>=3000 for x in us)} · ≥5000 {sum(x>=5000 for x in us)} · 累计中位 {sorted(us)[len(us)//2] if us else 0}")
for th in (3000, 5000):
    hit = [u for u in T if T[u] >= th]
    near = [u for u in hit if T[u] < th * 1.1]
    L.append(f"  到达 {th} 的 {len(hit)} 人里，停在 [{th}, {int(th*1.1)}) 的有 {len(near)} 人（{len(near)/max(1,len(hit)):.0%}）")
bins = collections.Counter((x // 250) * 250 for x in T.values() if 1500 <= x < 6500)
L.append("  累计消耗分布（每 250 一档，1500–6500）：" + " · ".join(f"{k}:{bins[k]}" for k in range(1500, 6500, 250)))
# 越过 3000 / 5000 当天前后的日均消耗
for th in (3000, 5000):
    pre, post = [], []
    for u, dd in cons.items():
        if T[u] < th: continue
        c = 0; cross = None
        for d in sorted(dd):
            c += dd[d]
            if c >= th: cross = d; break
        before = [dd[d] for d in sorted(dd) if d < cross]; after = [dd[d] for d in sorted(dd) if d > cross]
        pre.append(sum(before) / max(1, len(before))); post.append((sum(after) / len(after)) if after else 0)
    L.append(f"  越过 {th}：之前日均 {sum(pre)/len(pre):.0f} 币 → 之后日均 {sum(post)/len(post):.0f} 币（之后完全不转的 {sum(p==0 for p in post)/len(post):.0%}）")
# ② 折扣券：同一 iap 低于标价的订单
iaps = [p for p, md in BF["pack_module"].items() if md in ("星璃老虎机·连锁", "星璃老虎机·锚点")]
od = q(f"""SELECT iap_id, round(pay_price,2) p, CAST(floor(date_diff('second', TIMESTAMP '{st}', created_at)/86400.0) AS INTEGER) d, user_id uid, count(*) n
 FROM v1090.ods_user_order WHERE pay_status=1 AND actual_charge>0 AND iap_id IN ({inl(iaps)}) AND TRY_CAST(server_id AS INTEGER) IN ({F['sv']})
 AND partition_date BETWEEN '2026-11-29' AND '2026-12-08' GROUP BY 1,2,3,4""", 49000)
lp = collections.defaultdict(float)
for r in od: lp[r["iap_id"]] = max(lp[r["iap_id"]], float(r["p"]))
byd = collections.defaultdict(lambda: [0.0, 0.0]); byt = collections.defaultdict(lambda: [0.0, 0.0])
for r in od:
    a = float(r["p"]) * int(r["n"]); disc = float(r["p"]) < lp[r["iap_id"]] - 0.01
    byd[int(r["d"]) - 17][disc] += a; byt[tier(r["uid"])][disc] += a
R = sum(sum(v) for v in byd.values())
L.append(f"== ② 折扣券：老虎机收入 ${R:.0f}，用券（低于标价）占 {sum(v[1] for v in byd.values())/R:.0%}")
L.append("  逐日用券占比：" + " · ".join(f"D{d+1} ${sum(v):.0f}/{v[1]/max(1,sum(v)):.0%}" for d, v in sorted(byd.items()) if 0 <= d < 7))
L.append("  分档用券占比：" + " · ".join(f"{t} {v[1]/max(1,sum(v)):.0%}" for t, v in byt.items()))
# ③ 理解玩法：按入场日分组，看各组第 1 个转动日的消耗、第 3 个转动日相对第 1 个的增幅（只看大R + 中R）
L.append("== ③ 理解玩法（按首次转动日分组，大R+中R，转 ≥3 天）")
grp = collections.defaultdict(list)
for u, dd in cons.items():
    if tier(u) not in ("大R", "中R") or len(dd) < 3: continue
    ds = sorted(dd); grp[min(ds[0] - 17, 4)].append([dd[d] for d in ds[:3]])
for g, xs in sorted(grp.items()):
    m = [sum(x[i] for x in xs) / len(xs) for i in range(3)]
    L.append(f"  第 {g+1}{'+' if g==4 else ''} 天入场：{len(xs)} 人 · 第1/2/3个转动日耗币 {m[0]:.0f} / {m[1]:.0f} / {m[2]:.0f}（第3日 ÷ 第1日 = {m[2]/max(1,m[0]):.2f}）")
open(os.path.join(HERE, "slot_drivers_output.txt"), "w", encoding="utf-8").write("\n".join(L)); print("\n".join(L))
# ④ 到达皮肤档的人贡献了多少老虎机收入；他们的付费按天分布
rev_u = collections.Counter(); rev_ud = collections.defaultdict(collections.Counter)
for r in od: rev_u[r["uid"]] += float(r["p"]) * int(r["n"]); rev_ud[r["uid"]][int(r["d"]) - 17] += float(r["p"]) * int(r["n"])
for lo, hi, nm in ((5000, 10**9, "≥5000"), (3000, 5000, "3000–5000"), (0, 3000, "<3000")):
    us = [u for u in rev_u if lo <= T.get(u, 0) < hi]
    L.append(f"== ④ 累计消耗 {nm}：付费 {len(us)} 人 · 占老虎机收入 {sum(rev_u[u] for u in us)/R:.0%} · 逐日收入 " + " / ".join(f"D{d+1} ${sum(rev_ud[u][d] for u in us):.0f}" for d in range(7)))
open(os.path.join(HERE, "slot_drivers_output.txt"), "w", encoding="utf-8").write("\n".join(L)); print("\n".join(L[-3:]))
