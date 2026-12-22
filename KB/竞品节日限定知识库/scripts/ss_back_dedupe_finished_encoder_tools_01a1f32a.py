"""Retire only completed+fully-published encoding tool copies; keep one exact copy per SHA on D."""
import argparse,json,hashlib,os,re,shutil,stat,subprocess
from pathlib import Path
from datetime import datetime
ROOT=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120').resolve()
DROOT=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120').resolve()
KB=Path(__file__).resolve().parent.parent/'美术资产'
B=KB/'交付暂存/A主城_20261119/SS_后半_01a1f32a'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(2**20),b''):h.update(block)
 return h.hexdigest()
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='')
def safe(p):
 assert p.resolve()==p.absolute() and p.resolve().is_relative_to(ROOT)
 assert p.relative_to(ROOT).parts[0] in ['导出输入','认证输入']
 assert (p.parent.name=='tools' and p.name=='ffmpeg.exe') or (p.parent.name=='wheels' and p.name.lower().startswith(('numpy-','pillow-')) and p.suffix=='.whl')
 s=p.stat(follow_symlinks=False);assert stat.S_ISREG(s.st_mode) and not getattr(s,'st_file_attributes',0)&stat.FILE_ATTRIBUTE_REPARSE_POINT
 return s
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['plan','execute']);ap.add_argument('--out',type=Path);ap.add_argument('--plan',type=Path);ap.add_argument('--expect-sha');ap.add_argument('--authority',type=Path);a=ap.parse_args()
if a.mode=='plan':
 assert a.out and a.authority and not a.out.exists() and a.out.resolve().is_relative_to(DROOT)
 assert shutil.disk_usage('D:/').free>=5*2**30
 approved_path=B.parent/'SS_01a1f316/leader已批_汇总/manifest.json';raw=approved_path.read_bytes();global_data=json.loads(raw.decode('utf-8-sig'));approved={r['id'] for r in global_data['records'] if r.get('ready_for_gallery')}
 online={};proofs={}
 for p in KB.iterdir():
  if not p.is_file() or not p.name.startswith('SS') or p.suffix!='.json' or not any(x in p.name for x in ['线上','上线']):continue
  receipt=read(p)
  if receipt.get('result')!='PASS' or not receipt.get('approved_scope'):continue
  scopepath=Path(receipt['approved_scope'])
  if not scopepath.exists() or sha(scopepath)!=receipt['approved_scope_sha256']:continue
  scope=read(scopepath);keys=set(receipt.get('keys',[]))&set(scope.get('approved_keys',[]))
  for key in keys:
   if key.startswith('State_of_Survival-skin-'):
    sid=key.rsplit('-',1)[-1]
    if sid in approved:online[sid]={'receipt':str(p),'sha256':sha(p),'scope':str(scopepath),'scope_sha256':sha(scopepath)}
 jobs=read(B/'作业.json')['jobs'];known_inputs={str(Path(j['encode_input'])):(name,j) for name,j in jobs.items() if j.get('encode_input') and j.get('encode_job')};folders=[];retained=[];files=[]
 for top in ['导出输入','认证输入']:
  for folder in (ROOT/top).iterdir():
   if not folder.is_dir() or folder.is_junction() or not (folder/'batch.json').is_file():continue
   ids=[str(r['id']) for r in read(folder/'batch.json').get('runs',[])];items=([folder/'tools/ffmpeg.exe'] if (folder/'tools/ffmpeg.exe').is_file() else [])+[p for p in (folder/'wheels').glob('*.whl') if p.name.lower().startswith(('numpy-','pillow-'))]
   if not items:continue
   jid=None
   if str(folder) in known_inputs:jid=known_inputs[str(folder)][1]['encode_job']
   else:
    match=re.fullmatch(r'ss_back_recert_(\d{8}-\d{6}-[a-f0-9]+)_encode',folder.name)
    if match:jid=match.group(1)
   status_path=ROOT/'导出作业'/str(jid)/'job_status.json';state=read(status_path).get('state') if status_path.is_file() else None
   if not ids or not set(ids)<=set(online) or state not in ['passed','failed','timeout','canceled','cancelled','lost']:
    retained.append({'folder':str(folder),'not_online_ids':[x for x in ids if x not in online],'archived_state':state,'action':'KEEP'});continue
   row={'folder':str(folder),'ids':ids,'ended_job':jid,'archived_state':state,'status_path':str(status_path),'status_sha256':sha(status_path),'batch_sha256':sha(folder/'batch.json')};folders.append(row)
   for p in items:
    s=safe(p);files.append({'path':str(p),'bytes':s.st_size,'sha256':sha(p),'mtime_ns':s.st_mtime_ns,'links':s.st_nlink,'folder':str(folder)})
   print(json.dumps({'checked_folder':folder.name,'eligible':True,'files':len(items)}),flush=True)
 assert files
 unique={}
 for f in files:unique.setdefault(f['sha256'],f)
 a.out.parent.mkdir(parents=True,exist_ok=True);depot=a.out.parent/'共享工具按SHA保留';needed=sum(f['bytes'] for f in unique.values());assert shutil.disk_usage('D:/').free-needed>=5*2**30
 for digest,f in unique.items():
  dst=depot/digest/Path(f['path']).name;dst.parent.mkdir(parents=True,exist_ok=True)
  if not dst.exists():shutil.copyfile(f['path'],dst)
  assert sha(dst)==digest
  for item in files:
   if item['sha256']==digest:item['backup']=str(dst)
 snap=a.out.parent/'批准闭集_计划时快照.json';assert not snap.exists();snap.write_bytes(raw)
 plan={'at':datetime.now().astimezone().isoformat(),'authority':str(a.authority),'authority_sha256':sha(a.authority),'owned_root':str(ROOT),'approved_snapshot':str(snap),'approved_snapshot_sha256':sha(snap),'folders':folders,'files':files,'retained':retained,'online_proofs':{sid:online[sid] for sid in sorted({sid for row in folders for sid in row['ids']})},'unique_tool_versions':len(unique),'D_backup_bytes':needed,'logical_candidate_bytes':sum(f['bytes'] for f in files),'must_keep':'All code/build scripts, host projects/APKs, original bundles/source closures, GIF/MP4, JSON/manifests and contact sheets. No directory deletions.'};write(a.out,plan)
 print(json.dumps({'plan':str(a.out),'sha256':sha(a.out),'files':len(files),'folders':len(folders),'unique_versions':len(unique),'logical_GiB':plan['logical_candidate_bytes']/2**30,'D_backup_GiB':needed/2**30,'deleted':False}),flush=True)
