"""Fresh server compile and existing gameplay regressions in the owner's WT."""
from pathlib import Path
import json,subprocess,hashlib,re,datetime
R=Path(__file__).resolve().parents[1];O=R/'转轮图案SymbolDKs_2128';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
f=json.loads((O/'冻结输入.json').read_text(encoding='utf-8'));started=datetime.datetime.now().astimezone().isoformat()
for p,h in f['source_sha256'].items():assert hashlib.sha256((W/p).read_bytes()).hexdigest()==h
commands=[('server_compile.log',['dotnet','build','GameServer.Hotfix/GameServer.Hotfix.csproj','-t:Compile','--no-restore','-p:UseSharedCompilation=false','-v:minimal']),('slot_tests.log',['dotnet','test','Tests.SlotMachine/Tests.SlotMachine.csproj','--no-restore','-v:minimal'])]
results=[]
for name,cmd in commands:
 with (O/name).open('wb') as stream:p=subprocess.run(cmd,cwd=W/'server',stdout=stream,stderr=subprocess.STDOUT)
 results.append({'command':cmd,'cwd':str(W/'server'),'exit_code':p.returncode,'log':str(O/name),'log_sha256':hashlib.sha256((O/name).read_bytes()).hexdigest()});print(name,'exit',p.returncode,flush=True)
 assert p.returncode==0,(name,(O/name).read_text(encoding='utf-8-sig')[-3500:])
server=(O/'server_compile.log').read_text(encoding='utf-8-sig');tests=(O/'slot_tests.log').read_text(encoding='utf-8-sig')
assert re.search(r'\b0\s+个错误',server) and not re.search(r'\berror [A-Z]+\d+',server)
assert re.search(r'通过:\s+44',tests) and re.search(r'失败:\s+0',tests)
for p,h in f['source_sha256'].items():assert hashlib.sha256((W/p).read_bytes()).hexdigest()==h
r={'started_at':started,'finished_at':datetime.datetime.now().astimezone().isoformat(),'tree':f['tree'],'source_sha256':f['source_sha256'],'commands':results,'server_errors':0,'unit_tests_passed':44,'unit_tests_failed':0,'shared_workspace_written':False,'server_started':False}
(O/'服务端编译与单测回执.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');print('SERVER_VALIDATED',f['tree'],'0 errors; tests44/0')
