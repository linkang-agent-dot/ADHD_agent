import sys,importlib.util,re
sys.path.insert(0,r"C:\ADHD_agent\skills\ai-to-sql\scripts")
spec=importlib.util.spec_from_file_location("hw",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_halloween_daily.py")
hw=importlib.util.module_from_spec(spec); spec.loader.exec_module(hw)
from _datain_api import execute_sql
srv=re.findall(r"IN \(([0-9, ]+)\)",hw.SERVER_FILTER)[0]; L="2026-10-16 15:46:00"
K=f"CAST(floor(date_diff('second', TIMESTAMP '{L}', created_at)/86400.0) AS integer)"; W=f"created_at>=TIMESTAMP '{L}'"
q=f"""WITH act AS (SELECT DISTINCT {K} k, user_id FROM v1090.ods_user_login WHERE partition_date>='2026-10-16' AND {W} AND TRY_CAST(server_id AS INTEGER) IN ({srv})),
vd AS (SELECT DISTINCT {K} k, user_id FROM v1090.ods_pb_client_application_log WHERE partition_date>='2026-10-16' AND {W} AND event_name='Video_PlaySuccess'
   AND (json_extract_scalar(json_attrs,'$.urlPath') LIKE '%nightrose_skin03_entrance%' OR json_extract_scalar(json_attrs,'$.urlPath') LIKE '%nightrose_skin02_entrance%')),
bt AS (SELECT {K} k, user_id, max_by(CASE WHEN (app_version LIKE '0.10.4%' AND TRY_CAST(json_extract_scalar(json_attrs,'$.res_version') AS INTEGER)>=4627)
   OR (app_version LIKE '0.10.3%' AND TRY_CAST(json_extract_scalar(json_attrs,'$.res_version') AS INTEGER)>=3892) THEN 1 ELSE 0 END, created_at) newdlc
  FROM v1090.ods_pb_client_application_log WHERE partition_date>='2026-10-16' AND {W} AND event_name='GameBoot_UpdateResManifestAfter' AND user_id IS NOT NULL GROUP BY 1,2),
rl AS (SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='2026-10-15' AND rlevel IN ('chaoR','daR','zhongR'))
SELECT a.k, count(*) payers_active, count(CASE WHEN vd.user_id IS NULL THEN 1 END) unreached,
  count(CASE WHEN vd.user_id IS NULL AND bt.newdlc=0 THEN 1 END) unreached_olddlc,
  count(CASE WHEN vd.user_id IS NULL AND bt.newdlc=1 THEN 1 END) unreached_newdlc,
  count(CASE WHEN vd.user_id IS NULL AND bt.user_id IS NULL THEN 1 END) unreached_noboot
FROM act a JOIN rl ON a.user_id=rl.user_id LEFT JOIN vd ON a.k=vd.k AND a.user_id=vd.user_id LEFT JOIN bt ON a.k=bt.k AND a.user_id=bt.user_id GROUP BY 1 ORDER BY 1"""
for x in execute_sql(q,'TRINO_HF'): print(x)
