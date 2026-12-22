"""Read-only Datain preparation/SQL runner; saves each job and never writes game files."""
from pathlib import Path
import argparse,datetime,json,os,re,subprocess,sys,winreg
sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).resolve().parents[1];O=R/'养成宝箱投放实证_2131';O.mkdir(exist_ok=True)
S=Path('C:/ADHD_agent/.agents/skills/ai-to-sql/scripts');assert S.exists()
if not os.environ.get('DATAIN_API_KEY'):
 try:
  with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as key:os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(key,'DATAIN_API_KEY')[0]
 except FileNotFoundError:pass
assert os.environ.get('DATAIN_API_KEY'),'DATAIN_API_KEY unavailable in process/User environment'
sys.path.insert(0,str(S))
from get_game_info import get_game_info
from query_trino import execute_sql
def clean(x):return str(x).replace(os.environ['DATAIN_API_KEY'],'[REDACTED]')
def save(path,data):path.write_text(json.dumps(data,ensure_ascii=False,indent=2,default=str)+'\n',encoding='utf-8')
p=argparse.ArgumentParser();p.add_argument('--prepare',action='store_true');p.add_argument('--job');p.add_argument('--sql-file');p.add_argument('--result-dir');a=p.parse_args()
if a.prepare:
 try:info=get_game_info()
 except Exception as e:
  failure={'at':datetime.datetime.now().astimezone().isoformat(),'ok':False,'phase':'permissions','error':clean(e)};save(O/('权限失败_'+datetime.datetime.now().strftime('%H%M%S')+'.json'),failure);print(json.dumps(failure,ensure_ascii=False));sys.exit(1)
 save(O/'权限与游戏.json',info)
 assert 1090 in info['game_cds'] and any(g['game_cd']==1090 and g['datasource']=='TRINO_HF' for g in info['games'])
 args=[sys.executable,'-X','utf8',str(S/'rag_search.py'),'--query','X3 道具获得 发放 资产 change_count reason_id 持有 balance','--game_cd','1090','--source','metrics','--top_n','3']
 q=subprocess.run(args,capture_output=True);raw=clean(q.stdout.decode('utf-8',errors='replace'));(O/'指标参考检索.json').write_text(raw,encoding='utf-8')
 print(json.dumps({'game1090':'TRINO_HF','full_access':info['full_access'],'rag_returncode':q.returncode,'saved':str(O)},ensure_ascii=False));sys.exit(0)
assert a.job and re.fullmatch(r'[A-Za-z0-9_-]+',a.job) and a.sql_file
assert (O/'权限与游戏.json').exists(),'run --prepare first'
sql=Path(a.sql_file).read_text(encoding='utf-8-sig');assert re.match(r'\s*(SELECT|WITH|SHOW|DESCRIBE|EXPLAIN)\b',sql,re.I)
record={'queried_at':datetime.datetime.now().astimezone().isoformat(),'datasource':'TRINO_HF','sql':sql,'limit':10000}
try:
 record['result']=execute_sql(sql,limit=10000,datasource='TRINO_HF');record['ok']=True
 assert record['result']['row_count']<10000,'possible result truncation'
except Exception as e:record.update(ok=False,error=clean(e))
target=Path(a.result_dir) if a.result_dir else O;target.mkdir(parents=True,exist_ok=True)
record['permissions_source']=str(O/'权限与游戏.json');save(target/(a.job+'.json'),record)
print(json.dumps({'job':a.job,'ok':record['ok'],'rows':record.get('result',{}).get('row_count'),'data':record.get('result',{}).get('data',[])[:18],'error':record.get('error')},ensure_ascii=False,default=str))
