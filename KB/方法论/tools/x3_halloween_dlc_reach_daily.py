import sys,importlib.util,re
sys.path.insert(0,r"C:\ADHD_agent\skills\ai-to-sql\scripts")
spec=importlib.util.spec_from_file_location("hw",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_halloween_daily.py")
hw=importlib.util.module_from_spec(spec); spec.loader.exec_module(hw)
packs=sorted(set(hw.load_festival_packs()[0])); print("packs",len(packs))
from _datain_api import execute_sql
srv=re.findall(r"IN \(([0-9, ]+)\)",hw.SERVER_FILTER)[0]; print("servers",len(srv.split(",")))
P=",".join("'%s'"%p for p in packs)
D="date(created_at - INTERVAL '8' HOUR)"
q=f"""
WITH lg AS (SELECT DISTINCT {D} d, user_id FROM v1090.ods_user_login WHERE partition_date>='2026-10-15' AND created_at>=TIMESTAMP '2026-10-16 15:46:00' AND TRY_CAST(server_id AS INTEGER) IN ({srv})),
bt AS (SELECT {D} d, user_id, max_by(TRY_CAST(json_extract_scalar(json_attrs,'$.res_version') AS INTEGER),created_at) rv, max_by(app_version,created_at) av
  FROM v1090.ods_pb_client_application_log WHERE partition_date>='2026-10-15' AND event_name='GameBoot_UpdateResManifestAfter' AND created_at>=TIMESTAMP '2026-10-16 15:46:00' AND user_id IS NOT NULL AND user_id<>'0' GROUP BY 1,2),
nw AS (SELECT d,user_id FROM bt WHERE (av LIKE '0.10.4%' AND rv>=4627) OR (av LIKE '0.10.3%' AND rv>=3892)),
tc AS (SELECT DISTINCT {D} d, user_id FROM v1090.ods_user_asset WHERE partition_date>='2026-10-15' AND created_at>=TIMESTAMP '2026-10-16 15:46:00' AND asset_id='Item_1234' AND reason_id<>'igame' AND TRY_CAST(server_id AS INTEGER) IN ({srv})),
od AS (SELECT {D} d, user_id, sum(pay_price) rev, sum(CASE WHEN iap_id IN ({P}) THEN pay_price ELSE 0 END) frev
  FROM v1090.ods_user_order WHERE pay_status=1 AND partition_date>='2026-10-15' AND created_at>=TIMESTAMP '2026-10-16 15:46:00' AND TRY_CAST(server_id AS INTEGER) IN ({srv}) GROUP BY 1,2)
SELECT CAST(lg.d AS varchar) d, count(*) dau, count(nw.user_id) dlc_new, count(tc.user_id) touched,
 count(CASE WHEN nw.user_id IS NOT NULL AND tc.user_id IS NOT NULL THEN 1 END) new_touch,
 count(CASE WHEN nw.user_id IS NULL AND tc.user_id IS NOT NULL THEN 1 END) old_touch,
 count(od.user_id) payers, count(CASE WHEN od.frev>0 THEN 1 END) fpayers,
 count(CASE WHEN od.user_id IS NOT NULL AND nw.user_id IS NOT NULL THEN 1 END) payers_new,
 count(CASE WHEN od.user_id IS NOT NULL AND tc.user_id IS NOT NULL THEN 1 END) payers_touch,
 count(CASE WHEN od.frev>0 AND nw.user_id IS NULL THEN 1 END) fpayers_old,
 round(sum(COALESCE(od.rev,0)),0) rev, round(sum(COALESCE(od.frev,0)),0) frev
FROM lg LEFT JOIN nw ON lg.d=nw.d AND lg.user_id=nw.user_id LEFT JOIN tc ON lg.d=tc.d AND lg.user_id=tc.user_id LEFT JOIN od ON lg.d=od.d AND lg.user_id=od.user_id
GROUP BY 1 ORDER BY 1"""
for x in execute_sql(q,'TRINO_HF'): print(x)
