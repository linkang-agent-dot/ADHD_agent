"""Locate exact old-job workspaces for read-only recovery of missing immutable PNG ZIPs."""
import json,hashlib
from pathlib import Path
from datetime import datetime
from ss_scope_guard_01a1f316_20261120 import current_scope
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
scope=current_scope();records=[];proposal=read(A/'清理申请_已归档重复原PNG_1532/保留与删除清单.json');preserved_ids={r['id'] for r in proposal['rows']}
fallback={};proof=A/'报审_样本10_0745/自验_实际解码.json'
if proof.is_file():
 for item in read(proof)['job_proofs']:
  status=item['status']
  if status.get('id') and status.get('state')=='passed':fallback[status['id']]=(status,proof)
for row in read(A/'manifest.json')['records']:
 if row['id'] not in scope['active']|preserved_ids or not row.get('qualified'):continue
 archive=Path(row['original_frames']['path'])
 if archive.is_file():continue
 candidates=[]
 for kind,key,relative in [('导出作业','source_encode_job','out/'+row['id']+'/native_frames.zip'),('原生作业','source_native_job','out/'+row['id']+'/cycle/frames')]:
  p=E/kind/row[key]/'job_status.json'
  status=read(p) if p.is_file() else {}
  if (status.get('id')!=row[key] or not status.get('workspace')) and row[key] in fallback:status,p=fallback[row[key]]
  if status.get('id')==row[key] and status.get('worker') and status.get('workspace'):
   candidates.append({'kind':kind,'job':row[key],'worker':status['worker'],'workspace':status['workspace'],'local_status_state':status.get('state'),'relative':relative,'local_status':str(p),'local_status_sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
 native=E/'原生作业'/row['source_native_job']/'out'/row['id']/'cycle/frames'
 files=list(native.glob('frame_*.png')) if native.is_dir() else []
 records.append({'id':row['id'],'expected_archive':row['original_frames'],'native_frames_expected':row['frames'],'local_loose_frames_found':len(files),'candidates':candidates})
keeps=[Path(r['retained_original_PNG_ZIP']) for r in proposal['rows']]
result={'at':datetime.now().astimezone().isoformat(),'records':records,'missing_count':len(records),'cleanup_preserved_ZIP_now_missing':[str(p) for p in keeps if not p.is_file()],'recovery_scope':'Read only exact own historical workspaces identified by original passed local job status; copy only an original ZIP with identical expected SHA. No re-render, no source/media edits or deletion.'}
p=A/'缺失原帧ZIP_恢复定位.json';p.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'manifest':str(p),'missing_count':len(records),'missing_previously_preserved_zip_count':len(result['cleanup_preserved_ZIP_now_missing']),'local_loose_complete':[r['id'] for r in records if r['local_loose_frames_found']==r['native_frames_expected']],'workers':{w:sorted({c['workspace'] for r in records for c in r['candidates'] if c['worker']==w}) for w in sorted({c['worker'] for r in records for c in r['candidates']})}},ensure_ascii=False))
