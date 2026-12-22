"""Plan/execute only owned raw-frame deletion after exact approval + online PASS; keep ZIP/media/source."""
import argparse,json,hashlib,os,re,shutil,stat,zipfile
from pathlib import Path
from datetime import datetime
ROOT=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120').resolve()
OUT=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120').resolve()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(2**20),b''):h.update(b)
 return h.hexdigest()
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='')
def safe_file(p,folder):
 assert p.parent==folder and p.resolve()==p.absolute() and p.resolve().is_relative_to(ROOT)
 s=p.stat(follow_symlinks=False)
 assert stat.S_ISREG(s.st_mode) and not getattr(s,'st_file_attributes',0)&stat.FILE_ATTRIBUTE_REPARSE_POINT
 assert re.fullmatch(r'frame_\d+\.(png|jpg|jpeg)',p.name,re.I)
 return s
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['plan','execute']);ap.add_argument('--inventory',type=Path);ap.add_argument('--online',type=Path);ap.add_argument('--authority',type=Path);ap.add_argument('--plan',type=Path);ap.add_argument('--expect-sha');ap.add_argument('--out',type=Path);a=ap.parse_args()
if a.mode=='plan':
 assert all([a.inventory,a.online,a.authority,a.out]) and not a.out.exists()
 assert a.out.resolve().is_relative_to(OUT) and a.out.resolve().drive.upper()=='D:'
 inventory=read(a.inventory);approved_path=Path(inventory['approved_manifest']);assert sha(approved_path)==inventory['approved_manifest_sha256']
 approved={r['id']:r for r in read(approved_path)['records']}
 online=read(a.online);assert online['result']=='PASS'
 scope_path=Path(online['approved_scope']);assert sha(scope_path)==online['approved_scope_sha256'];scope=read(scope_path);assert scope['result']=='EXPLICIT_APPROVED_IDS'
 snap_path=Path(scope['source_manifest_snapshot']);assert sha(snap_path)==scope['source_manifest_snapshot_SHA'];snap={r['id']:r for r in read(snap_path)['records']}
 proofref=next(x for x in online['proofs'] if '/online/verification.json' in x['path'].replace('\\','/'))
 onlineproof=Path(proofref['path']);assert sha(onlineproof)==proofref['sha256'];proof=read(onlineproof);assert proof['result']=='PASS' and proof['online'] is True
 protected={str(p):sha(p) for p in [a.inventory,a.online,a.authority,approved_path,scope_path,snap_path,onlineproof]};rows=[]
 for candidate in inventory['candidate_raw_frame_dirs']:
  sid=candidate['id'];record=approved[sid];key=record['key'];assert key in online['keys'] and key in proof['keys'] and key in scope['approved_keys'] and record['ready_for_gallery']
  assert all(record[k]['sha256']==snap[sid][k]['sha256'] for k in ['cover','detail','mp4','original_frames'])
  candidate_kind=candidate.get('kind','native_output_frames')
  folder=Path(candidate['raw_frame_dir'])
  if candidate_kind=='encoding_input_frame_cache':
   registry=Path(candidate['job_registry']);protected[str(registry)]=sha(registry);job=read(registry)['jobs'][candidate['batch']]
   assert job['encode_job']==record['source_encode_job'] and job['native_job']==record['source_native_job'] and sid in job['ids']
   expected=Path(job['encode_input'])/'native/out'/sid/'cycle/frames'
   assert expected.resolve().is_relative_to(ROOT/'导出输入')
  else:
   assert candidate_kind=='native_output_frames';expected=ROOT/'原生作业'/record['source_native_job']/'out'/sid/'cycle/frames'
  assert folder==expected and folder.resolve()==expected and folder.resolve().is_relative_to(ROOT) and not folder.is_junction()
  files=sorted(folder.iterdir());assert len(files)==record['frames'] and files
  if candidate_kind=='encoding_input_frame_cache':
   backup=Path(candidate['backup_archive']);backup_sha=candidate['backup_archive_sha256'];assert backup.resolve().is_relative_to(OUT) and sha(backup)==backup_sha
  else:backup=Path(record['original_frames']['path']);backup_sha=record['original_frames']['sha256'];assert sha(backup)==backup_sha
  assert backup.resolve()!=folder;protected[str(backup)]=backup_sha
  for kind in ['cover','detail','mp4','original_frames']:
   keep=Path(record[kind]['path'])
   if kind=='original_frames' and not keep.exists() and candidate_kind=='encoding_input_frame_cache':continue
   assert sha(keep)==record[kind]['sha256'];protected[str(keep)]=record[kind]['sha256']
  if record.get('source_path'):
   keep=Path(record['source_path']);assert sha(keep)==record['source_sha256'];protected[str(keep)]=record['source_sha256']
  entries=[]
  with zipfile.ZipFile(backup) as z:
   names=sorted(n for n in z.namelist() if re.fullmatch(r'frames/frame_\d+\.(png|jpg|jpeg)',n,re.I));assert len(names)==len(files)
   for p in files:
    s=safe_file(p,folder);digest=sha(p);entry='frames/'+p.name;assert hashlib.sha256(z.read(entry)).hexdigest()==digest
    entries.append({'path':str(p),'bytes':s.st_size,'sha256':digest,'backup_entry':entry,'links_before':s.st_nlink})
  rows.append({'id':sid,'folder':str(folder),'kind':candidate_kind,'backup_zip':str(backup),'backup_sha256':backup_sha,'backup_is_original_media_zip':candidate_kind=='native_output_frames','prior_original_media_zip_path':record['original_frames']['path'],'prior_original_media_zip_sha256':record['original_frames']['sha256'],'files':entries,'source_native_job':record['source_native_job']})
 assert rows and len({r['id'] for r in rows})==len(rows)
 plan={'at':datetime.now().astimezone().isoformat(),'authority':str(a.authority),'authority_sha256':sha(a.authority),'owned_root':str(ROOT),'approval_and_online_receipt':str(a.online),'rows':rows,'ids':[r['id'] for r in rows],'file_count':sum(len(r['files']) for r in rows),'logical_bytes':sum(f['bytes'] for r in rows for f in r['files']),'protected_files_sha256':protected,'only_scattered_frame_files':True,'ZIP_GIF_MP4_manifest_source_retained':True,'deletion_performed':False}
 a.out.parent.mkdir(parents=True,exist_ok=True);write(a.out,plan);print(json.dumps({'plan':str(a.out),'sha256':sha(a.out),'ids':plan['ids'],'files':plan['file_count'],'logical_MiB':plan['logical_bytes']/2**20,'deleted':False},ensure_ascii=False))
