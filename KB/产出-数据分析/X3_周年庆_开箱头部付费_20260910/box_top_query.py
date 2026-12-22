# -*- coding: utf-8 -*-
"""开箱线(福箱)头部付费分析：每人花费 -> Top20/冲榜占比/ARPPU/分布。三期同 D0-D6 对打。"""
import sys, json, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
from _datain_api import execute_sql
import x3_anniversary_daily as A

REV = A.REV_EXPR
UD = A.UD

FESTS = {
  "周年庆": dict(chain=[211110,211112,211114,211116,211118], anchor=[130063,130064,130065,130066,130067], bp=[130061,130062],
             sf=A.SERVER_FILTER, d0="2026-09-04", d6="2026-09-10", asof="2026-09-10"),
  "马戏节": dict(chain=[211036,211038,211040,211042,211044], anchor=[13025,13026,13027,13028], bp=[130051,130052],
             sf=A.SERVER_FILTER_VAL, d0="2026-07-31", d6="2026-08-06", asof="2026-08-06"),
  "世界杯": dict(chain=[211002,211004,211006,211008,211010], anchor=[211012,211013,211014,211015], bp=[],
             sf="", d0="2026-06-27", d6="2026-07-03", asof="2026-07-03"),
}

def ids(l): return ",".join(f"'{x}'" for x in l) if l else "'-1'"

out = {}
for name, f in FESTS.items():
    where = f"o.pay_status=1 AND {A.utc_range_where(f['d0'], f['d6'])} {f['sf']}"
    fam = f"CASE WHEN o.iap_id IN ({ids(f['chain'])}) THEN 'chain' WHEN o.iap_id IN ({ids(f['anchor'])}) THEN 'anchor' WHEN o.iap_id IN ({ids(f['bp'])}) THEN 'bp' END"
    sql = f"""
    WITH b AS (
      SELECT o.user_id, min(o.server_id) AS sid,
             sum(CASE WHEN {fam}='chain' THEN {REV} ELSE 0 END) AS chain,
             sum(CASE WHEN {fam}='anchor' THEN {REV} ELSE 0 END) AS anchor,
             sum(CASE WHEN {fam}='bp' THEN {REV} ELSE 0 END) AS bp,
             sum({REV}) AS total, count(*) AS orders,
             sum(CASE WHEN {fam}='anchor' THEN 1 ELSE 0 END) AS anchor_orders,
             sum(CASE WHEN {fam}='chain' THEN 1 ELSE 0 END) AS chain_orders
      FROM v1090.ods_user_order o
      WHERE {where} AND o.iap_id IN ({ids(f['chain']+f['anchor']+f['bp'])})
      GROUP BY o.user_id)
    SELECT b.*, {A.RCLASS} AS rb
    FROM b LEFT JOIN {A.rl_join(f['asof'])} rl ON rl.user_id=b.user_id
           LEFT JOIN {A.ltv_join(f['asof'])} lt ON lt.user_id=b.user_id
    ORDER BY total DESC"""
    rows = execute_sql(sql.strip(), "TRINO_HF") or []
    payers_sql = f"SELECT count(distinct o.user_id) AS p, count(distinct o.server_id) AS s FROM v1090.ods_user_order o WHERE {where}"
    pr = (execute_sql(payers_sql, "TRINO_HF") or [{}])[0]
    for r in rows:
        for k in ("chain","anchor","bp","total"): r[k] = float(r[k] or 0)
    out[name] = dict(rows=rows, payers=int(pr.get("p") or 0), servers=int(pr.get("s") or 0), win=f"{f['d0']}~{f['d6']}")
    print(name, "buyers", len(rows), "payers", pr, file=sys.stderr)

json.dump(out, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False)
