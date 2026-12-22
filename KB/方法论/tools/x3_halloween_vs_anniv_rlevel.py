import sys,importlib.util,re
sys.path.insert(0,r"C:\ADHD_agent\skills\ai-to-sql\scripts")
spec=importlib.util.spec_from_file_location("hw",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_halloween_daily.py")
hw=importlib.util.module_from_spec(spec); spec.loader.exec_module(hw)
from _datain_api import execute_sql
HOURS=float(sys.argv[1]) if len(sys.argv)>1 else 65.22
hp=sorted(set(hw.load_festival_packs()[0]))
FS=[dict(name="万圣",launch="2026-10-16 15:46:00",rl="2026-10-15",srv=re.findall(r"IN \(([0-9, ]+)\)",hw.SERVER_FILTER)[0],pred="o.iap_id IN (%s)"%",".join("'%s'"%p for p in hp)),
    dict(name="周年",launch="2026-09-04 08:00:00",rl="2026-09-03",srv=re.findall(r"IN \(([0-9, ]+)\)",hw.SERVER_FILTER_VAL)[0],pred=hw.BENCHMARK_FEST_PRED)]
NAME={'chaoR':'超R','daR':'大R','zhongR':'中R','xiaoR':'小R',None:'非R'}
sec=int(HOURS*3600)
for F in FS:
    L=F['launch']; W=f"o.created_at>=TIMESTAMP '{L}' AND o.created_at<TIMESTAMP '{L}' + INTERVAL '{sec}' SECOND"
    q=f"""WITH rl AS (SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='{F['rl']}'),
    act AS (SELECT DISTINCT user_id FROM v1090.ods_user_login WHERE partition_date>=CAST(date(TIMESTAMP '{L}') AS varchar)
       AND created_at>=TIMESTAMP '{L}' AND created_at<TIMESTAMP '{L}' + INTERVAL '{sec}' SECOND AND TRY_CAST(server_id AS INTEGER) IN ({F['srv']})),
    od AS (SELECT o.user_id, sum(o.pay_price) rev, sum(CASE WHEN {F['pred']} THEN o.pay_price ELSE 0 END) frev FROM v1090.ods_user_order o
       WHERE o.pay_status=1 AND o.partition_date>=CAST(date(TIMESTAMP '{L}' - INTERVAL '1' DAY) AS varchar) AND {W} AND TRY_CAST(o.server_id AS INTEGER) IN ({F['srv']}) GROUP BY 1),
    u AS (SELECT COALESCE(a.user_id,od.user_id) user_id FROM act a FULL JOIN od ON a.user_id=od.user_id)
    SELECT rl.rlevel r, count(*) active, count(od.user_id) payers, count(CASE WHEN od.frev>0 THEN 1 END) fpayers,
      round(sum(COALESCE(od.rev,0)),0) rev, round(sum(COALESCE(od.frev,0)),0) frev,
      round(max(COALESCE(od.frev,0)),0) fmax, round(approx_percentile(CASE WHEN od.frev>0 THEN od.frev END,0.5),0) fmed
    FROM u LEFT JOIN rl ON u.user_id=rl.user_id LEFT JOIN od ON u.user_id=od.user_id GROUP BY 1"""
    r=execute_sql(q,'TRINO_HF'); order=['chaoR','daR','zhongR','xiaoR',None]
    r=sorted(r,key=lambda x: order.index(x['r']) if x['r'] in order else 9)
    T=lambda k: sum(x[k] or 0 for x in r)
    print(f"== {F['name']}（开场后 {HOURS:.1f}h，{len(F['srv'].split(','))} 服）总流水 ${T('rev'):,.0f} 节日 ${T('frev'):,.0f} 占比 {100*T('frev')/T('rev'):.1f}% 付费人 {T('payers')} 节日付费人 {T('fpayers')}")
    for x in r:
        fp=x['fpayers'] or 0
        print(f"  {NAME.get(x['r'],x['r']):3} 活跃{x['active']:6d} 付费{x['payers']:5d} 节日付费{fp:4d}(渗透{100*fp/max(x['active'],1):5.1f}%) 总${x['rev']:>8,.0f} 节日${x['frev']:>8,.0f} 节日人均${(x['frev'] or 0)/max(fp,1):7.1f} 中位${x['fmed'] or 0:6.0f} 最高${x['fmax']:6.0f} 节日占该层{100*(x['frev'] or 0)/max(x['rev'],1):5.1f}%")
