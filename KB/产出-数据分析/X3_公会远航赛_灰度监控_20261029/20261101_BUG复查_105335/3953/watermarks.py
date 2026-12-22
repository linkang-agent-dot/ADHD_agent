import json,pathlib,sys,datetime as dt
root=pathlib.Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029\20261101_BUG复查_105335\3953')
sys.path.insert(0,r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts');from _datain_api import execute_sql
queries={'warehouse_watermark':"SELECT max(created_at_str) latest,count_if(activity_type='20') task_reward_rows FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-10-29' AND '2026-11-01' AND json_extract_scalar(attribute1,'$.activityCfgID')='109401'",'warehouse_user_watermark':"SELECT max(created_at_str) latest,count(*) activity_rows FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-10-29' AND '2026-11-01' AND user_id='2599280'"}
for name,sql in queries.items():
 rows=execute_sql(sql,'TRINO_HF');(root/(name+'.json')).write_text(json.dumps({'query':sql,'rows':rows,'queried_at':dt.datetime.now().astimezone().isoformat()},ensure_ascii=False,indent=2),encoding='utf8');print(name,rows,flush=True)
