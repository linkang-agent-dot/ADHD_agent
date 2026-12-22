import sys,importlib.util,re
sys.path.insert(0,r"C:\ADHD_agent\skills\ai-to-sql\scripts")
spec=importlib.util.spec_from_file_location("hw",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_halloween_daily.py")
hw=importlib.util.module_from_spec(spec); spec.loader.exec_module(hw)
from _datain_api import execute_sql
FS=[dict(name="万圣·玫瑰私语·夜玫瑰(累充$800)",item="Item_5304204",L="2026-10-16 15:46:00",rl="2026-10-15",srv=re.findall(r"IN \(([0-9, ]+)\)",hw.SERVER_FILTER)[0]),
    dict(name="周年·鎏金纪年·凌霜(传说)",item="Item_5304302",L="2026-09-04 08:00:00",rl="2026-09-03",srv=re.findall(r"IN \(([0-9, ]+)\)",hw.SERVER_FILTER_VAL)[0])]
HRS=[24,48,65.22]
N={'chaoR':'超R','daR':'大R','zhongR':'中R','xiaoR':'小R','nonR':'非R'}
for F in FS:
    L=F['L']; PD=f"partition_date BETWEEN CAST(date(TIMESTAMP '{L}' - INTERVAL '1' DAY) AS varchar) AND CAST(date(TIMESTAMP '{L}' + INTERVAL '4' DAY) AS varchar)"
    rs=execute_sql(f"""SELECT reason_id, count(distinct user_id) u, min(created_at) f FROM v1090.ods_user_asset WHERE {PD} AND asset_id='{F['item']}' AND change_type='1'
       AND created_at>=TIMESTAMP '{L}' AND created_at<TIMESTAMP '{L}' + INTERVAL '{int(65.22*3600)}' SECOND AND TRY_CAST(server_id AS INTEGER) IN ({F['srv']}) GROUP BY 1""",'TRINO_HF')
    print("==",F['name'],"| 途径:",[(x['reason_id'],x['u'],x['f'][:16]) for x in rs])
    for h in HRS:
        sec=int(h*3600)
        q=f"""WITH act AS (SELECT DISTINCT user_id FROM v1090.ods_user_login WHERE {PD} AND created_at>=TIMESTAMP '{L}' AND created_at<TIMESTAMP '{L}' + INTERVAL '{sec}' SECOND AND TRY_CAST(server_id AS INTEGER) IN ({F['srv']})),
        g AS (SELECT DISTINCT user_id FROM v1090.ods_user_asset WHERE {PD} AND asset_id='{F['item']}' AND change_type='1' AND created_at>=TIMESTAMP '{L}' AND created_at<TIMESTAMP '{L}' + INTERVAL '{sec}' SECOND AND TRY_CAST(server_id AS INTEGER) IN ({F['srv']})),
        rl AS (SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='{F['rl']}')
        SELECT COALESCE(rl.rlevel,'nonR') r, count(*) act, count(g.user_id) got FROM act a LEFT JOIN g ON a.user_id=g.user_id LEFT JOIN rl ON a.user_id=rl.user_id GROUP BY 1"""
        r={x['r']:x for x in execute_sql(q,'TRINO_HF')}
        tot=sum(x['got'] for x in r.values())
        line=f"  开场后{h:5.1f}h 累计获得 {tot:4d}人"
        for k in ['chaoR','daR','zhongR','xiaoR','nonR']:
            if k in r: line+=f" | {N[k]} {r[k]['got']}/{r[k]['act']}={100*r[k]['got']/r[k]['act']:.1f}%"
        print(line)
