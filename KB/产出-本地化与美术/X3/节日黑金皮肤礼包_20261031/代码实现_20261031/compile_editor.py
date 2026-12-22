"""Compile the prefab authoring tool without reloading the shared Editor."""
from pathlib import Path
import subprocess,json,hashlib
R=Path(__file__).resolve().parent
MAIN=Path('C:/x3-project/client')
OUT=Path('E:/BlackGoldSkinPackCode_20261031')
source=Path('C:/x3p-wt-blackgold-skinpack-20261031/client/Assets/GameMainLogicEditor/Tools/BlackGoldSkinPackBuilder.cs')
original=MAIN/'Library/Bee/artifacts/1900b0aE.dag/GameMainLogic.Editor.rsp'
lines=original.read_text(encoding='utf-8-sig').splitlines()
for i,line in enumerate(lines):
    if line.startswith('-out:'):lines[i]=f'-out:"{OUT}/GameMainLogic.Editor.dll"'
    elif line.startswith('-refout:'):lines[i]=f'-refout:"{OUT}/GameMainLogic.Editor.ref.dll"'
lines.append('"'+source.as_posix()+'"')
rsp=OUT/'GameMainLogic.Editor.rsp';rsp.write_text('\n'.join(lines),encoding='utf8')
unity=Path('C:/Program Files/Unity/Hub/Editor/2022.3.61f1c1/Editor/Data')
p=subprocess.run([str(unity/'NetCoreRuntime/dotnet.exe'),str(unity/'DotNetSdkRoslyn/csc.dll'),'@'+str(rsp)],cwd=MAIN,capture_output=True,encoding='utf8',errors='replace')
log=p.stdout+p.stderr;(R/'工具编译.log').write_text(log,encoding='utf8')
report={'exit_code':p.returncode,'errors':[s for s in log.splitlines() if 'error ' in s],
 'source':str(source),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
 'scope':'full GameMainLogic.Editor compilation, original response file plus isolated builder; no shared Editor reload'}
(R/'工具编译.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(report,ensure_ascii=False));raise SystemExit(p.returncode)
