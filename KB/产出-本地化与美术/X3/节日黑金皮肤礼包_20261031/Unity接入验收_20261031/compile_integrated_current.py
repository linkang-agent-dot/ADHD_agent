"""Compile the current integrated sources with the Editor's current response files; outputs isolated."""
from pathlib import Path
import sys,json,hashlib,subprocess,datetime
r=Path(__file__).parent;main=Path(r'C:\x3-project\client');o=Path(r'E:\X3BlackGoldAcceptance_20261031\compile_final_1612');o.mkdir(parents=True,exist_ok=False)
u=Path(r'C:\Program Files\Unity\Hub\Editor\2022.3.61f1c1\Editor\Data')
rels=['Assets/Scripts/UI/Package/UIBlackGoldSkinPack.cs','Assets/GameMainLogicEditor/Tools/BlackGoldSkinPackBuilder.cs','Assets/Scripts/CSShared/Game/Const/GiftConst.cs','Assets/Scripts/Entity/Player/Activity/ActivityMeta.cs','Assets/Scripts/Entity/Player/Gift/GiftMeta.cs','Assets/Scripts/UI/Actv/UIActvMainPanel.cs']
hashes={str(main/x):hashlib.sha256((main/x).read_bytes()).hexdigest() for x in rels};reports=[]
for name in ['GameMainLogic','GameMainLogic.Editor']:
 matches=list((main/'Library/Bee/artifacts').glob('*.dag/'+name+'.rsp'));assert len(matches)==1,matches;p=matches[0];lines=p.read_text(encoding='utf-8-sig').splitlines()
 if name=='GameMainLogic':assert any('UIBlackGoldSkinPack.cs' in x for x in lines),'new UI missing from actual rsp'
 for i,s in enumerate(lines):
  if s.startswith('-out:'):lines[i]=f'-out:"{o}/{name}.dll"'
  elif s.startswith('-refout:'):lines[i]=f'-refout:"{o}/{name}.ref.dll"'
 rsp=o/(name+'.rsp');rsp.write_text('\n'.join(lines),encoding='utf-8')
 cp=subprocess.run([str(u/'NetCoreRuntime/dotnet.exe'),str(u/'DotNetSdkRoslyn/csc.dll'),'@'+str(rsp)],cwd=main,capture_output=True);log=(cp.stdout+cp.stderr).decode('utf-8','replace');lp=r/(name+'_最终编译.log');lp.write_text(log,encoding='utf-8');reports.append({'assembly':name,'exit_code':cp.returncode,'errors':[x for x in log.splitlines() if 'error ' in x],'log':str(lp),'source_rsp_sha256':hashlib.sha256(p.read_bytes()).hexdigest()});print(name,cp.returncode,flush=True)
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in hashes.items())
report={'at':datetime.datetime.now().astimezone().isoformat(),'source_hashes':hashes,'scope':'complete current integrated Editor baseline, outputs isolated, not remote branch build','results':reports};(r/'最终源编译.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');sys.exit(0 if all(x['exit_code']==0 for x in reports) else 1)
