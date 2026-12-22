import sys,importlib.util,re
sys.path.insert(0,r"C:\ADHD_agent\skills\ai-to-sql\scripts")
spec=importlib.util.spec_from_file_location("hw",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_halloween_daily.py")
hw=importlib.util.module_from_spec(spec); spec.loader.exec_module(hw)
from _datain_api import execute_sql
FS=[dict(name="万圣(组149)",L="2026-10-16 15:46:00",rl="2026-10-15",srv=re.findall(r"IN \(([0-9, ]+)\)",hw.SERVER_FILTER)[0],ctl="('UI_ActvGroup_149_hud_cli')",dlc=True,a=4627,i=3892),
    dict(name="周年(组148+147)",L="2026-09-04 08:00:00",rl="2026-09-03",srv=re.findall(r"IN \(([0-9, ]+)\)",hw.SERVER_FILTER_VAL)[0],ctl="('UI_ActvGroup_148_hud_cli','UI_ActvGroup_147_hud_cli')",dlc=True,a=4416,i=3783)]
N={'chaoR':'超R','daR':'大R','zhongR':'中R','xiaoR':'小R','nonR':'非R'}
for F in FS:
    L=F['L']; K=f"CAST(floor(date_diff('second', TIMESTAMP '{L}', created_at)/86400.0) AS integer)"
    W=f"created_at>=TIMESTAMP '{L}' AND created_at<TIMESTAMP '{L}' + INTERVAL '2' DAY"
    PD=f"partition_date BETWEEN CAST(date(TIMESTAMP '{L}') AS varchar) AND CAST(date(TIMESTAMP '{L}' + INTERVAL '4' DAY) AS varchar)"
    dlc_cte = f""",bt AS (SELECT {K} k, user_id, max_by(CASE WHEN (app_version LIKE '0.10.4%' AND TRY_CAST(json_extract_scalar(json_attrs,'$.res_version') AS INTEGER)>={F['a']})
       OR (app_version LIKE '0.10.3%' AND TRY_CAST(json_extract_scalar(json_attrs,'$.res_version') AS INTEGER)>={F['i']}) THEN 1 ELSE 0 END, created_at) nd
      FROM v1090.ods_pb_client_application_log WHERE {PD} AND {W} AND event_name='GameBoot_UpdateResManifestAfter' AND user_id IS NOT NULL GROUP BY 1,2)""" if F['dlc'] else ""
    dlc_sel = ", count(CASE WHEN bt.nd=1 THEN 1 END) newdlc, count(CASE WHEN bt.nd=1 AND hd.user_id IS NOT NULL THEN 1 END) reach_new, count(CASE WHEN COALESCE(bt.nd,0)=0 AND hd.user_id IS NOT NULL THEN 1 END) reach_old" if F['dlc'] else ""
    dlc_join = " LEFT JOIN bt ON a.k=bt.k AND a.user_id=bt.user_id" if F['dlc'] else ""
    q=f"""WITH act AS (SELECT DISTINCT {K} k, user_id FROM v1090.ods_user_login WHERE {PD} AND {W} AND TRY_CAST(server_id AS INTEGER) IN ({F['srv']})),
    hd AS (SELECT DISTINCT {K} k, user_id FROM v1090.ods_pb_user_click WHERE {PD} AND {W} AND control_id IN {F['ctl']}),
    rl AS (SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='{F['rl']}') {dlc_cte}
    SELECT a.k, COALESCE(rl.rlevel,'nonR') r, count(*) dau, count(hd.user_id) reach {dlc_sel}
    FROM act a LEFT JOIN hd ON a.k=hd.k AND a.user_id=hd.user_id LEFT JOIN rl ON a.user_id=rl.user_id {dlc_join} GROUP BY 1,2"""
    rows=execute_sql(q,'TRINO_HF'); print("==",F['name'])
    for k in sorted({x['k'] for x in rows}):
        rs={x['r']:x for x in rows if x['k']==k}
        td=sum(x['dau'] for x in rs.values()); tr=sum(x['reach'] for x in rs.values())
        line=f"  D{k}: 全部 {100*tr/td:5.1f}%"
        for r in ['chaoR','daR','zhongR','xiaoR','nonR']:
            if r in rs: line+=f" | {N[r]} {100*rs[r]['reach']/rs[r]['dau']:5.1f}%"
        if F['dlc']:
            nd=sum(x['newdlc'] for x in rs.values()); rn=sum(x['reach_new'] for x in rs.values()); ro=sum(x['reach_old'] for x in rs.values())
            line+=f" || 新DLC玩家点入口率 {100*rn/max(nd,1):5.1f}% vs 旧DLC {100*ro/max(td-nd,1):5.1f}%（新DLC占活跃 {100*nd/td:4.1f}%）"
        print(line)
