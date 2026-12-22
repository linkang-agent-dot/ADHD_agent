"""OAP 网页累充上线监控：轮询数仓，看返利金砖到账/追回扣减。用法: python oap_claim_monitor.py [起始日=2026-11-23] [间隔秒=900] [最长小时=8] [--until-first]
- 返利到账 = Item_1700 入账(change_type=1) 里除 web_charge/inner_charge 外的 reason
- 追回扣减 = Item_1700 扣减(change_type=2) 里除 inner_coin 外的 reason（Guard=2 退款追回）
- 每档返金砖: 5/20/25/100/200/500/750/750/3000/4000/4000/4000，单人封顶 17350；超过即疑似多发
数仓 ETL 滞后约 1h；created_at=北京时间。
"""
import sys, time, datetime
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
args=[a for a in sys.argv[1:] if not a.startswith("--")]
start = args[0] if len(args)>0 else "2026-11-23"
gap = int(args[1]) if len(args)>1 else 900
hours = float(args[2]) if len(args)>2 else 8
until_first = "--until-first" in sys.argv
VALID = {5,20,25,100,200,500,750,3000,4000}
t_end = time.time()+hours*3600
while True:
    now = datetime.datetime.now().strftime("%H:%M")
    try:
        mx = execute_sql(f"SELECT max(created_at) m FROM v1090.ods_user_asset WHERE partition_date>='{start}' AND asset_id='Item_1700'","TRINO_HF")[0]["m"]
        buy = execute_sql(f"""SELECT count(DISTINCT user_id) u, round(sum(CAST(change_count AS double))/105,0) usd FROM v1090.ods_user_asset
          WHERE partition_date>='{start}' AND asset_id='Item_1700' AND reason_id='web_charge' AND change_type='1' AND created_at>=TIMESTAMP '{start} 08:00:00'""","TRINO_HF")[0]
        rows = execute_sql(f"""SELECT reason_id, change_type, CAST(change_count AS bigint) c, count(*) n, count(DISTINCT user_id) u, min(created_at) first
          FROM v1090.ods_user_asset WHERE partition_date>='{start}' AND asset_id='Item_1700'
           AND ((change_type='1' AND reason_id NOT IN ('web_charge','inner_charge')) OR (change_type='2' AND reason_id<>'inner_coin'))
          GROUP BY 1,2,3 ORDER BY 1,2,3""","TRINO_HF")
        over = execute_sql(f"""SELECT user_id, sum(CAST(change_count AS bigint)) s FROM v1090.ods_user_asset WHERE partition_date>='{start}' AND asset_id='Item_1700'
           AND change_type='1' AND reason_id NOT IN ('web_charge','inner_charge') GROUP BY 1 HAVING sum(CAST(change_count AS bigint))>17350""","TRINO_HF")
    except Exception as e:
        print(f"[{now}] 查询失败 {str(e)[:150]}", flush=True); rows=None
    if rows is not None:
        odd = [r for r in rows if r["change_type"]=='1' and r["c"] not in VALID]
        print(f"[{now}] 数据到{mx} | 08点后网页买币 {buy['u']}人/${buy['usd']} | 返利/追回行 {sum(r['n'] for r in rows)} | 非档位金额 {len(odd)} | 超封顶 {len(over)}", flush=True)
        for r in rows: print("   ", r, flush=True)
        if over: print("   🔴超封顶:", over[:10], flush=True)
        if until_first and (rows or over): break
    if time.time()>t_end: break
    time.sleep(gap)
