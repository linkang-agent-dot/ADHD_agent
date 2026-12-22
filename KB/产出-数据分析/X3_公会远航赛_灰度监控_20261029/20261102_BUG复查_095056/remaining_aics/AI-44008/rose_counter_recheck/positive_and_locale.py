import pathlib,subprocess,json,csv,io,hashlib,importlib.util,os,sys,datetime as dt,concurrent.futures
sys.dont_write_bytecode=True;sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path(__file__).resolve().parent;BASE=R.parents[3];REF='4cdbb11f1114365b904bd557a05d15209e4e597b'
def save(n,v):(R/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p='gdconfig/tsv/i18n/Text__Text.tsv';b=subprocess.check_output(['git','-C',r'C:\x3-project','show',REF+':'+p]);data=list(csv.reader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'))
keys={'TXT_TaskType_EventTxt_800','TXT_TaskType_EventTxt2_800','TXT_TaskType_EventTxt_440','TXT_TaskType_EventTxt2_440','TXT_Item_Name_1022','TXT_Item_Name_1037','TXT_Item_Name_140033'}
selected=[]
for num,row in enumerate(data,1):
 if len(row)>11 and (set(row[0].split('|'))&keys or row[3] in ['累计约会抽卡{0}次','累计使用{0}个{1}','使用{0}个{1}','永生玫瑰','浪漫玫瑰','同游票']):
  selected.append({'row':num,'keys':row[0],'cn':row[3],'en':row[4],'ru':row[11]})
save('locale_semantics.json',{'ref':REF,'path':p,'source_sha256':hashlib.sha256(b).hexdigest(),'column_indexes':{'key':0,'cn':3,'en':4,'ru':11},'rows':selected})
print('locale',json.dumps([{**r,'keys':r['keys'][:240]} for r in selected],ensure_ascii=False),flush=True)
def mod(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
m=mod('monitor',BASE/'上线行为持续监控'/'monitor.py');v=mod('verify',BASE/'20261030_正式池故障排查'/'post_hotfix_verify.py')
import winreg
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(k,'DATAIN_API_KEY')[0]
def events():
 sql="SELECT created_at_str,server_id,user_id,event_name,event_paramter FROM v1090.ods_user_event WHERE partition_date='2026-10-31' AND user_id='2595913' AND event_name='DateDrawCard' ORDER BY created_at"
 (R/'positive_date_events.sql').write_text(sql,encoding='utf-8');rs=m.query('positive_date_events',sql,R);print('positive_date_events',len(rs),json.dumps(rs[-3:],ensure_ascii=False),flush=True)
def logs():
 b=dt.datetime.fromisoformat('2026-10-31T16:00:00+08:00');e=dt.datetime.fromisoformat('2026-10-31T16:45:00+08:00')
 q='{env="prod",type="app/v1",module="PlayService",serverid="2660"} |= "2595913" |~ "GuildRegatta|DateMemoryDateReq|OnClientLoginReq"'
 rs=v.logs(q,b,e,R/'positive_requests.json');print('positive_requests',len(rs),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
 for f in concurrent.futures.as_completed([pool.submit(events),pool.submit(logs)]):f.result()
