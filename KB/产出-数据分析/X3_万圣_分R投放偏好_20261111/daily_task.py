"""万圣每日充值任务（ActvType39：每天买 1 个 >=$4.99 的包领一次小奖）领取情况 → daily_task.json
领取 = ods_user_activity_result，attribute1.activityCfgID in 103907/103908/103909；按玩家数领取天数（北京 08:00 日切）。
对照 = 同窗口内该玩家有 >=$4.99 订单的天数（够资格的天数）。102 服 / R 级 10-15 快照。"""
import sys, json, os, io
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_halloween_daily as m
HERE = os.path.dirname(os.path.abspath(__file__))
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sfa = m.SERVER_FILTER.replace("o.server_id", "a.server_id")
out = {}
probe = m.query("SELECT * FROM v1090.ods_user_activity_result WHERE partition_date='2026-10-20' AND json_extract_scalar(attribute1,'$.activityCfgID')='103907' LIMIT 2", 5)
print("probe", probe[:1])
out["window"] = m.query(f"""SELECT json_extract_scalar(a.attribute1,'$.activityCfgID') cfg, min(a.created_at) t0, max(a.created_at) t1, count(*) claims, count(distinct a.user_id) u, count(distinct a.server_id) srv
FROM v1090.ods_user_activity_result a WHERE a.partition_date BETWEEN '2026-10-15' AND '2026-11-09' AND json_extract_scalar(a.attribute1,'$.activityCfgID') IN ('103907','103908','103909') {sfa} GROUP BY 1""", 20)
for r in out["window"]: print(r)
claim = f"""SELECT json_extract_scalar(a.attribute1,'$.activityCfgID') cfg, a.user_id uid, count(distinct date(a.created_at - INTERVAL '8' HOUR)) cd
FROM v1090.ods_user_activity_result a WHERE a.partition_date BETWEEN '2026-10-15' AND '2026-11-09' AND json_extract_scalar(a.attribute1,'$.activityCfgID') IN ('103907','103908','103909') {sfa} GROUP BY 1,2"""
RJ = f"LEFT JOIN {m.rl_join('2026-10-15')} rl ON c.uid=rl.user_id LEFT JOIN {m.ltv_join('2026-10-15')} lt ON c.uid=lt.user_id"
out["claim_by_r"] = m.query(f"""SELECT cfg, {m.RCLASS} rb, count(*) u, sum(cd) claim_days, round(avg(cd),1) cd_avg, approx_percentile(cd,0.5) cd50, count_if(cd=1) c1, count_if(cd BETWEEN 2 AND 3) c2_3, count_if(cd BETWEEN 4 AND 7) c4_7, count_if(cd>=8) c8
FROM ({claim}) c {RJ} GROUP BY 1,2""", 100)
for r in sorted(out["claim_by_r"], key=lambda r: (r["cfg"], str(r["rb"]))): print(r)
json.dump(out, open(os.path.join(HERE, "daily_task.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
