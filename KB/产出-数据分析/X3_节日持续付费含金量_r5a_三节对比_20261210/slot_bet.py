"""老虎机押注倍率回验（12-10）：每条消耗记录 = 一次转动，消耗数 = 倍率（1/5/10）。
看大R / 中R 在第 k 个转动日的平均倍率、转动次数、币消耗 → 验证「越付越多」是不是靠玩家自己加倍率。→ slot_bet_output.txt"""
import json, os, collections
from fetch import q, FESTS, HERE
F = FESTS["黑五"]; st = F["start"]
agg = q(f"""SELECT uid, array_join(array_agg(concat(cast(d AS varchar),':',cast(c AS varchar),':',cast(n AS varchar))), ',') s FROM (
 SELECT user_id uid, CAST(floor(date_diff('second', TIMESTAMP '{st}', created_at)/86400.0) AS INTEGER) d, CAST(change_count AS BIGINT) c, count(*) n
 FROM v1090.ods_user_asset WHERE asset_id='Item_3791001' AND change_type='2' AND partition_date BETWEEN '2026-11-29' AND '2026-12-07'
 AND TRY_CAST(server_id AS INTEGER) IN ({F['sv']}) GROUP BY 1,2,3) t GROUP BY 1""", 49000)
rows = [dict(uid=a["uid"], d=x.split(":")[0], c=x.split(":")[1], n=x.split(":")[2]) for a in agg for x in a["s"].split(",")]
xr = json.load(open(os.path.join(HERE, "raw.json"), encoding="utf-8")); tot = collections.Counter(); nd = xr["黑五"]["meta"]["days"]
for r in xr["黑五"]["orders"]: tot[r["uid"]] += float(r["a"])
tier = lambda u: "大R" if tot[u] / nd * 7 >= 500 else "中R" if tot[u] / nd * 7 >= 100 else "小R" if tot[u] > 0 else "免费"
ud = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
mult = collections.Counter()
for r in rows:
    c, n = int(r["c"]), int(r["n"]); ud[r["uid"]][int(r["d"])][0] += n; ud[r["uid"]][int(r["d"])][1] += c * n; mult[c] += n
L = [f"玩家 {len(agg)}（每人一行，<49000 未截断）；单次消耗分布（=倍率）：" + ", ".join(f"{k}币×{v}" for k, v in sorted(mult.items()))]
for t in ("大R", "中R", "小R", "免费"):
    us = {u: dd for u, dd in ud.items() if tier(u) == t}; ks = collections.defaultdict(lambda: [0, 0, 0])
    for dd in us.values():
        if len(dd) < 3: continue
        for k, d in enumerate(sorted(dd), 1):
            a = ks[min(k, 5)]; a[0] += dd[d][0]; a[1] += dd[d][1]; a[2] += 1
    L.append(f"{t}：转动玩家 {len(us)} · 转动≥3天 {sum(len(d)>=3 for d in us.values())} 人 · 第 k 个转动日：" + " / ".join(f"k{k}{'+' if k==5 else ''} 转{a[0]/a[2]:.0f}次·耗{a[1]/a[2]:.0f}币·均倍率{a[1]/a[0]:.1f}" for k, a in sorted(ks.items())))
open(os.path.join(HERE, "slot_bet_output.txt"), "w", encoding="utf-8").write("\n".join(L)); print("\n".join(L))
