import sys,importlib.util,re
sys.path.insert(0,r"C:\ADHD_agent\skills\ai-to-sql\scripts")
spec=importlib.util.spec_from_file_location("hw",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_halloween_daily.py")
hw=importlib.util.module_from_spec(spec); spec.loader.exec_module(hw)
from _datain_api import execute_sql
DAYS=int(sys.argv[1]) if len(sys.argv)>1 else 2
hp=sorted(set(hw.load_festival_packs()[0]))
FS=[dict(name="万圣",L="2026-10-16 15:46:00",rl="2026-10-15",srv=re.findall(r"IN \(([0-9, ]+)\)",hw.SERVER_FILTER)[0],pred="o.iap_id IN (%s)"%",".join("'%s'"%p for p in hp)),
    dict(name="周年",L="2026-09-04 08:00:00",rl="2026-09-03",srv=re.findall(r"IN \(([0-9, ]+)\)",hw.SERVER_FILTER_VAL)[0],pred=hw.BENCHMARK_FEST_PRED)]
N={'chaoR':'超R','daR':'大R','zhongR':'中R','xiaoR':'小R','nonR':'非R'}
res={}
for F in FS:
    L=F['L']; K=f"CAST(floor(date_diff('second', TIMESTAMP '{L}', o.created_at)/86400.0) AS integer)"
    q=f"""WITH rl AS (SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='{F['rl']}')
    SELECT {K} k, COALESCE(rl.rlevel,'nonR') r, count(distinct o.user_id) fp, sum(o.pay_price) frev
    FROM v1090.ods_user_order o LEFT JOIN rl ON o.user_id=rl.user_id
    WHERE o.pay_status=1 AND o.partition_date>=CAST(date(TIMESTAMP '{L}' - INTERVAL '1' DAY) AS varchar) AND o.created_at>=TIMESTAMP '{L}' AND o.created_at<TIMESTAMP '{L}' + INTERVAL '{DAYS}' DAY
      AND TRY_CAST(o.server_id AS INTEGER) IN ({F['srv']}) AND {F['pred']} GROUP BY 1,2"""
    q2=q.replace(f"{K} k, ","").replace("GROUP BY 1,2","GROUP BY 1").replace("COALESCE(rl.rlevel,'nonR') r,","'ALL' r,").replace("GROUP BY 1","")
    for x in execute_sql(q,'TRINO_HF'): res[(F['name'],x['k'],x['r'])]=x
    qa=f"""SELECT {K} k, count(distinct o.user_id) fp, sum(o.pay_price) frev FROM v1090.ods_user_order o
    WHERE o.pay_status=1 AND o.partition_date>=CAST(date(TIMESTAMP '{L}' - INTERVAL '1' DAY) AS varchar) AND o.created_at>=TIMESTAMP '{L}' AND o.created_at<TIMESTAMP '{L}' + INTERVAL '{DAYS}' DAY
      AND TRY_CAST(o.server_id AS INTEGER) IN ({F['srv']}) AND {F['pred']} GROUP BY 1"""
    for x in execute_sql(qa,'TRINO_HF'): res[(F['name'],x['k'],'ALL')]=x
for k in range(DAYS):
    print(f"== 开场第{k+1}天")
    for r in ['ALL','chaoR','daR','zhongR','xiaoR']:
        a=res.get(('万圣',k,r)); b=res.get(('周年',k,r))
        f=lambda x: (f"${x['frev']/x['fp']:.1f}({x['fp']}人)" if x else "-")
        d=f"{100*((a['frev']/a['fp'])/(b['frev']/b['fp'])-1):+.0f}%" if a and b else ""
        print(f"  {('全部' if r=='ALL' else N[r]):3} 万圣 {f(a):16} 周年 {f(b):16} {d}")
