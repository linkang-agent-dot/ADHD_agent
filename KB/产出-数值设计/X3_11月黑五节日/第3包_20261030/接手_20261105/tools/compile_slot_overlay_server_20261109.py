"""Compile shared candidate server sources in own WT, then restore exact own sources."""
from pathlib import Path
import json,subprocess,hashlib,shutil
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';P=Path('D:/X3SlotControlled_20261109');W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
assert subprocess.check_output(['git','-C',str(W),'branch','--show-current']).decode().strip()=='feature/bf-slot-v1-df-20261105'
frozen=json.loads((D/'接入候选编译.json').read_text(encoding='utf-8'))
changed=[]
for path,meta in frozen['source_files'].items():
 if not path.endswith('.cs') or not path.startswith(('server/','client/Assets/Scripts/CSShared/','client/Assets/Scripts/CSSharedHotfix/')):continue
 src=Path(meta['source']);dst=W/path
 assert src.is_file() and hashlib.sha256(src.read_bytes()).hexdigest()==meta['sha256'],path
 assert dst.is_file(),('do not create unowned/new WT paths',path)
 data=src.read_bytes();before=dst.read_bytes()
 if before==data:continue
 backup=P/'own_WT_compile_original'/path
 if backup.exists():assert backup.read_bytes()==before,'WT was not restored: '+path
 else:backup.parent.mkdir(parents=True,exist_ok=True);backup.write_bytes(before)
 changed.append({'path':path,'before_sha256':hashlib.sha256(before).hexdigest(),'after_sha256':meta['sha256'],'source':str(src)})
receipt={'files':changed,'commands':[],'shared_main_written':False,'own_WT_sources_restored':False}
report=D/'接入候选_服务端编译.json'
if report.exists():shutil.copyfile(report,D/'接入候选_服务端编译_attempt1.json')
report.write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
try:
 for row in changed:shutil.copyfile(row['source'],W/row['path'])
 for name in ['CenterServer.Hotfix','GameServer.Hotfix','MapServer.Hotfix']:
  cmd=['dotnet','build',name+'/'+name+'.csproj','--nologo','-v:minimal']
  log=D/('接入候选_'+name+'.log')
  if log.exists():shutil.copyfile(log,log.with_suffix('.attempt1.log'))
  with log.open('wb') as stream:p=subprocess.run(cmd,cwd=W/'server',stdout=stream,stderr=subprocess.STDOUT)
  receipt['commands'].append({'command':cmd,'exit':p.returncode,'log':str(log)})
  report.write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(name,p.returncode,flush=True)
  if p.returncode:raise SystemExit(p.returncode)
finally:
 for row in changed:
  dst=W/row['path'];assert hashlib.sha256(dst.read_bytes()).hexdigest()==row['after_sha256'],'Concurrent WT edit; do not overwrite '+row['path']
  shutil.copyfile(P/'own_WT_compile_original'/row['path'],dst)
  assert hashlib.sha256(dst.read_bytes()).hexdigest()==row['before_sha256']
 receipt['own_WT_sources_restored']=True;report.write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print('SERVER_CANDIDATE_COMPILED_OWN_WT_RESTORED',len(changed),flush=True)
