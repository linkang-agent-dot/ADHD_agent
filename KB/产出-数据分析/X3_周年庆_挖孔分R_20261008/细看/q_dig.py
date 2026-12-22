r"""挖孔细看取数：SKU 级 / 逐日 / 直售连锁复购 / 买家花费分布 / 铲子来源去向。
跑法：在 C:\ADHD_agent\skills\x3-festival-monitor 下 `python <本文件> <输出目录>`。窗口 W4 09-28 08:00 → 10-05 08:00 北京，96 服，剔除 2105947。"""
import sys, json
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
def L(a): return ",".join(f"'{i}'" for i in a)
parts = {"BP": ["208561", "208562"], "直售连锁": [str(i) for i in range(208501, 208508)], "成就礼包": [str(i) for i in range(208511, 208526)],
         "储蓄罐": ["208531", "208532", "208533"], "锚点+宝箱": ["13701", "13702", "13703", "13704", "13705", "2108501"]}
ids = sum(parts.values(), [])
part = "CASE " + " ".join(f"WHEN o.iap_id IN ({L(v)}) THEN '{k}'" for k, v in parts.items()) + " END"
S, E = "2026-09-28 08:00:00", "2026-10-05 08:00:00"
W = (f"o.pay_status=1 AND o.actual_charge>0 AND o.user_id<>'2105947' AND o.partition_date BETWEEN '2026-09-27' AND '2026-10-06' "
     f"AND o.created_at >= TIMESTAMP '{S}' AND o.created_at < TIMESTAMP '{E}' {m.SERVER_FILTER}")
day = "date_format(o.created_at - INTERVAL '8' HOUR, '%m-%d')"
Q = {}
Q["sku"] = f"""SELECT o.iap_id, {part} part, count(*) orders, count(distinct o.user_id) buyers, round(sum({m.REV_EXPR}),2) rev,
  round(min(o.pay_price),2) price FROM v1090.ods_user_order o WHERE {W} AND o.iap_id IN ({L(ids)}) GROUP BY 1,2 ORDER BY 1"""
Q["daily"] = f"""WITH d AS (SELECT o.user_id, {day} d, {part} part, {m.REV_EXPR} r FROM v1090.ods_user_order o WHERE {W} AND o.iap_id IN ({L(ids)})),
  f AS (SELECT user_id, min(d) fd FROM d GROUP BY 1)
  SELECT d.d, d.part, count(distinct d.user_id) u, round(sum(r),2) rev, count(distinct CASE WHEN f.fd=d.d THEN d.user_id END) new_u
  FROM d JOIN f ON d.user_id=f.user_id GROUP BY ROLLUP(d.d, d.part) ORDER BY 1,2"""
Q["daily_all"] = f"""SELECT {day} d, count(distinct o.user_id) payers, round(sum({m.REV_EXPR}),2) rev FROM v1090.ods_user_order o WHERE {W} GROUP BY 1 ORDER BY 1"""
Q["chain_days"] = f"""SELECT nd, count(*) u, round(sum(rev),2) rev FROM (SELECT o.user_id, count(distinct {day}) nd, sum({m.REV_EXPR}) rev
  FROM v1090.ods_user_order o WHERE {W} AND o.iap_id IN ({L(parts['直售连锁'])}) GROUP BY 1) GROUP BY 1 ORDER BY 1"""
Q["chain_depth"] = f"""SELECT {day} d, o.iap_id, count(distinct o.user_id) u FROM v1090.ods_user_order o WHERE {W} AND o.iap_id IN ({L(parts['直售连锁'])}) GROUP BY 1,2 ORDER BY 1,2"""
Q["spend_dist"] = f"""SELECT CASE WHEN s<5 THEN 'a<5' WHEN s<10 THEN 'b5-10' WHEN s<20 THEN 'c10-20' WHEN s<50 THEN 'd20-50' WHEN s<100 THEN 'e50-100'
  WHEN s<200 THEN 'f100-200' ELSE 'g200+' END b, count(*) u, round(sum(s),2) rev, round(avg(np),1) avg_parts FROM
  (SELECT o.user_id, sum({m.REV_EXPR}) s, count(distinct {part}) np FROM v1090.ods_user_order o WHERE {W} AND o.iap_id IN ({L(ids)}) GROUP BY 1) GROUP BY 1 ORDER BY 1"""
Q["first_part"] = f"""SELECT part, count(*) u FROM (SELECT o.user_id, min_by({part}, o.created_at) part FROM v1090.ods_user_order o WHERE {W} AND o.iap_id IN ({L(ids)}) GROUP BY 1) GROUP BY 1"""
AW = (f"a.partition_date BETWEEN '2026-09-27' AND '2026-10-06' AND a.created_at >= TIMESTAMP '{S}' AND a.created_at < TIMESTAMP '{E}' "
      f"AND a.asset_id='Item_8501001' AND a.user_id<>'2105947' {m.SERVER_FILTER.replace('o.', 'a.')}")
Q["shovel_reason"] = f"""SELECT a.change_type, a.reason_id, count(distinct a.user_id) u, sum(a.change_count) n FROM v1090.ods_user_asset a WHERE {AW}
  GROUP BY 1,2 ORDER BY 4 DESC"""
out = {}
for k, q in Q.items():
    try:
        out[k] = m.query(q); print(k, len(out[k]))
    except Exception as e:
        out[k] = str(e); print(k, "ERR", str(e)[:300])
json.dump(out, open(sys.argv[1] + "/q_dig.json", "w", encoding="utf-8"), ensure_ascii=False, default=str, indent=1)
