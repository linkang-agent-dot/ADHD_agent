import sys
sys.dont_write_bytecode=True
import pathlib,json,datetime as dt,re,collections,concurrent.futures,importlib.util,threading
R=pathlib.Path(__file__).parent;TZ=dt.timezone(dt.timedelta(hours=8));NOW=dt.datetime.now(TZ);SINCE=NOW-dt.timedelta(hours=72)
def save(n,d):(R/n).write_text(json.dumps(d,ensure_ascii=False,indent=2,default=str)+'\n',encoding='utf-8')
def plain(x):return re.sub('<[^>]*>',' ',x or '').strip()
def stamp(x):return dt.datetime.fromtimestamp(x/1000,TZ).isoformat() if isinstance(x,(int,float)) else None
pages=[json.loads(p.read_text(encoding='utf-8')) for p in sorted(R.glob('page_[0-9][0-9].json'))]
allrows=[r for p in pages for r in p['rows']];unique={r['id']:r for r in reversed(allrows)}
statepath=pathlib.Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029\上线行为持续监控\bugs_state.json')
known={r['ticket_id']:r for r in json.loads(statepath.read_text(encoding='utf-8'))['records']}
closed={'SOLVED','COMPLETED','CLOSED'}
KW=re.compile(r"bug|error|not work|doesn.t work|can.t|cannot|unable|missing|disappear|stuck|didn.t (?:receive|get)|not (?:received|count|credit)|ошиб|не (?:работ|могу|получ|засчит|начисл)|пропал|исчез|завис|不能|无法|不显示|没收到|未收到|异常|消失|卡住|不计|錯誤|無法|消失|ne fonctionne|impossible|erreur|nicht|fehler|errore|non funziona|nie (?:mog|działa)|ошибка",re.I)
short=[];skip=[]
for tid,t in unique.items():
 assert str(t.get('gameId'))=='1090','Cross-game response'
 tags=t.get('tags') or [];tagtext=' '.join(str(x.get('firstLevelTag') or '')+'/'+str(x.get('secondLevelTag') or '') for x in tags)
 bug='bug' in tagtext.lower();recent=(t.get('updatedAt') or t.get('createdAt') or 0)>=int(SINCE.timestamp()*1000);open_=t.get('status') not in closed
 last=t.get('lastChatMessage') or {};lastplayer=last.get('sender') not in ['SYSTEM','CUSTOMER','AI',None] and last.get('messageType')=='CHAT_MESSAGE'
 lasttext=plain(last.get('content'))+' '+' '.join(x.get('translateContent') or '' for x in last.get('translateDetails') or [])
 reasons=[]
 if bug and recent:reasons.append('BUG/suspectedBUG tag and updated within72h')
 if bug and open_:reasons.append('BUG/suspectedBUG tag and not closed, including older')
 if recent and lastplayer and KW.search(lasttext):reasons.append('recent visible player last-message anomaly keyword')
 if tid in known:reasons.append('known8 secondary-issue review only')
 if reasons:short.append({'ticketId':tid,'reasons':reasons,'known8':tid in known,'metadata':t})
 else:skip.append({'ticketId':tid,'bug_tag':bug,'recent':recent,'open':open_})
for tid,t in known.items():
 if tid not in unique:short.append({'ticketId':tid,'reasons':['known8 secondary-issue review only, absent bounded list'],'known8':True,'metadata':{'id':tid,'status':t.get('aics_status'),'deviceInfo':{'userId':t.get('user_id'),'serverId':t.get('server_id')},'gameId':'1090'},'cached_source':t})
short.sort(key=lambda x:(not(x['metadata'].get('status') not in closed),-(x['metadata'].get('updatedAt') or 0)))
save('shortlist.json',{'selected_at':NOW.isoformat(),'recent_since':SINCE.isoformat(),'metadata_rows':len(allrows),'unique_tickets':len(unique),'selected':short,'not_selected':skip,'known8_ids':list(known),'rules':'No festival filter. BUG labels only shortlist; also direct visible player anomaly keywords. Known8 only inspect separate secondary issues, never recast main regatta cases as new.'})
print('SHORTLIST',len(short),'known8',sum(x['known8'] for x in short),'new',sum(not x['known8'] for x in short),flush=True)
spec=importlib.util.spec_from_file_location('adapter',r'C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029\上线行为持续监控\bug_monitor.py');adapter=importlib.util.module_from_spec(spec);spec.loader.exec_module(adapter);old=adapter.existing_module()
msgdir=R/'messages';msgdir.mkdir(exist_ok=True);done=0;lock=threading.Lock()
def one(entry):
 global done
 tid=entry['ticketId'];out=msgdir/(tid+'.json')
 if out.exists():return
 try:
  rows=old.ark('/ticket-chat/ticket-message-all?ticketId='+tid)
  out.write_text(json.dumps({'ticketId':tid,'queried_at':dt.datetime.now(TZ).isoformat(),'messages':rows},ensure_ascii=False,indent=2),encoding='utf-8')
  with lock:
   done+=1
   if done%10==0 or done==len(short):print('MESSAGES',done,'/',len(short),flush=True)
 except Exception as e:
  (msgdir/(tid+'_error.json')).write_text(json.dumps({'ticketId':tid,'error':type(e).__name__,'message':str(e)},ensure_ascii=False,indent=2),encoding='utf-8')
  print('FETCH_ERROR',tid,type(e).__name__,flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 for f in concurrent.futures.as_completed([pool.submit(one,e) for e in short]):f.result()
