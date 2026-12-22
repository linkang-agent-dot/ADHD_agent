"""L2 档位回验（12-10）：puzzle 深坑 vs 福箱，各单价档的买家数 / 大R买家数 / 收入 → l2_ladder_output.txt
大R = 节日全窗口周均全游戏付费 ≥ $500（同 deep_hit / daily_ticket）"""
import json, os, collections
from fetch import FESTS, q, inl, HERE, AN, HW, BF
from port_check import MAP
G = {"周年": AN, "万圣": HW, "黑五": BF}; L = []
xr = json.load(open(os.path.join(HERE, "raw.json"), encoding="utf-8"))
for fn, forms in (("周年", ["挖孔", "节日皮肤GACHA", "普通大富翁"]), ("万圣", ["猜酒杯", "节日皮肤GACHA", "弹珠GACHA"]), ("黑五", ["挖孔", "老虎机", "钓鱼", "节日皮肤GACHA"])):
    F = FESTS[fn]; st, nd = F["start"], F["days"]; tot = collections.Counter()
    for r in xr[fn]["orders"]: tot[r["uid"]] += float(r["a"])
    big = {u for u, t in tot.items() if t / nd * 7 >= 500}
    for f in forms:
        iaps = [p for p, md in G[fn]["pack_module"].items() if md in MAP[f][fn]]
        if not iaps: L.append(f"{fn} {f}：pack_module 里没匹配到"); continue
        rows = q(f"""SELECT user_id uid, iap_id, pay_price p, count(*) n FROM v1090.ods_user_order
            WHERE pay_status=1 AND actual_charge>0 AND iap_id IN ({inl(iaps)}) AND TRY_CAST(server_id AS INTEGER) IN ({F['sv']})
            AND partition_date BETWEEN date_format(TIMESTAMP '{st}' - INTERVAL '1' DAY,'%Y-%m-%d') AND date_format(TIMESTAMP '{st}' + INTERVAL '{nd+1}' DAY,'%Y-%m-%d')
            AND created_at >= TIMESTAMP '{st}' AND created_at < TIMESTAMP '{st}' + INTERVAL '{nd}' DAY GROUP BY 1,2,3""", 200000)
        by = collections.defaultdict(lambda: [set(), set(), 0.0, 0])
        for r in rows:
            p = round(float(r["p"]), 2); b = by[p]; b[0].add(r["uid"]); b[2] += p * int(r["n"]); b[3] += int(r["n"])
            if r["uid"] in big: b[1].add(r["uid"])
        allbig = len({r["uid"] for r in rows if r["uid"] in big}); R = sum(b[2] for b in by.values())
        L.append(f"{fn} {f}（{len(iaps)} 个 iap，大R买家 {allbig}）：" + " · ".join(f"${p:g} 买家{len(b[0])}/大R{len(b[1])}({len(b[1])/max(1,allbig):.0%}) 收入{b[2]/R:.0%}" for p, b in sorted(by.items())))
open(os.path.join(HERE, "l2_ladder_output.txt"), "w", encoding="utf-8").write("\n".join(L)); print("\n".join(L))
