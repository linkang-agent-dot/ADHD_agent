import pathlib,json,re,collections,datetime as dt,sys
sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path(__file__).resolve().parent
BASE=pathlib.Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029\20261102_BUG复查_095056')
files=[BASE/'remaining_aics/AI-44008/rose_followup_1102/aics_latest.json',BASE/'remaining_aics/AI-44008/rose_followup_1102/diamond_refresh/aics.json']
out=[]
needle=re.compile(r'curTask|guildRegattaData|query.?player|server.?query|服务器查询|GetActivityData|FindRawAsync|tool_calls|toolCalls|function_call|functionCall|_tool|activity\.activityDict',re.I)
for f in files:
 d=json.loads(f.read_text(encoding='utf-8-sig'));msgs=d['messages'];counts=collections.Counter(x.get('sender','<none>') for x in msgs)
 fields=collections.Counter();matches=[];nonplayer=[]
 def walk(v,path):
  if isinstance(v,dict):
   for k,x in v.items():fields[path+'.'+k]+=1;walk(x,path+'.'+k)
  elif isinstance(v,list):
   for x in v:walk(x,path+'[]')
  elif isinstance(v,str):
   for m in needle.finditer(v):matches.append({'path':path,'matched':m.group(0),'context':v[max(0,m.start()-80):m.end()+160]})
 for i,x in enumerate(msgs):
  walk(x,'messages[]')
  if x.get('sender')!='PLAYER':nonplayer.append(x)
 out.append({'source':str(f),'sender_counts':dict(counts),'field_paths':dict(fields),'task_or_query_matches':matches,'non_player_messages':nonplayer})
 # Print bounded full-message context summary, not only PLAYER selections.
 print(f.parent.name,'senders',dict(counts),'query/task matches',len(matches))
 for x in nonplayer:print(x.get('sender'),x.get('messageType'),str(x.get('content',''))[:180])
inv=R.parents[1]
meta=[]
for p in inv.glob('page_*.json'):
 if p.name.endswith('_audit.json'):continue
 d=json.loads(p.read_text(encoding='utf-8-sig'))
 def find(v):
  if isinstance(v,dict):
   if any(str(v.get(k,'')) in ['6ae76dd1f46a0266109d5006','6ae748e8f46a0266109d208e'] for k in ['ticketId','id']):meta.append({'file':p.name,'record':v});return
   for x in v.values():find(x)
  elif isinstance(v,list):
   for x in v:find(x)
 find(d)
(R/'regatta_full_context_review.json').write_text(json.dumps({'reviewed_at':dt.datetime.now().astimezone().isoformat(),'message_sources':out,'ticket_metadata':meta},ensure_ascii=False,indent=2),encoding='utf-8')
print('metadata records',len(meta))
