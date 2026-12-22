import sys,importlib.util,re
sys.path.insert(0,r"C:\ADHD_agent\skills\ai-to-sql\scripts")
spec=importlib.util.spec_from_file_location("hw",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_halloween_daily.py")
hw=importlib.util.module_from_spec(spec); spec.loader.exec_module(hw)
from _datain_api import execute_sql
mx=execute_sql("SELECT max(created_at) m FROM v1090.ods_user_order WHERE partition_date>='2026-10-18'",'TRINO_HF')[0]['m'][:19]
import datetime as dt
H=(dt.datetime.strptime(mx,"%Y-%m-%d %H:%M:%S")-dt.datetime(2026,10,16,15,46)).total_seconds()
H=min(H,72*3600)
hp=sorted(set(hw.load_festival_packs()[0]))
FS=[dict(name="万圣",L="2026-10-16 15:46:00",rl="2026-10-15",srv=re.findall(r"IN \(([0-9, ]+)\)",hw.SERVER_FILTER)[0],pred="o.iap_id IN (%s)"%",".join("'%s'"%p for p in hp),items="('Item_5304202','Item_5304204')"),
    dict(name="周年",L="2026-09-04 08:00:00",rl="2026-09-03",srv=re.findall(r"IN \(([0-9, ]+)\)",hw.SERVER_FILTER_VAL)[0],pred=hw.BENCHMARK_FEST_PRED,items="('Item_5304302')")]
N={'chaoR':'超R','daR':'大R','zhongR':'中R','xiaoR':'小R',None:'非R'}
print(f"窗口：开场后 {H/3600:.1f}h（万圣数据截止 {mx}）")
for F in FS:
    L=F['L']; W=f"o.created_at>=TIMESTAMP '{L}' AND o.created_at<TIMESTAMP '{L}' + INTERVAL '{int(H)}' SECOND"; PD=f"partition_date>=CAST(date(TIMESTAMP '{L}' - INTERVAL '1' DAY) AS varchar)"
    q=f"""WITH od AS (SELECT o.user_id, max(o.server_id) sid, sum(CASE WHEN {F['pred']} THEN o.pay_price ELSE 0 END) frev, sum(o.pay_price) rev
      FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.{PD} AND {W} AND TRY_CAST(o.server_id AS INTEGER) IN ({F['srv']}) GROUP BY 1),
    rl AS (SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='{F['rl']}'),
    sk AS (SELECT DISTINCT user_id FROM v1090.ods_user_asset WHERE {PD} AND created_at>=TIMESTAMP '{L}' AND created_at<TIMESTAMP '{L}' + INTERVAL '{int(H)}' SECOND AND asset_id IN {F['items']} AND change_type='1')
    SELECT od.user_id, od.sid, rl.rlevel, od.frev, od.rev, CASE WHEN sk.user_id IS NOT NULL THEN 1 ELSE 0 END skin
    FROM od LEFT JOIN rl ON od.user_id=rl.user_id LEFT JOIN sk ON od.user_id=sk.user_id ORDER BY od.frev DESC LIMIT 10"""
    r=execute_sql(q,'TRINO_HF')
    print(f"== {F['name']} Top10（按节日花费）合计节日 ${sum(x['frev'] for x in r):,.0f}，第10名 ${r[-1]['frev']:,.0f}")
    for i,x in enumerate(r,1): print(f"  {i:2d}. {N.get(x['rlevel'],x['rlevel'])} 服{x['sid']} 节日${x['frev']:>6,.0f} 总${x['rev']:>6,.0f} 节日占{100*x['frev']/x['rev']:3.0f}% {'拿到皮' if x['skin'] else ''}")
