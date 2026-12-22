r"""紫夜迷航纪念卡 180092 在挖孔里的转化：每人拿卡张数（按来源）/ 是否用掉 / 是否挖孔付费。
跑法：在 C:\ADHD_agent\skills\x3-festival-monitor 下 `python <本文件> <输出目录>`。"""
import sys, json
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
ids = ["13701","13702","13703","13704","13705","2108501"] + [str(i) for i in range(208501,208508)] + [str(i) for i in range(208511,208526)] + ["208531","208532","208533","208561","208562"]
L = ",".join(f"'{i}'" for i in ids)
S, E = "2026-09-28 08:00:00", "2026-10-12 00:00:00"   # 卡的获得/使用放宽到节后一周（结算邮件/延后使用）
pay = f"""SELECT o.user_id, sum(o.pay_price) usd FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-09-27' AND '2026-10-06'
  AND o.created_at >= TIMESTAMP '2026-09-28 08:00:00' AND o.created_at < TIMESTAMP '2026-10-05 08:00:00' AND o.iap_id IN ({L}) {m.SERVER_FILTER} GROUP BY 1"""
AW = (f"a.partition_date BETWEEN '2026-09-27' AND '2026-10-12' AND a.created_at >= TIMESTAMP '{S}' AND a.created_at < TIMESTAMP '{E}' "
      f"AND a.asset_id='Item_180092' AND a.user_id<>'2105947' {m.SERVER_FILTER.replace('o.', 'a.')}")
Q = {}
Q["reason"] = f"""SELECT a.change_type, a.reason_id, a.reason_sub_id, count(distinct a.user_id) u, sum(a.change_count) n FROM v1090.ods_user_asset a WHERE {AW} GROUP BY 1,2,3 ORDER BY 5 DESC"""
Q["per_user"] = f"""SELECT CASE WHEN got>=62 THEN '62' WHEN got>=42 THEN '42-61' WHEN got>=22 THEN '22-41' WHEN got>=10 THEN '10-21' WHEN got>=4 THEN '4-9' ELSE '1-3' END b,
  (usd IS NOT NULL) payer, count(*) u, sum(CASE WHEN used>0 THEN 1 ELSE 0 END) used_u, round(avg(got),1) got_avg, round(sum(coalesce(usd,0)),0) usd
  FROM (SELECT a.user_id, sum(CASE WHEN a.change_type='1' THEN a.change_count ELSE 0 END) got, sum(CASE WHEN a.change_type='2' THEN a.change_count ELSE 0 END) used, max(p.usd) usd
  FROM v1090.ods_user_asset a LEFT JOIN ({pay}) p ON a.user_id=p.user_id WHERE {AW} GROUP BY 1) GROUP BY 1,2 ORDER BY 1,2"""
out = {}
for k, q in Q.items():
    try: out[k] = m.query(q); print(k, len(out[k]))
    except Exception as e: out[k] = str(e); print(k, "ERR", str(e)[:300])
json.dump(out, open(sys.argv[1] + "/q_card.json", "w", encoding="utf-8"), ensure_ascii=False, default=str, indent=1)
