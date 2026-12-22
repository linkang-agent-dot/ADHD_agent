import sys,importlib.util,re
sys.path.insert(0,r"C:\ADHD_agent\skills\ai-to-sql\scripts")
spec=importlib.util.spec_from_file_location("hw",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_halloween_daily.py")
hw=importlib.util.module_from_spec(spec); spec.loader.exec_module(hw)
from _datain_api import execute_sql
hp=sorted(set(hw.load_festival_packs()[0])); srv=re.findall(r"IN \(([0-9, ]+)\)",hw.SERVER_FILTER)[0]; P=",".join("'%s'"%p for p in hp)
L="2026-10-16 15:46:00"; T0=f"created_at>=TIMESTAMP '{L}'"
q=f"""WITH act AS (SELECT DISTINCT user_id FROM v1090.ods_user_login WHERE partition_date>='2026-10-16' AND {T0} AND TRY_CAST(server_id AS INTEGER) IN ({srv})),
bt AS (SELECT user_id, max(CASE WHEN (app_version LIKE '0.10.4%' AND TRY_CAST(json_extract_scalar(json_attrs,'$.res_version') AS INTEGER)>=4627)
   OR (app_version LIKE '0.10.3%' AND TRY_CAST(json_extract_scalar(json_attrs,'$.res_version') AS INTEGER)>=3892) THEN 1 ELSE 0 END) newdlc
  FROM v1090.ods_pb_client_application_log WHERE partition_date>='2026-10-16' AND {T0} AND event_name='GameBoot_UpdateResManifestAfter' AND user_id IS NOT NULL GROUP BY 1),
vd AS (SELECT user_id,
   max(CASE WHEN json_extract_scalar(json_attrs,'$.urlPath') LIKE '%nightrose_skin03_entrance%' OR json_extract_scalar(json_attrs,'$.urlPath') LIKE '%nightrose_skin02_entrance%' THEN 1 ELSE 0 END) box,
   max(CASE WHEN json_extract_scalar(json_attrs,'$.urlPath') LIKE '%nightrose_skin03_promo%' THEN 1 ELSE 0 END) cg
  FROM v1090.ods_pb_client_application_log WHERE partition_date>='2026-10-16' AND {T0} AND event_name='Video_PlaySuccess'
   AND json_extract_scalar(json_attrs,'$.urlPath') LIKE '%nightrose_skin0%' GROUP BY 1),
od AS (SELECT user_id, sum(CASE WHEN iap_id IN ({P}) THEN pay_price ELSE 0 END) frev,
   sum(CASE WHEN iap_id IN ('212002','212004','212006','212008','212010','212012') OR iap_id LIKE '1300%' THEN pay_price ELSE 0 END) boxrev
  FROM v1090.ods_user_order WHERE pay_status=1 AND partition_date>='2026-10-16' AND {T0} AND TRY_CAST(server_id AS INTEGER) IN ({srv}) GROUP BY 1),
rl AS (SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='2026-10-15')
SELECT COALESCE(rl.rlevel,'nonR') r, count(*) active, sum(COALESCE(bt.newdlc,0)) newdlc,
  sum(COALESCE(vd.box,0)) box_video, sum(COALESCE(vd.cg,0)) cg_video,
  count(CASE WHEN od.frev>0 THEN 1 END) fpay,
  count(CASE WHEN od.frev>0 AND vd.box=1 THEN 1 END) fpay_box, count(CASE WHEN vd.box=1 THEN 1 END) n_box,
  count(CASE WHEN od.frev>0 AND COALESCE(vd.box,0)=0 THEN 1 END) fpay_nobox, count(CASE WHEN COALESCE(vd.box,0)=0 THEN 1 END) n_nobox,
  count(CASE WHEN bt.newdlc=1 AND COALESCE(vd.box,0)=0 THEN 1 END) newdlc_nobox,
  round(sum(COALESCE(od.frev,0)),0) frev
FROM act a LEFT JOIN bt ON a.user_id=bt.user_id LEFT JOIN vd ON a.user_id=vd.user_id LEFT JOIN od ON a.user_id=od.user_id LEFT JOIN rl ON a.user_id=rl.user_id
GROUP BY 1"""
N={'chaoR':'超R','daR':'大R','zhongR':'中R','xiaoR':'小R','nonR':'非R'}
r={x['r']:x for x in execute_sql(q,'TRINO_HF')}
for k in ['chaoR','daR','zhongR','xiaoR','nonR']:
    x=r.get(k); 
    if not x: continue
    a=x['active']
    print(f"{N[k]} 活跃{a:6d} 新DLC {100*x['newdlc']/a:5.1f}% 看过开箱视频 {100*x['box_video']/a:5.1f}% 看过CG {100*x['cg_video']/a:5.1f}% | 新DLC但没看开箱视频 {x['newdlc_nobox']:5d}人 | 节日付费率：看过开箱 {100*x['fpay_box']/max(x['n_box'],1):5.1f}% vs 没看过 {100*x['fpay_nobox']/max(x['n_nobox'],1):5.1f}% | 节日流水 ${x['frev']:,.0f}")
