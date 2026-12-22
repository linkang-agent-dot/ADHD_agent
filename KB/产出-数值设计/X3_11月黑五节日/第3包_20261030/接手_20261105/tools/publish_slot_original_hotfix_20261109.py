"""Restore runtime hotfix copies through official post-build, using original binaries."""
from pathlib import Path
import json,sys,subprocess,hashlib,psutil,shutil
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';M=Path('C:/x3-project');P=Path('D:/X3SlotControlled_20261109')
for p in psutil.process_iter(['name','exe']):
 try:
  n=p.info['name'] or '';e=p.info['exe'];assert not(any(n.startswith(t) for t in ['CenterServer','GameServer','MapServer']) and e and Path(e).is_relative_to(M/'server')),'Server still alive'
 except(psutil.NoSuchProcess,psutil.AccessDenied):pass
original={r['path']:r['sha256'] for r in json.loads((D/'编译输出原像.json').read_text(encoding='utf-8'))};receipts=[]
for name in ['CenterServer.Hotfix','GameServer.Hotfix','MapServer.Hotfix']:
 for ext in ['dll','pdb']:
  rel=f'server/{name}/bin/Debug/net8.0/{name}.{ext}';assert hashlib.sha256((M/rel).read_bytes()).hexdigest()==original[rel]
 for ext in ['dll','pdb','md5.json']:
  src=M/f'server/Resource/Hotfix/Debug/{name}.{ext}';dest=P/f'postbuild_residual_backup/{name}.{ext}';assert not dest.exists();dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dest)
 result=subprocess.run([sys.executable,'-X','utf8',str(M/'server/build.py'),str(M/'server'/name),'Debug',str(M/'server'/name/'bin/Debug/net8.0'),name],cwd=M/'server',capture_output=True)
 log=D/(name+'_原像postbuild.log');log.write_bytes(result.stdout+result.stderr);assert result.returncode==0,str(log)
 for ext in ['dll','pdb']:
  rel=f'server/{name}/bin/Debug/net8.0/{name}.{ext}';target=M/f'server/Resource/Hotfix/Debug/{name}.{ext}';assert hashlib.sha256(target.read_bytes()).hexdigest()==original[rel]
 receipts.append({'name':name,'official_postbuild_exit':0,'runtime_dll_pdb_equal_original_bin':True,'log':str(log)})
(D/'原像Hotfix运行目录_修复回执.json').write_text(json.dumps(receipts,ensure_ascii=False,indent=2),encoding='utf-8');print('3 original hotfix outputs published by official post-build',flush=True)
