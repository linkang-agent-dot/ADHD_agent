import sys,importlib.util,re
sys.path.insert(0,r"C:\ADHD_agent\skills\ai-to-sql\scripts")
spec=importlib.util.spec_from_file_location("hw",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_halloween_daily.py")
hw=importlib.util.module_from_spec(spec); spec.loader.exec_module(hw)
from _datain_api import execute_sql
FS=[dict(name="万圣",L="2026-10-16 15:46:00",rl="2026-10-15",srv=re.findall(r"IN \(([0-9, ]+)\)",hw.SERVER_FILTER)[0],vid="(p LIKE '%nightrose_skin03_entrance%' OR p LIKE '%nightrose_skin02_entrance%')"),
    dict(name="周年",L="2026-09-04 08:00:00",rl="2026-09-03",srv=re.findall(r"IN \(([0-9, ]+)\)",hw.SERVER_FILTER_VAL)[0],vid="(p LIKE '%frost_skin0%entrance%')")]
N={'chaoR':'超R','daR':'大R','zhongR':'中R','xiaoR':'小R','nonR':'非R'}
for F in FS:
    L=F['L']; K=f"CAST(floor(date_diff('second', TIMESTAMP '{L}', created_at)/86400.0) AS integer)"
    W=f"created_at>=TIMESTAMP '{L}' AND created_at<TIMESTAMP '{L}' + INTERVAL '3' DAY"
    PD=f"partition_date BETWEEN CAST(date(TIMESTAMP '{L}') AS varchar) AND CAST(date(TIMESTAMP '{L}' + INTERVAL '4' DAY) AS varchar)"
    q=f"""WITH act AS (SELECT DISTINCT {K} k, user_id FROM v1090.ods_user_login WHERE {PD} AND {W} AND TRY_CAST(server_id AS INTEGER) IN ({F['srv']})),
    vd AS (SELECT DISTINCT {K} k, user_id FROM (SELECT created_at, user_id, json_extract_scalar(json_attrs,'$.urlPath') p FROM v1090.ods_pb_client_application_log
            WHERE {PD} AND {W} AND event_name='Video_PlaySuccess') WHERE {F['vid']}),
    rl AS (SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='{F['rl']}')
    SELECT a.k, COALESCE(rl.rlevel,'nonR') r, count(*) dau, count(vd.user_id) reach
    FROM act a LEFT JOIN vd ON a.k=vd.k AND a.user_id=vd.user_id LEFT JOIN rl ON a.user_id=rl.user_id GROUP BY 1,2"""
    rows=execute_sql(q,'TRINO_HF')
    print("==",F['name'],"开场",L)
    for k in sorted({x['k'] for x in rows}):
        rs={x['r']:x for x in rows if x['k']==k}
        tot_d=sum(x['dau'] for x in rs.values()); tot_r=sum(x['reach'] for x in rs.values())
        line=f"  D{k}: 全部 {100*tot_r/tot_d:5.1f}%({tot_d})"
        for r in ['chaoR','daR','zhongR','xiaoR','nonR']:
            if r in rs: line+=f" | {N[r]} {100*rs[r]['reach']/rs[r]['dau']:5.1f}%({rs[r]['dau']})"
        print(line)
