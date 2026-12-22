import datetime as dt,importlib.util,json,pathlib,sys
root=pathlib.Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029\20261101_BUG复查_105335\3953')
spec=importlib.util.spec_from_file_location('v',root.parents[1]/'20261030_正式池故障排查'/'post_hotfix_verify.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
queries=[('first_accept_context','2026-10-30T13:03:40+08:00','2026-10-30T13:05:00+08:00','{env="prod",type="app/v1",module="PlayService",serverid="2660"} |= "2599280"'),('recent_reject','2026-11-01T04:55:00+08:00','2026-11-01T04:59:00+08:00','{env="prod",type="app/v1",module="PlayService",serverid="2660"} |~ "1017266|GuildRegattaTaskOpAck|GuildRegattaTaskRewardAck|GuildRegattaTaskNotFound"'),('first_errors','2026-10-30T13:03:40+08:00','2026-10-30T13:05:00+08:00','{env="prod",type="app/v1",module="PlayService",serverid="2660",level=~"warn|warning|error"}'),('recent_player_errors','2026-11-01T04:54:00+08:00','2026-11-01T04:59:00+08:00','{env="prod",type="app/v1",module="PlayService",serverid="2660"} |= "2599280" |~ "(?i)ActivityMeta|GuildRegatta|error|Exception|errCode"')]
for name,b,e,q in queries:
 rows=v.logs(q,dt.datetime.fromisoformat(b),dt.datetime.fromisoformat(e),root/(name+'.json'));print(name,len(rows),flush=True)
parsed=[]
for file in root.glob('*bi_focused.json'):
 for row in json.loads(file.read_text(encoding='utf8'))['rows']:
  line=row['line'];start=line.find('{')
  if start<0: continue
  payload,_=json.JSONDecoder().raw_decode(line[start:]);fields=line.split('|')
  if str(payload.get('activityCfgID'))!='109401' or fields[4]!='2599280':continue
  parsed.append({'timestamp':row['timestamp'],'server':fields[2],'activityId':fields[9],'activityType':fields[10],'payload':payload})
v.save(root/'parsed_bi.json',parsed)
