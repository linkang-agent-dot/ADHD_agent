r"""挖孔逐关精确停留点：ods_user_activity activity_type='19' 每挖一格一条，attribute1 带 levelId / stageComplete。
gpayer = W4 窗口内全游戏有付费（10-08 用户：成就礼包转化分母限定付费过的玩家）。每人：cur = 挖过的最高主线关（正 levelId）；clr = 已通关的最高主线关。停在 cur 关（已通 cur-1 关）。
跑法：在 C:\ADHD_agent\skills\x3-festival-monitor 下 `python <本文件> <输出目录>`。"""
import sys, json
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
ids = ["13701","13702","13703","13704","13705","2108501"] + [str(i) for i in range(208501,208508)] + [str(i) for i in range(208511,208526)] + ["208531","208532","208533","208561","208562"]
L = ",".join(f"'{i}'" for i in ids)
S, E = "2026-09-28 08:00:00", "2026-10-05 08:00:00"
gpay = f"""SELECT DISTINCT o.user_id FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-09-27' AND '2026-10-06'
  AND o.created_at >= TIMESTAMP '{S}' AND o.created_at < TIMESTAMP '{E}' {m.SERVER_FILTER}"""
pay = f"""SELECT o.user_id, sum(o.pay_price) usd FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-09-27' AND '2026-10-06'
  AND o.created_at >= TIMESTAMP '{S}' AND o.created_at < TIMESTAMP '{E}' AND o.iap_id IN ({L}) {m.SERVER_FILTER} GROUP BY 1"""
lv = "TRY_CAST(json_extract_scalar(a.attribute1,'$.levelId') AS INTEGER)"
dig = f"""SELECT a.user_id, max(CASE WHEN {lv}>0 THEN {lv} END) cur,
  max(CASE WHEN {lv}>0 AND json_extract_scalar(a.attribute1,'$.stageComplete')='true' THEN {lv} END) clr, count(*) digs
  FROM v1090.ods_user_activity a WHERE a.partition_date BETWEEN '2026-09-27' AND '2026-10-06' AND a.activity_type='19'
  AND a.created_at >= TIMESTAMP '{S}' AND a.created_at < TIMESTAMP '{E}' AND a.attribute1 LIKE '%"activityCfgID":108501%'
  AND a.user_id<>'2105947' {m.SERVER_FILTER.replace('o.', 'a.')} GROUP BY 1"""
q = f"""SELECT d.cur, (p.user_id IS NOT NULL) payer, (g.user_id IS NOT NULL) gpayer, count(*) u, approx_percentile(coalesce(p.usd,0),0.5) usd_p50, round(sum(coalesce(p.usd,0)),2) usd,
  sum(CASE WHEN d.clr=d.cur THEN 1 ELSE 0 END) cur_cleared FROM ({dig}) d LEFT JOIN ({pay}) p ON d.user_id=p.user_id LEFT JOIN ({gpay}) g ON d.user_id=g.user_id WHERE d.cur IS NOT NULL GROUP BY 1,2,3 ORDER BY 1,2,3"""
rows = m.query(q, limit=5000) if "limit" in m.query.__code__.co_varnames else m.query(q)
json.dump(rows, open(sys.argv[1] + "/level_exact.json", "w", encoding="utf-8"), ensure_ascii=False, default=str, indent=1)
print(len(rows), sum(r["u"] for r in rows))
