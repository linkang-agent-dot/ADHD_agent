import sys,importlib.util,re
sys.path.insert(0,r"C:\ADHD_agent\skills\ai-to-sql\scripts")
spec=importlib.util.spec_from_file_location("hw",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_halloween_daily.py")
hw=importlib.util.module_from_spec(spec); spec.loader.exec_module(hw)
from _datain_api import execute_sql
hp=sorted(set(hw.load_festival_packs()[0]))
H=dict(name="万圣",launch="2026-10-16 15:46:00",srv=re.findall(r"IN \(([0-9, ]+)\)",hw.SERVER_FILTER)[0],pred="o.iap_id IN (%s)"%",".join("'%s'"%p for p in hp))
A=dict(name="周年",launch="2026-09-04 08:00:00",srv=re.findall(r"IN \(([0-9, ]+)\)",hw.SERVER_FILTER_VAL)[0],pred=hw.BENCHMARK_FEST_PRED)
for F in (H,A):
    L=F["launch"]
    q=f"""SELECT CAST(floor(date_diff('second', TIMESTAMP '{L}', o.created_at)/86400.0) AS integer) k,
      count(distinct o.user_id) payers, count(distinct CASE WHEN {F['pred']} THEN o.user_id END) fpayers,
      round(sum(o.pay_price),0) rev, round(sum(CASE WHEN {F['pred']} THEN o.pay_price ELSE 0 END),0) frev
    FROM v1090.ods_user_order o
    WHERE o.pay_status=1 AND o.partition_date>=CAST(date(TIMESTAMP '{L}' - INTERVAL '8' DAY) AS varchar)
      AND o.created_at>=TIMESTAMP '{L}' - INTERVAL '7' DAY AND o.created_at<TIMESTAMP '{L}' + INTERVAL '3' DAY
      AND TRY_CAST(o.server_id AS INTEGER) IN ({F['srv']})
    GROUP BY 1 ORDER BY 1"""
    r=execute_sql(q,'TRINO_HF')
    pre=[x for x in r if x['k']<0]
    print("==",F['name'],"服数",len(F['srv'].split(",")),"开场",L)
    if pre:
        n=len(pre); print("  节前7天日均: 总流水 $%.0f 节日 $%.0f 付费人 %.0f"%(sum(x['rev'] for x in pre)/n,sum(x['frev'] for x in pre)/n,sum(x['payers'] for x in pre)/n))
    for x in r:
        if x['k']>=0: print("  开场D%d: 总 $%.0f 节日 $%.0f 非节日 $%.0f 占比 %.1f%% 付费人 %d 节日付费人 %d 节日人均 $%.1f"%(x['k'],x['rev'],x['frev'],x['rev']-x['frev'],100*x['frev']/x['rev'],x['payers'],x['fpayers'],x['frev']/max(x['fpayers'],1)))