else:
 assert a.plan and a.expect_sha and sha(a.plan)==a.expect_sha and a.plan.resolve().is_relative_to(DROOT)
 plan=read(a.plan);assert plan['owned_root']==str(ROOT);receipt=a.plan.with_name(a.plan.stem+'_执行回执.json');journal=a.plan.with_name(a.plan.stem+'_删除日志.jsonl');assert not receipt.exists() and not journal.exists()
 for row in plan['folders']:
  assert sha(Path(row['folder'])/'batch.json')==row['batch_sha256'] and sha(Path(row['status_path']))==row['status_sha256']
 for proof in plan['online_proofs'].values():assert sha(Path(proof['receipt']))==proof['sha256'] and sha(Path(proof['scope']))==proof['scope_sha256']
 for f in plan['files']:
  s=safe(Path(f['path']));assert s.st_size==f['bytes'] and s.st_mtime_ns==f['mtime_ns'] and sha(Path(f['backup']))==f['sha256']
 before={x:shutil.disk_usage(x+':/').free for x in ['C','D','E']};deleted=[];error=None
 try:
  with journal.open('w',encoding='utf-8',newline='') as out:
   for f in plan['files']:
    p=Path(f['path']);safe(p);assert sha(p)==f['sha256'];p.unlink();deleted.append(f);out.write(json.dumps(f,ensure_ascii=False)+'\n');out.flush()
 except Exception as exc:error=repr(exc)
 backup_ok=all(Path(f['backup']).exists() and sha(Path(f['backup']))==f['sha256'] for f in {f['sha256']:f for f in plan['files']}.values())
 code_intact=all((Path(row['folder'])/'encode.py').exists() and (Path(row['folder'])/'batch.json').exists() for row in plan['folders'])
 after={x:shutil.disk_usage(x+':/').free for x in ['C','D','E']};result={'at':datetime.now().astimezone().isoformat(),'plan':str(a.plan),'plan_sha256':a.expect_sha,'deleted_files':len(deleted),'deleted_logical_bytes':sum(f['bytes'] for f in deleted),'unique_versions_archived':plan['unique_tool_versions'],'D_backup_bytes':plan['D_backup_bytes'],'before_free_bytes':before,'after_free_bytes':after,'E_net_free_delta_bytes':after['E']-before['E'],'concurrent_disk_activity_may_affect_net_delta':True,'backups_verified':backup_ok,'encoding_scripts_retained':code_intact,'no_game_host_APK_source_bundle_or_media_deleted':True,'no_directories_deleted':True,'journal':str(journal),'journal_sha256':sha(journal),'error':error,'result':'PASS' if not error and backup_ok and code_intact and len(deleted)==len(plan['files']) else 'PARTIAL_OR_BLOCKED'};write(receipt,result)
 print(json.dumps({'receipt':str(receipt),'sha256':sha(receipt),'result':result['result'],'deleted_files':len(deleted),'logical_GiB':result['deleted_logical_bytes']/2**30,'E_net_delta_GiB':result['E_net_free_delta_bytes']/2**30,'free_GiB':{x:v/2**30 for x,v in after.items()}}),flush=True);assert result['result']=='PASS',error
