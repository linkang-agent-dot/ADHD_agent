"""🔒 最终核对标准（周年 10-08 用户定，万圣沿用）：本次节日期 ARPC vs 上次节日（周年）ARPC。
ARPC = 每周流水 ÷ 每周去重付费人数；各自开场时刻起每 7 天切（万圣 10-16 15:46 放行，周年 09-04 08:00）；节日期 ARPC = 各节日周平均。
万圣 3 个整周（到 11-06 15:46，末尾 16h 不成周、不计）；周年 4 周。另报「前 3 周对齐」稳健性。
服段：主 = 各自第一批（万圣 102 服清单 / 周年 96 服）；稳健性 = 两清单交集服。拆 节日 / 非节日 / 海妖。写 gt.json 的 arpc_final。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_halloween_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
AN = json.load(open(os.path.join(OUT, "..", "X3_周年庆_整体回归_20261008", "gt.json"), encoding="utf-8"))
inl = lambda a: ",".join(f"'{x}'" for x in a)
HW_S = m._HW_SERVERS_102.split(","); AN_S = m._ANNIV_SERVERS.split(",")
FESTS = {"周年": ("2026-09-04 08:00:00", 4, list(AN["pack_module"]), AN_S), "万圣": (m.LAUNCH_TS, 3, list(gt["pack_module"]), HW_S)}
common = sorted(set(HW_S) & set(AN_S), key=int)
res = {"common_servers": common}
for sn in ("第一批", "交集服"):
    res[sn] = {}
    for fn, (d0, nw, packs, sv) in FESTS.items():
        use = sv if sn == "第一批" else common
        SF = f"AND TRY_CAST(o.server_id AS INTEGER) IN ({','.join(use)})"
        rows = m.query(f"""SELECT floor(date_diff('second', TIMESTAMP '{d0}', o.created_at)/604800.0) w, count(distinct o.user_id) payers, round(sum(o.pay_price),0) rev,
          round(sum(CASE WHEN o.iap_id IN ({inl(packs)}) THEN o.pay_price ELSE 0 END),0) fest,
          round(sum(CASE WHEN o.iap_id NOT IN ({inl(packs)}) AND d.iap_type='海妖' THEN o.pay_price ELSE 0 END),0) siren,
          count(distinct CASE WHEN o.iap_id IN ({inl(packs)}) THEN o.user_id END) fpayers
          FROM v1090.ods_user_order o LEFT JOIN v1090.dim_iap d ON o.iap_id=d.iap_id
          WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN date_format(TIMESTAMP '{d0}' - INTERVAL '1' DAY,'%Y-%m-%d') AND date_format(TIMESTAMP '{d0}' + INTERVAL '{7*nw+1}' DAY,'%Y-%m-%d')
          AND o.created_at >= TIMESTAMP '{d0}' AND o.created_at < TIMESTAMP '{d0}' + INTERVAL '{7*nw}' DAY {SF} GROUP BY 1 ORDER BY 1""")
        wk = [{"w": int(float(r["w"])) + 1, "payers": r["payers"], "rev": r["rev"], "fpayers": r["fpayers"], "arpc": r["rev"] / r["payers"], "fest": r["fest"] / r["payers"],
               "siren": r["siren"] / r["payers"], "nonfest": (r["rev"] - r["fest"]) / r["payers"]} for r in rows]
        avg = lambda k, n=None: sum(x[k] for x in wk[:n]) / len(wk[:n])
        res[sn][fn] = {"n_servers": len(use), "weeks": wk, "arpc": avg("arpc"), "fest": avg("fest"), "nonfest": avg("nonfest"), "siren": avg("siren"),
                       "arpc3": avg("arpc", 3), "fest3": avg("fest", 3), "nonfest3": avg("nonfest", 3), "payers": avg("payers")}
    a, h = res[sn]["周年"], res[sn]["万圣"]
    res[sn]["lift"] = {"arpc": h["arpc"] / a["arpc"] - 1, "fest": h["fest"] / a["fest"] - 1, "nonfest": h["nonfest"] / a["nonfest"] - 1,
                       "arpc_3w": h["arpc"] / a["arpc3"] - 1, "fest_3w": h["fest"] / a["fest3"] - 1,
                       **{f"w{i+1}": h["weeks"][i]["arpc"] / a["weeks"][i]["arpc"] - 1 for i in range(3)}}
gt["arpc_final"] = res
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
for sn in ("第一批", "交集服"):
    v = res[sn]; print("==", sn)
    for fn in FESTS:
        f = v[fn]; print(f"  {fn}（{f['n_servers']}服）ARPC ${f['arpc']:.1f} = 节日 ${f['fest']:.1f} + 非节日 ${f['nonfest']:.1f}（海妖 ${f['siren']:.1f}）| 周付费人数 {f['payers']:.0f} | " +
                         " / ".join(f"W{x['w']} ${x['arpc']:.1f}(节{x['fest']:.1f})" for x in f["weeks"]))
    print("  lift", {k: f"{x*100:+.1f}%" for k, x in v["lift"].items()})
