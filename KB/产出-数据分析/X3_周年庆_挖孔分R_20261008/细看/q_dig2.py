r"""挖孔细看取数 2：铲子来源按 reason_sub_id × 是否挖孔付费玩家；人均铲子；付费者 vs 免费者最远关卡由 dig_level_funnel 另给。"""
import sys, json
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
ids = ["13701","13702","13703","13704","13705","2108501"] + [str(i) for i in range(208501,208508)] + [str(i) for i in range(208511,208526)] + ["208531","208532","208533","208561","208562"]
L = ",".join(f"'{i}'" for i in ids)
S, E = "2026-09-28 08:00:00", "2026-10-05 08:00:00"
pay = f"""SELECT DISTINCT o.user_id FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-09-27' AND '2026-10-06'
  AND o.created_at >= TIMESTAMP '{S}' AND o.created_at < TIMESTAMP '{E}' AND o.iap_id IN ({L}) {m.SERVER_FILTER}"""
AW = (f"a.partition_date BETWEEN '2026-09-27' AND '2026-10-06' AND a.created_at >= TIMESTAMP '{S}' AND a.created_at < TIMESTAMP '{E}' "
      f"AND a.asset_id='Item_8501001' AND a.user_id<>'2105947' {m.SERVER_FILTER.replace('o.', 'a.')}")
Q = {}
Q["src"] = f"""SELECT a.change_type, a.reason_id, a.reason_sub_id, (p.user_id IS NOT NULL) payer, count(distinct a.user_id) u, sum(a.change_count) n
  FROM v1090.ods_user_asset a LEFT JOIN ({pay}) p ON a.user_id=p.user_id WHERE {AW} GROUP BY 1,2,3,4 ORDER BY 6 DESC"""
Q["per_user"] = f"""SELECT payer, count(*) u, approx_percentile(got,0.5) got_p50, avg(got) got_avg, approx_percentile(used,0.5) used_p50, avg(used) used_avg,
  approx_percentile(used,0.9) used_p90 FROM (SELECT a.user_id, (max(p.user_id) IS NOT NULL) payer,
  sum(CASE WHEN a.change_type='1' THEN a.change_count ELSE 0 END) got, sum(CASE WHEN a.change_type='2' THEN a.change_count ELSE 0 END) used
  FROM v1090.ods_user_asset a LEFT JOIN ({pay}) p ON a.user_id=p.user_id WHERE {AW} GROUP BY 1) GROUP BY 1"""
out = {}
for k, q in Q.items():
    try: out[k] = m.query(q); print(k, len(out[k]))
    except Exception as e: out[k] = str(e); print(k, "ERR", str(e)[:300])
json.dump(out, open(sys.argv[1] + "/q_dig2.json", "w", encoding="utf-8"), ensure_ascii=False, default=str, indent=1)
