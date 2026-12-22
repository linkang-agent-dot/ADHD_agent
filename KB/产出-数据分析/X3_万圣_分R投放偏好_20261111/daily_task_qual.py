"""对照：103908 窗口（10-19 08:00~11-07 08:00，19 天）内各 R 全游戏付费天数 / >=$4.99 天数 / 节日包付费天数 → daily_task_qual.json"""
import sys, json, os, io
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_halloween_daily as m
HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, "..", "X3_万圣_整体回归_20261109", "line_r.json"), encoding="utf-8"))["packs"]["全部节日包"]
inl = ",".join("'%s'" % x for x in P)
D = "date(o.created_at - INTERVAL '8' HOUR)"
per = f"""SELECT o.user_id uid, max({m.RCLASS}) rb, count(distinct {D}) d_all, count(distinct CASE WHEN o.pay_price>=4.99 THEN {D} END) d_q,
  count(distinct CASE WHEN o.iap_id IN ({inl}) THEN {D} END) d_f, count(distinct CASE WHEN o.iap_id NOT IN ({inl}) THEN {D} END) d_nf,
  sum(o.pay_price) s, sum(CASE WHEN o.iap_id IN ({inl}) THEN o.pay_price ELSE 0 END) sf
FROM v1090.ods_user_order o LEFT JOIN {m.rl_join('2026-10-15')} rl ON o.user_id=rl.user_id LEFT JOIN {m.ltv_join('2026-10-15')} lt ON o.user_id=lt.user_id
WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-10-18' AND '2026-11-08'
AND o.created_at >= TIMESTAMP '2026-10-19 08:00:00' AND o.created_at < TIMESTAMP '2026-11-07 08:00:00' {m.SERVER_FILTER} GROUP BY 1"""
rows = m.query(f"""SELECT rb, count(*) payers, count_if(d_q>0) q_users, sum(d_q) q_days, approx_percentile(d_all,0.5) all50, round(avg(d_all),1) all_avg,
  approx_percentile(d_q,0.5) q50, count_if(d_f>0) f_users, round(avg(CASE WHEN d_f>0 THEN d_f END),1) f_avg, approx_percentile(CASE WHEN d_f>0 THEN d_f END,0.5) f50,
  round(avg(d_nf),1) nf_avg, count_if(d_f=0) nofest, round(sum(s),0) rev, round(sum(sf),0) frev,
  count_if(d_all>d_f AND d_f>0) more_days_than_fest, round(avg(CASE WHEN d_f>0 THEN d_all-d_f END),1) gap_avg
FROM ({per}) t GROUP BY 1""", 50)
json.dump(rows, open(os.path.join(HERE, "daily_task_qual.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
for r in sorted(rows, key=lambda r: str(r["rb"])): print(r)