else:
 assert a.plan and a.expect_sha and sha(a.plan)==a.expect_sha and a.plan.resolve().is_relative_to(OUT)
 plan=read(a.plan);assert plan['owned_root']==str(ROOT) and plan['only_scattered_frame_files'] and not plan['deletion_performed']
 receipt=a.plan.with_name(a.plan.stem+'_执行回执.json');journal=a.plan.with_name(a.plan.stem+'_删除逐帧.jsonl');assert not receipt.exists() and not journal.exists()
 # Validate the complete plan and all backups before the first unlink.
 for filename,digest in plan['protected_files_sha256'].items():assert sha(Path(filename))==digest,filename
 for row in plan['rows']:
  folder=Path(row['folder']);assert folder.resolve()==folder and folder.resolve().is_relative_to(ROOT) and not folder.is_junction()
  assert sorted(str(p) for p in folder.iterdir())==sorted(f['path'] for f in row['files'])
  with zipfile.ZipFile(row['backup_zip']) as z:
   for f in row['files']:
    p=Path(f['path']);s=safe_file(p,folder);assert s.st_size==f['bytes'] and sha(p)==f['sha256'] and hashlib.sha256(z.read(f['backup_entry'])).hexdigest()==f['sha256']
 before={x:shutil.disk_usage(x+':/').free for x in ['C','D','E']};deleted=[];error=None
 try:
  with journal.open('w',encoding='utf-8',newline='') as log:
   for row in plan['rows']:
    folder=Path(row['folder'])
    for f in row['files']:
     p=Path(f['path']);safe_file(p,folder);assert sha(p)==f['sha256'];p.unlink()
     event={'at':datetime.now().astimezone().isoformat(),'id':row['id'],**f,'backup_zip':row['backup_zip'],'deleted':True};log.write(json.dumps(event,ensure_ascii=False)+'\n');log.flush();deleted.append(event)
 except Exception as exc:error=repr(exc)
 preserved=all(Path(filename).is_file() and sha(Path(filename))==digest for filename,digest in plan['protected_files_sha256'].items())
 remaining={r['id']:[p.name for p in Path(r['folder']).iterdir()] for r in plan['rows']}
 after={x:shutil.disk_usage(x+':/').free for x in ['C','D','E']}
 result={'at':datetime.now().astimezone().isoformat(),'plan':str(a.plan),'plan_sha256':a.expect_sha,'authority':plan['authority'],'ids':plan['ids'],'deleted_files':len(deleted),'deleted_logical_bytes':sum(f['bytes'] for f in deleted),'before_free_bytes':before,'after_free_bytes':after,'observed_E_free_delta_bytes':after['E']-before['E'],'observed_disk_delta_may_include_other_windows':True,'protected_files_verified_unchanged':preserved,'raw_frame_dirs_remaining':remaining,'backup_restore':'Use each plan row preserved backup_zip frames/ entries. New D encoding-cache backup ZIPs are distinct from prior original media ZIP hashes. Other original JSON/code/resources remain unchanged. Restore an approved D snapshot if needed, never re-record merely for this cleanup.','journal':str(journal),'journal_sha256':sha(journal),'error':error,'result':'PASS' if not error and preserved and not any(remaining.values()) and len(deleted)==plan['file_count'] else 'PARTIAL_OR_BLOCKED'}
 write(receipt,result);print(json.dumps({'receipt':str(receipt),'sha256':sha(receipt),'result':result['result'],'ids':plan['ids'],'deleted_files':len(deleted),'deleted_logical_GiB':result['deleted_logical_bytes']/2**30,'observed_E_free_delta_GiB':result['observed_E_free_delta_bytes']/2**30,'free_GiB':{x:v/2**30 for x,v in after.items()},'protected_unchanged':preserved},ensure_ascii=False));assert result['result']=='PASS',error
