import sys,importlib.util,re
sys.path.insert(0,r"C:\ADHD_agent\skills\ai-to-sql\scripts")
spec=importlib.util.spec_from_file_location("hw",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_halloween_daily.py")
hw=importlib.util.module_from_spec(spec); spec.loader.exec_module(hw)
from _datain_api import execute_sql
DAYS=int(sys.argv[1]) if len(sys.argv)>1 else 2
hp=sorted(set(hw.load_festival_packs()[0]))
FS=[dict(name="万圣",L="2026-10-16 15:46:00",rl="2026-10-15",srv=re.findall(r"IN \(([0-9, ]+)\)",hw.SERVER_FILTER)[0],pred="o.iap_id IN (%s)"%",".join("'%s'"%p for p in hp),items="('Item_5304202','Item_5304204')"),
    dict(name="周年",L="2026-09-04 08:00:00",rl="2026-09-03",srv=re.findall(r"IN \(([0-9, ]+)\)",hw.SERVER_FILTER_VAL)[0],pred=hw.BENCHMARK_FEST_PRED,items="('Item_5304302')")]
N={'chaoR':'超R','daR':'大R','zhongR':'中R','xiaoR':'小R','nonR':'非R'}
for F in FS:
    L=F['L']; PD=f"partition_date>=CAST(date(TIMESTAMP '{L}' - INTERVAL '1' DAY) AS varchar)"; W=f"created_at>=TIMESTAMP '{L}' AND created_at<TIMESTAMP '{L}' + INTERVAL '{DAYS}' DAY"
    K=lambda a: f"CAST(floor(date_diff('second', TIMESTAMP '{L}', {a}created_at)/86400.0) AS integer)"
    q=f"""WITH rl AS (SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='{F['rl']}'),
    sk AS (SELECT user_id, asset_id, min(created_at) t FROM v1090.ods_user_asset WHERE {PD} AND {W} AND asset_id IN {F['items']} AND change_type='1' AND TRY_CAST(server_id AS INTEGER) IN ({F['srv']}) GROUP BY 1,2),
    od AS (SELECT {K('o.')} k, o.user_id, sum(o.pay_price) frev FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.{PD} AND o.{W} AND TRY_CAST(o.server_id AS INTEGER) IN ({F['srv']}) AND {F['pred']} GROUP BY 1,2),
    sku AS (SELECT user_id, min({K('')}) k_first, array_join(array_agg(asset_id),',') items FROM (SELECT user_id, asset_id, t AS created_at FROM sk) GROUP BY 1)
    SELECT od.k, COALESCE(rl.rlevel,'nonR') r,
      count(*) fp, sum(od.frev) frev,
      count(CASE WHEN sku.k_first=od.k THEN 1 END) got_today, sum(CASE WHEN sku.k_first=od.k THEN od.frev ELSE 0 END) frev_got,
      count(CASE WHEN sku.user_id IS NULL OR sku.k_first<>od.k THEN 1 END) fp_other, sum(CASE WHEN sku.user_id IS NULL OR sku.k_first<>od.k THEN od.frev ELSE 0 END) frev_other
    FROM od LEFT JOIN rl ON od.user_id=rl.user_id LEFT JOIN sku ON od.user_id=sku.user_id GROUP BY 1,2"""
    rows=execute_sql(q,'TRINO_HF')
    skq=f"""SELECT {K('')} k, asset_id, count(distinct user_id) u FROM (SELECT user_id, asset_id, min(created_at) created_at FROM v1090.ods_user_asset WHERE {PD} AND {W} AND asset_id IN {F['items']} AND change_type='1' AND TRY_CAST(server_id AS INTEGER) IN ({F['srv']}) GROUP BY 1,2) GROUP BY 1,2 ORDER BY 1,2"""
    print("==",F['name'],"每日新获得皮肤:",[(x['k']+1,x['asset_id'][5:],x['u']) for x in execute_sql(skq,'TRINO_HF')])
    for k in range(DAYS):
        rs={x['r']:x for x in rows if x['k']==k}
        def fmt(x):
            a=f"节日ARPC ${x['frev']/x['fp']:.0f}({x['fp']}人)"
            b=f" 当天拿皮{x['got_today']}人 人均${x['frev_got']/x['got_today']:.0f}" if x['got_today'] else " 当天拿皮0人"
            c=f" 其余人ARPC ${x['frev_other']/max(x['fp_other'],1):.0f}"
            return a+b+c
        tot={kk:sum(v[kk] or 0 for v in rs.values()) for kk in ['fp','frev','got_today','frev_got','fp_other','frev_other']}
        print(f"  第{k+1}天 全部: {fmt(tot)}")
        for r in ['chaoR','daR','zhongR']:
            if r in rs: print(f"         {N[r]}: {fmt(rs[r])}")
