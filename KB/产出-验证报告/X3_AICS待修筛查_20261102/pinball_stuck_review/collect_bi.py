import sys,os,pathlib,json,datetime,winreg
sys.stdout.reconfigure(encoding='utf-8');sys.dont_write_bytecode=True
sys.path.insert(0,r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts')
from get_game_info import get_game_info
from rag_search import search_metrics
from _datain_api import execute_sql
R=pathlib.Path(__file__).resolve().parent
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(k,'DATAIN_API_KEY')[0]
def save(n,x):
 (R/(n+'.json')).write_text(json.dumps(x,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
def q(n,sql):
 (R/(n+'.sql')).write_text(sql,encoding='utf-8')
 try:
  rows=execute_sql(sql,'TRINO_HF');save(n,{'at':datetime.datetime.now().astimezone().isoformat(),'sql':sql,'rows':rows});print(n,len(rows),flush=True)
 except Exception as e:save(n,{'error':str(e),'sql':sql});print(n,str(e)[:350],flush=True)
if sys.argv[1]=='init':
 info=get_game_info();save('bi_permissions',info);print('X3', [x for x in info['games'] if x['game_cd']==1090],flush=True)
 try:save('bi_metric_reference',search_metrics('玩家 资产变动 活动奖励 弹珠',['1090'],3));print('metrics saved',flush=True)
 except Exception as e:save('bi_metric_reference',{'error':str(e)});print('metrics error',str(e)[:200],flush=True)
 q('bi_asset_columns','SHOW COLUMNS FROM v1090.ods_user_asset')
 q('bi_activity_columns','SHOW COLUMNS FROM v1090.ods_user_activity')
elif sys.argv[1]=='player':
 w="partition_date='2026-10-31' AND user_id='2077865' AND created_at>=TIMESTAMP '2026-10-31 08:20:00' AND created_at<TIMESTAMP '2026-10-31 12:40:00'"
 q('bi_marble_assets',"SELECT created_at_str,server_id,user_id,asset_id,change_type,change_count,balance,reason_id,reason_sub_id,session_id FROM v1090.ods_user_asset WHERE "+w+" AND (asset_id IN ('Item_1214','Item_1215','1214','1215') OR lower(reason_id) LIKE '%marble%') ORDER BY created_at LIMIT 1000")
 q('bi_marble_activity_type17',"SELECT created_at_str,server_id,user_id,activity_id,activity_type,attribute1,session_id FROM v1090.ods_user_activity WHERE "+w+" AND activity_type='17' ORDER BY created_at LIMIT 200")
