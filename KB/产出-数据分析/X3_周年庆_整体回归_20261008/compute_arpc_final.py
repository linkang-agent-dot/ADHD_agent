"""最终核对标准（用户 10-08 定）：本次节日期 ARPC vs 上次节日期 ARPC。
ARPC = 每周流水 ÷ 每周去重付费人数，按各自 D0 开场时刻每 7 天切，节日周对齐；节日期 ARPC = 各节日周 ARPC 平均。
主口径 = 第一批 96 服；稳健性 = 两次节日清单交集服。拆 节日 / 非节日。写 gt.json 的 arpc_final。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
inl = lambda a: ",".join(f"'{x}'" for x in a)
FESTS = {"马戏": ("2026-07-31 08:00:00", 2, list(gt["circus_pack_module"])), "周年": ("2026-09-04 08:00:00", 4, list(gt["pack_module"]))}
SETS = {"第一批 96 服": m._ANNIV_SERVERS.split(","), f"两节日交集服": sorted(set(m._ANNIV_SERVERS.split(",")) & set(m._CIRCUS_SERVERS.split(",")), key=int)}
res = {}
for sn, sv in SETS.items():
    SF = f"AND TRY_CAST(o.server_id AS INTEGER) IN ({','.join(sv)})"; res[sn] = {"n_servers": len(sv)}
    for fn, (d0, nw, packs) in FESTS.items():
        rows = m.query(f"""SELECT floor(date_diff('second', TIMESTAMP '{d0}', o.created_at)/604800.0) w, count(distinct o.user_id) payers, round(sum(o.pay_price),0) rev,
          round(sum(CASE WHEN o.iap_id IN ({inl(packs)}) THEN o.pay_price ELSE 0 END),0) fest
          FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN date_format(TIMESTAMP '{d0}' - INTERVAL '1' DAY,'%Y-%m-%d') AND date_format(TIMESTAMP '{d0}' + INTERVAL '{7*nw+1}' DAY,'%Y-%m-%d')
          AND o.created_at >= TIMESTAMP '{d0}' AND o.created_at < TIMESTAMP '{d0}' + INTERVAL '{7*nw}' DAY {SF} GROUP BY 1 ORDER BY 1""")
        wk = [{"w": int(float(r["w"])) + 1, "payers": r["payers"], "arpc": r["rev"] / r["payers"], "fest": r["fest"] / r["payers"], "nonfest": (r["rev"] - r["fest"]) / r["payers"]} for r in rows]
        avg = lambda k: sum(x[k] for x in wk) / len(wk)
        res[sn][fn] = {"weeks": wk, "arpc": avg("arpc"), "fest": avg("fest"), "nonfest": avg("nonfest")}
    c, a = res[sn]["马戏"], res[sn]["周年"]
    res[sn]["lift"] = {"arpc": a["arpc"] / c["arpc"] - 1, "fest": a["fest"] / c["fest"] - 1, "nonfest": a["nonfest"] / c["nonfest"] - 1,
                       "w1": a["weeks"][0]["arpc"] / c["weeks"][0]["arpc"] - 1, "w2": a["weeks"][1]["arpc"] / c["weeks"][1]["arpc"] - 1}
gt["arpc_final"] = res
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
for sn, v in res.items():
    print(f"== {sn}（{v['n_servers']} 服）")
    for fn in FESTS:
        f = v[fn]; print(f"  {fn}: 节日期 ARPC ${f['arpc']:.1f}（节日 ${f['fest']:.1f} + 非节日 ${f['nonfest']:.1f}）| 各周 " + " / ".join(f"W{x['w']} ${x['arpc']:.1f}" for x in f["weeks"]))
    L = v["lift"]; print(f"  周年 vs 马戏：ARPC {L['arpc']*100:+.1f}% | 节日部分 {L['fest']*100:+.0f}% | 非节日 {L['nonfest']*100:+.1f}% | W1 {L['w1']*100:+.1f}% W2 {L['w2']*100:+.1f}%")
