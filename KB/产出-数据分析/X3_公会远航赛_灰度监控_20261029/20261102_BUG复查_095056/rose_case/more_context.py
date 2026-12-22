import sys,pathlib,subprocess,json,datetime as dt,importlib.util
sys.dont_write_bytecode=True;sys.stdout.reconfigure(encoding='utf-8');root=pathlib.Path(r'D:\CodexEvidence\X3_Regatta\20261102_BUG复查_095056\rose_case');repo=r'C:\x3-project';ref=json.loads((root/'source_manifest.json').read_text(encoding='utf8'))[0]['ref']
paths=['server/GameServer.Hotfix/PlayerMeta/TriggerMeta.cs','server/GameServer.Hotfix/Condition/Handlers/BuiltinConditionHandlers.cs']
for p in paths:(root/'source'/pathlib.Path(p).name).write_bytes(subprocess.check_output(['git','-C',repo,'show',ref+':'+p]))
for name in ['TaskType__TaskType.tsv','Item__Item.tsv']:
 print(name)
 for i,l in enumerate((root/'source'/name).read_text(encoding='utf-8-sig').splitlines()):
  c=l.split('\t')
  if c[0] in ['800','1022','1020','140033']:print(i+1,repr(c[:30]))
spec=importlib.util.spec_from_file_location('v',pathlib.Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029\20261030_正式池故障排查\post_hotfix_verify.py'));v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
q='{env="prod",type="app/v1",module="PlayService",serverid="2660"} |= "2599280"'
r=v.logs(q,dt.datetime.fromisoformat('2026-11-02T02:50:20+08:00'),dt.datetime.fromisoformat('2026-11-02T02:52:40+08:00'),root/'accept_draw_context.json');print('context rows',len(r),flush=True)
