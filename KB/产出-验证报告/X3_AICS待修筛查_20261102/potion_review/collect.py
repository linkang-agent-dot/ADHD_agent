import pathlib,json,os,sys,datetime as dt,importlib.util,concurrent.futures,winreg
sys.dont_write_bytecode=True;sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path(__file__).resolve().parent
BASE=pathlib.Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029')
def mod(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
m=mod('monitor',BASE/'上线行为持续监控'/'monitor.py');v=mod('verify',BASE/'20261030_正式池故障排查'/'post_hotfix_verify.py')
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(k,'DATAIN_API_KEY')[0]
def assets():
 sql="SELECT created_at_str,server_id,user_id,asset_id,change_type,change_count,balance,reason_id,reason_sub_id,attribute1 FROM v1090.ods_user_asset WHERE partition_date='2026-11-01' AND user_id='2874315' AND asset_id IN ('Item_10050','Item_10055','Item_4015') ORDER BY created_at"
 (R/'player_assets.sql').write_text(sql,encoding='utf-8');r=m.query('player_assets',sql,R);print('assets',len(r),json.dumps(r[-4:],ensure_ascii=False),flush=True)
def logs():
 q='{env="prod",type="app/v1",module="PlayService",serverid="2940"} |= "2874315" |~ "ManufactureMeta|StorageMeta.*(Lock|Unlock)"'
 b=dt.datetime.fromisoformat('2026-11-01T18:00:00+08:00');e=dt.datetime.fromisoformat('2026-11-01T19:15:00+08:00')
 r=v.logs(q,b,e,R/'craft_requests.json');print('craft_requests',len(r),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as p:
 for f in concurrent.futures.as_completed([p.submit(assets),p.submit(logs)]):f.result()
