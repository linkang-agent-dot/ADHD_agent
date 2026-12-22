"""Restore pre-session server outputs only; never swap shared Unity assemblies."""
from pathlib import Path
import sys,json,hashlib,shutil,psutil,datetime
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';P=Path('D:/X3SlotControlled_20261109');M=Path('C:/x3-project')
assert json.loads((P/'restored.json').read_text(encoding='utf-8'))['verified']
for process in psutil.process_iter(['name','exe']):
 try:
  n=process.info['name'] or '';e=process.info['exe']
  assert not(any(n.startswith(t) for t in ['CenterServer','GameServer','MapServer']) and e and Path(e).is_relative_to(M/'server')),'Local server still running'
 except(psutil.NoSuchProcess,psutil.AccessDenied):pass
rows=json.loads((D/'编译输出原像.json').read_text(encoding='utf-8'));server=[r for r in rows if r['path'].startswith('server/')]
assert server
for r in server:
 source=P/'runtime_original'/r['path'];assert hashlib.sha256(source.read_bytes()).hexdigest()==r['sha256']
for r in server:
 dest=M/r['path'];assert dest.resolve().is_relative_to(M/'server');shutil.copy2(P/'runtime_original'/r['path'],dest)
for r in server:assert hashlib.sha256((M/r['path']).read_bytes()).hexdigest()==r['sha256']
receipt={'at':datetime.datetime.now().astimezone().isoformat(),'server_original_files_restored':len(server),'original_client_dlls_not_copied':True,'new_ignored_build_outputs_not_deleted':True,'files':server}
(D/'服务端原编译输出_还原回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print('Server original files restored:',len(server),'client assemblies untouched',flush=True)
