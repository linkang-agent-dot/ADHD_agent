"""Collect verified recovery output and restore only missing identical original archives."""
import argparse,json,subprocess,hashlib,shutil
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
ap=argparse.ArgumentParser();ap.add_argument('--job',required=True);ap.add_argument('--input',type=Path,required=True);a=ap.parse_args();awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe');DATA=Path('D:/CompetitorRender/SSCity_01a1f316_20261120');budget=2*sum(r['expected_archive']['bytes'] for r in read(a.input/'plan.json')['records'])+64*2**20;assert shutil.disk_usage('D:/').free>=5*2**30+budget,'D requires5GiB plus recovery download/retained-copy budget';d=DATA/'恢复作业'/a.job;d.mkdir(parents=True,exist_ok=True)
def call(*args):return subprocess.check_output([awm,*args],encoding='utf-8',errors='replace')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(4*2**20),b''):h.update(b)
 return h.hexdigest()
status=json.loads(call('status',a.job,'--json'));verify=json.loads(call('verify',a.job,'--dir',str(a.input),'--no-git','--json'));assert status['state']=='passed' and verify['matches']
for name,v in [('job_status.json',status),('source_verify.json',verify)]: (d/name).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
(d/'job.log').write_text(call('logs',a.job),encoding='utf-8')
(d/'fetch.log').write_text(call('fetch',a.job,'--to',str(d)),encoding='utf-8')
result=read(d/'out/recovery.json');plan=read(a.input/'plan.json');byid={r['id']:r for r in plan['records']};restored=[];mapfile=A/'原帧同SHA恢复路径.json';redirects=read(mapfile) if mapfile.is_file() else {'records':{}}
for row in result['records']:
 if not row['recovered_exact_ZIP']:continue
 source=d/'out'/row['id']/'native_frames.zip';expected=byid[row['id']]['expected_archive'];original=Path(expected['path']).resolve();assert original.is_relative_to(E.resolve()) and original.name=='native_frames.zip';dest=DATA/'原帧恢复'/expected['sha256']/'native_frames.zip';assert source.stat().st_size==expected['bytes'] and sha(source)==expected['sha256']
 if dest.exists():assert dest.stat().st_size==expected['bytes'] and sha(dest)==expected['sha256']
 else:dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,dest)
 assert sha(dest)==expected['sha256'];entry={'id':row['id'],'original_expected_path':str(original),'path':str(dest),'bytes':expected['bytes'],'sha256':expected['sha256'],'recovery_job':a.job};restored.append(entry);redirects['records'][str(original)]=entry
redirects.update(at=datetime.now().astimezone().isoformat(),new_files_on_E=False,new_appearance_count=0);mapfile.write_text(json.dumps(redirects,ensure_ascii=False,indent=2),encoding='utf-8')
rootfile=A/'manifest.json';root=read(rootfile)
for row in root['records']:
 info=row.get('original_frames',{});entry=redirects['records'].get(str(Path(info['path']).resolve())) if info.get('path') else None
 if entry:assert info['sha256']==entry['sha256'] and info['bytes']==entry['bytes'];info['path']=entry['path']
rootfile.write_text(json.dumps(root,ensure_ascii=False,indent=2),encoding='utf-8')
receipt={'at':datetime.now().astimezone().isoformat(),'job':a.job,'input_matches':True,'restored_count':len(restored),'restored':restored,'source_workspaces_read_only':True,'original_frozen_manifest_or_media_SHA_modified':False,'current_root_paths_only_updated':True,'new_files_on_E':False,'new_appearance_count':0,'PNG_rerendered':False,'path_redirects':str(mapfile)}
(d/'恢复回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'receipt':str(d/'恢复回执.json'),'restored_count':len(restored),'ids':[r['id'] for r in restored]},ensure_ascii=False))
