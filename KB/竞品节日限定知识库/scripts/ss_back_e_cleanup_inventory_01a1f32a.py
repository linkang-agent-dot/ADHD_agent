"""Read-only E-space inventory. Lists exact approved raw-frame candidates; never deletes or moves."""
import argparse,json,hashlib,os,stat,zipfile
from pathlib import Path
from datetime import datetime

ap=argparse.ArgumentParser();ap.add_argument('--out',required=True,type=Path);a=ap.parse_args()
outroot=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120')
assert a.out.resolve().is_relative_to(outroot.resolve()) and not a.out.exists()
base=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a'
root=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120').resolve()
approved_path=Path(json.loads((base/'范围与进度.json').read_text(encoding='utf-8-sig'))['selected_approved_manifest'])
approved=json.loads(approved_path.read_text(encoding='utf-8-sig'))['records']
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(2**20),b''):h.update(chunk)
 return h.hexdigest()
def size_readonly(path):
 total=count=skipped=0;pending=[path]
 while pending:
  for entry in os.scandir(pending.pop()):
   s=entry.stat(follow_symlinks=False)
   if stat.S_ISLNK(s.st_mode) or getattr(s,'st_file_attributes',0)&stat.FILE_ATTRIBUTE_REPARSE_POINT:skipped+=1;continue
   if entry.is_dir(follow_symlinks=False):pending.append(Path(entry.path))
   elif entry.is_file(follow_symlinks=False):total+=s.st_size;count+=1
 return {'bytes':total,'files':count,'reparse_points_skipped':skipped}
candidates=[];retained=[];empty=[];redirected=[]
for record in approved:
 sid=record['id'];job=record.get('source_native_job')
 folder=root/'原生作业'/str(job)/'out'/sid/'cycle/frames'
 if not folder.exists():continue
 if not folder.resolve().is_relative_to(root) or folder.is_junction():
  redirected.append({'id':sid,'logical_path':str(folder),'physical_path':str(folder.resolve()),'action':'KEEP','reason':'Junction/redirected path is not an E-root cleanup candidate; no E reclaim inferred'});continue
 files=sorted(folder.glob('frame_*.png'))
 if not files:empty.append(str(folder));continue
 info=record['original_frames'];archive=Path(info['path'])
 row={'id':sid,'raw_frame_dir':str(folder),'source_native_job':job,'file_count':len(files),'logical_bytes':sum(p.stat().st_size for p in files),'archive_to_keep':str(archive),'archive_sha256_expected':info['sha256'],'approval_state':'existing exact approved version','action':'WAIT_LEADER_APPROVAL_NO_DELETION'}
 if not archive.is_file():row['retention_reason']='Approved original ZIP path absent/retired; do not propose clearing remaining raw frames';retained.append(row);continue
 if sha(archive)!=info['sha256']:row['retention_reason']='Archive SHA mismatch; do not clear raw frames';retained.append(row);continue
 with zipfile.ZipFile(archive) as z:
  names=sorted(n for n in z.namelist() if n.startswith('frames/frame_') and n.endswith('.png'))
  if len(names)!=len(files) or len(files)!=record['frames']:row['retention_reason']='Frame-count mismatch; retain for source reconciliation';retained.append(row);continue
  sample=[0,len(files)//2,len(files)-1]
  if any(hashlib.sha256(z.read(names[i])).hexdigest()!=sha(files[i]) for i in sample):row['retention_reason']='Raw first/middle/last frame differs from approved ZIP';retained.append(row);continue
 row.update(archive_sha256_verified=info['sha256'],archive_frame_count=len(names),raw_first_middle_last_SHA_matches_archive=True,single_link_logical_bytes=sum(p.stat().st_size for p in files if p.stat().st_nlink==1),hard_link_count_greater_than_one_files=sum(p.stat().st_nlink>1 for p in files),keep_native_receipt_probe_done_frames_jsonl=True,keep_original_resources_APK_code_and_media=True,reference_retirement_and_restore_note_required_before_delete=True)
 candidates.append(row)
projects=[]
for project in root.iterdir():
 if not project.is_dir() or not project.name.startswith('UnityProject'):continue
 projects.append({'project':str(project),'Library_exists':(project/'Library').exists(),'Temp_exists':(project/'Temp').exists(),'obj_exists':(project/'obj').exists(),'Logs_keep_for_build_evidence':size_readonly(project/'Logs') if (project/'Logs').is_dir() else None})
lw=Path('E:/CompetitorRender/LWFront_01a1f32a_20261119/原帧留档')
lw_info={'path':str(lw),'action':'KEEP_NOT_A_DELETE_CANDIDATE','reason':'Not individually reconciled against old122/latest color-fix approvals; do not clear as whole directory'}
if lw.is_dir() and not lw.is_junction():lw_info.update(size_readonly(lw))
report={'at':datetime.now().astimezone().isoformat(),'mode':'readonly_inventory_no_deletion_or_move','approved_manifest':str(approved_path),'approved_manifest_sha256':sha(approved_path),'actively_writing_E_task_dirs':[],'active_E_writer_logical_bytes':0,'candidate_raw_frame_dirs':candidates,'candidate_logical_bytes':sum(x['logical_bytes'] for x in candidates),'candidate_count':len(candidates),'reclaimed_bytes':0,'physical_reclaim_not_estimated':'Logical directory size; hard links/compression/other copies mean actual release must be measured after separately approved action','retained_raw_dirs':retained,'redirected_paths_retained':redirected,'already_empty_raw_dirs':empty,'Unity_projects':projects,'LW_original_frame_archive_keep':lw_info,'protected_roots':['E:/x3-lfs-store',str(root/'原根补取'),str(root/'原脚本证据'),str(root/'原生输入'),str(root/'导出输入'),'all original assets, shaders, code, APKs, approved media ZIP/GIF/MP4, failed/unapproved evidence'],'approval_required':True,'candidate_warning':'Candidate only. Before deletion recheck paths, fresh archive SHA, active jobs and references; preserve/record retired raw locations and ZIP restoration path. Do not remove whole jobs/projects.'}
a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='')
print(json.dumps({'out':str(a.out),'sha256':sha(a.out),'candidate_count':len(candidates),'candidate_logical_MiB':report['candidate_logical_bytes']/2**20,'retained_dirs':len(retained),'empty_dirs':len(empty),'LW_retained_MiB':lw_info.get('bytes',0)/2**20,'deleted':False},ensure_ascii=False))
