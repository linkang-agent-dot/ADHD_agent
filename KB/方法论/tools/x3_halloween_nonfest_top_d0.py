import sys,importlib.util,re
sys.path.insert(0,r"C:\ADHD_agent\skills\ai-to-sql\scripts")
spec=importlib.util.spec_from_file_location("hw",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_halloween_daily.py")
hw=importlib.util.module_from_spec(spec); spec.loader.exec_module(hw)
from _datain_api import execute_sql
hp=sorted(set(hw.load_festival_packs()[0])); srv=re.findall(r"IN \(([0-9, ]+)\)",hw.SERVER_FILTER)[0]
P=",".join("'%s'"%p for p in hp)
q=f"""WITH o AS (SELECT o.iap_id, o.user_id, o.pay_price,
   CASE WHEN o.created_at>=TIMESTAMP '2026-10-16 15:46:00' AND o.created_at<TIMESTAMP '2026-10-17 15:46:00' THEN 'D0'
        WHEN o.created_at>=TIMESTAMP '2026-10-09 15:46:00' AND o.created_at<TIMESTAMP '2026-10-16 15:46:00' THEN 'PRE' END w
 FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.partition_date>='2026-10-08' AND TRY_CAST(o.server_id AS INTEGER) IN ({srv}) AND o.iap_id NOT IN ({P}))
SELECT o.iap_id, max(d.iap_id_name) name, round(sum(CASE WHEN w='D0' THEN pay_price ELSE 0 END),0) d0, round(sum(CASE WHEN w='PRE' THEN pay_price ELSE 0 END)/7,0) pre_avg,
  count(distinct CASE WHEN w='D0' THEN o.user_id END) d0_users
FROM o LEFT JOIN v1090.dim_iap d ON o.iap_id=d.iap_id WHERE w IS NOT NULL GROUP BY 1 ORDER BY d0-pre_avg DESC LIMIT 15"""
for x in execute_sql(q,'TRINO_HF'): print(x['iap_id'],str(x['name'])[:30],'D0 $%s'%x['d0'],'节前日均 $%s'%x['pre_avg'],'D0人数',x['d0_users'])
