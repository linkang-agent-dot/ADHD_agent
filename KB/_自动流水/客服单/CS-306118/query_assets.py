import sys,json,requests,datetime
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8');sys.path.insert(0,r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts');from _datain_api import execute_sql
p=Path(r'C:\ADHD_agent\KB\_自动流水\客服单\CS-306118/evidence');qs={
'currency_history':"SELECT created_at, server_id, asset_id, change_type, change_count, balance, reason_id, reason_sub_id FROM v1090.ods_user_asset WHERE user_id='1022870' AND partition_date>='2026-10-30' AND asset_id IN ('Item_1215','Item_1218','Item_1214','Item_1217') ORDER BY created_at DESC LIMIT 5000",
'recycle_credit':"SELECT created_at, server_id, asset_id, change_type, change_count, balance, reason_id, reason_sub_id FROM v1090.ods_user_asset WHERE user_id='1022870' AND partition_date BETWEEN '2026-11-06' AND '2026-11-09' AND reason_id IN ('item_op_activity_close_item_recycle','item_op_activity_close_item_recycle_replace') ORDER BY created_at",
'latest_snapshot':"SELECT * FROM v1090.dl_active_user_asset_balance_d WHERE user_id='1022870' AND partition_date>='2026-11-18' AND asset_id IN ('Item_1215','Item_1218') ORDER BY partition_date DESC LIMIT 20"}
def run(k,sql):
 (p/(k+'.sql')).write_text(sql,encoding='utf-8');d=execute_sql(sql,'TRINO_HF');(p/(k+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2,default=str),encoding='utf-8');print(k,'shape',type(d).__name__,'result',json.dumps(d,ensure_ascii=False,default=str)[:14000],flush=True)
with ThreadPoolExecutor(max_workers=3) as e:
 futures=[e.submit(run,k,v) for k,v in qs.items()]
 for f in futures:
  try:f.result()
  except Exception as ex:print('QUERY_ERROR',str(ex),flush=True)
