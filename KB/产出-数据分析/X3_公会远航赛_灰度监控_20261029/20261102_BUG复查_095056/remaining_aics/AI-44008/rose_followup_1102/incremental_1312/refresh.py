import pathlib,json,sys,os,datetime as dt,importlib.util,winreg
sys.dont_write_bytecode=True;sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path(__file__).resolve().parent;BASE=pathlib.Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029');TZ=dt.timezone(dt.timedelta(hours=8))
s=importlib.util.spec_from_file_location('monitor',BASE/'上线行为持续监控/monitor.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(k,'DATAIN_API_KEY')[0]
def save(n,d):(R/n).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def q(n,s):
 (R/(n+'.sql')).write_text(s,encoding='utf-8');rows=m.query(n,s,R);print(n,len(rows),flush=True);return rows
wm=q('watermarks',"SELECT 'activity' source,server_id,max(created_at_str) latest FROM v1090.ods_user_activity WHERE partition_date='2026-11-02' AND server_id IN ('2660','2280') GROUP BY server_id UNION ALL SELECT 'asset',server_id,max(created_at_str) FROM v1090.ods_user_asset WHERE partition_date='2026-11-02' AND server_id IN ('2660','2280') GROUP BY server_id UNION ALL SELECT 'event',server_id,max(created_at_str) FROM v1090.ods_user_event WHERE partition_date='2026-11-02' AND server_id IN ('2660','2280') GROUP BY server_id")
print(json.dumps(wm,ensure_ascii=False),flush=True)
advanced={(x['source'],x['server_id']): bool(x['latest'] and x['latest']>='2026-11-02 12:00:00') for x in wm}
jobs=[];skipped=[]
for source in ['activity','asset','event']:
 pairs=[(srv,uid) for srv,uid in [('2660','2599280'),('2280','2086290')] if advanced.get((source,srv),False)]
 for srv,uid in [('2660','2599280'),('2280','2086290')]:
  if not advanced.get((source,srv),False):skipped.append({'source':source,'server_id':srv,'user_id':uid,'reason':'watermark_not_beyond_11_59_no_repeated_player_query'})
 if not pairs:continue
 cond=' OR '.join(f"(server_id='{srv}' AND user_id='{uid}')" for srv,uid in pairs)
 base="partition_date='2026-11-02' AND created_at_str>='2026-11-02 12:00:00' AND ("+cond+")"
 if source=='activity':sql="SELECT created_at_str,server_id,user_id,activity_id,activity_type,activity_start_time,activity_end_time,attribute1 FROM v1090.ods_user_activity WHERE "+base+" AND (activity_type='20' OR json_extract_scalar(attribute1,'$.activityCfgID')='109401') ORDER BY created_at LIMIT 300"
 elif source=='asset':sql="SELECT created_at_str,server_id,user_id,asset_id,change_type,change_count,balance,reason_id,reason_sub_id,attribute1 FROM v1090.ods_user_asset WHERE "+base+" AND asset_id IN ('Item_1022','Item_140033','Item_1002') ORDER BY created_at LIMIT 300"
 else:sql="SELECT created_at_str,server_id,user_id,event_name,event_paramter FROM v1090.ods_user_event WHERE "+base+" AND event_name='DateDrawCard' ORDER BY created_at LIMIT 300"
 rows=q(source+'_incremental',sql);assert len(rows)<300
 jobs.append({'source':source,'queried_players':[{'server_id':s,'user_id':u} for s,u in pairs],'rows':rows,'count':len(rows)})
result={'checked_at':dt.datetime.now(TZ).isoformat(),'since_bjt':'2026-11-02T12:00:00+08:00','watermarks':wm,'advanced_sources':[{'source':s,'server_id':v} for (s,v),b in advanced.items() if b],'executed_incremental_queries':jobs,'skipped':skipped,'case_status':'actual_cfg_curTask_still_not_retrieved','boundary':'新领奖只在实际出现时用于任务身份或后续恢复旁证；无记录不等于任务不存在/进度0/接取成功。没有重试Loki、新GM、旧审核流程或写业务状态。'}
save('conclusion.json',result)
(R/'结论.md').write_text('''# 13:12水位门槛增量检查

先查询两服活动、资产、事件水位，只有超过11:59的数据源才查询12:00起增量。完整水位、实际执行与跳过项目见conclusion.json。

本轮未重试Loki、未新增GM、未再读取刚核过的审核流程，未改业务。新记录不能把接取Req推成成功；没有新记录也不能证明原案非BUG。
''',encoding='utf-8')
print('COMPLETE incremental_queries',len(jobs),'incremental_rows',sum(x['count'] for x in jobs),'skipped_source_player_pairs',len(skipped),flush=True)
