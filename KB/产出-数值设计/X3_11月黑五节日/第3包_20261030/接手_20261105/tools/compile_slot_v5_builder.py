"""Compile the real editor builder with frozen runtime references, no Editor writes."""
from pathlib import Path
import json,subprocess,hashlib
R=Path(__file__).resolve().parents[1];D=R/'界面接手实现_20261106';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
runtime=Path('D:/X3Export/slot-v5-20261106/attempt1');assert (runtime/'GameMainLogic.dll').is_file()
managed=Path('C:/Program Files/Unity/Hub/Editor/2022.3.61f1c1/Editor/Data/Managed');assert managed.is_dir()
source=W/'client/Assets/GameMainLogicEditor/SlotMachine/SlotMachinePrefabBuilder.cs';frozen=D/'SlotMachinePrefabBuilder.cs';frozen.write_bytes(source.read_bytes())
flags=[]
for line in (runtime/'GameMainLogic.rsp').read_text(encoding='utf-8').splitlines():
 if line.endswith('.cs"') or line.startswith(('-out:','-refout:','-analyzer:','/analyzer:','-additionalfile:','/additionalfile:')):continue
 flags.append(line)
for p in managed.rglob('UnityEditor*.dll'):
 if p.parent==managed and p.name=='UnityEditor.dll':continue
 flags.append('-r:"'+str(p)+'"')
flags+=['-r:"'+str(runtime/'GameMainLogic.dll')+'"','-out:"'+str(D/'SlotMachineBuilderCheck.dll')+'"','"'+str(frozen)+'"']
rsp=D/'SlotMachineBuilderCheck.rsp';rsp.write_text('\n'.join(flags),encoding='utf-8');compiler=managed.parent/'DotNetSdkRoslyn/csc.dll';assert compiler.is_file()
cmd=['dotnet','exec',str(compiler),'@'+str(rsp)];p=subprocess.run(cmd,cwd=D,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);(D/'builder_compile.log').write_bytes(p.stdout)
receipt={'command':cmd,'exit':p.returncode,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'source_unchanged':source.read_bytes()==frozen.read_bytes(),'shared_main_written':False,'actual_Unity_build_run':False};(D/'builder_compile.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print('BUILDER COMPILE EXIT',p.returncode);print(p.stdout.decode('utf-8',errors='replace')[-3500:]);raise SystemExit(p.returncode)
