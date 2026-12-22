"""扭蛋三次同口径对比：共同 62 服、各取扭蛋实际开放 7 天（马戏 08-07~08-14 / 周年 W2 / W4），扭蛋券包含常驻 13034-38。追加 gt.json 的 gacha_runs。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
common=sorted(set(m._ANNIV_SERVERS.split(","))&set(m._CIRCUS_SERVERS.split(",")),key=int)
SF=f"AND TRY_CAST(o.server_id AS INTEGER) IN ({','.join(common)})"
packs="'13029','13030','13031','13032','13033','13034','13035','13036','13037','13038','13042','13043','13044'"
OUT=sys.argv[1]; gt=json.load(open(os.path.join(OUT,"gt.json"),encoding="utf-8")); res=[]
W={'马戏(第1次)':('2026-08-07 08:00:00','2026-08-14 08:00:00'),'周年W2(第2次)':('2026-09-14 08:00:00','2026-09-21 08:00:00'),'周年W4(第3次)':('2026-09-28 08:00:00','2026-10-05 08:00:00')}
for k,(a,b) in W.items():
    r=m.query(f"""SELECT count(distinct o.user_id) u, round(sum(o.pay_price),0) rev,
      (SELECT count(distinct o2.user_id) FROM v1090.ods_user_order o2 WHERE o2.pay_status=1 AND o2.actual_charge>0 AND o2.partition_date BETWEEN '{a[:10]}' AND '{b[:10]}' AND o2.created_at>=TIMESTAMP '{a}' AND o2.created_at<TIMESTAMP '{b}' {SF.replace('o.','o2.')}) payers
      FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '{a[:10]}' AND '{b[:10]}'
      AND o.created_at>=TIMESTAMP '{a}' AND o.created_at<TIMESTAMP '{b}' AND o.iap_id IN ({packs}) {SF}""")[0]
    c=m.query(f"""SELECT count(distinct user_id) u, sum(TRY_CAST(change_count AS bigint)) q FROM v1090.ods_user_asset o WHERE partition_date BETWEEN '{a[:10]}' AND '{b[:10]}'
      AND created_at>=TIMESTAMP '{a}' AND created_at<TIMESTAMP '{b}' AND asset_id='Item_1211' AND change_type='2' {SF}""")[0]
    res.append({'run':k,'buyers':r['u'],'rev':r['rev'],'payers':r['payers'],'drawers':c['u'],'coins':c['q']})
gt['gacha_runs']=res; json.dump(gt,open(os.path.join(OUT,'gt.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str); print(res)
