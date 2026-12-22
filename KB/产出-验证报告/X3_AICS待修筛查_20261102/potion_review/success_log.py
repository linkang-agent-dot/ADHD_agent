import pathlib,sys,importlib.util,datetime as dt
sys.dont_write_bytecode=True;sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path(__file__).resolve().parent;B=pathlib.Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029')
s=importlib.util.spec_from_file_location('verify',B/'20261030_正式池故障排查'/'post_hotfix_verify.py');v=importlib.util.module_from_spec(s);s.loader.exec_module(v)
q='{env="prod",type="app/v1",module="PlayService",serverid="2940"} |= "2874315" |= "ManufactureMeta"'
r=v.logs(q,dt.datetime.fromisoformat('2026-11-01T19:32:00+08:00'),dt.datetime.fromisoformat('2026-11-01T19:40:00+08:00'),R/'success_requests.json')
print('success_requests',len(r));print('\n'.join(x['timestamp']+' '+x['line'] for x in r if '10055' in x['line']))
