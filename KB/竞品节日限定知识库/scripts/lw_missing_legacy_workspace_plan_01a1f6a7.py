"""Bound old native jobs to retained local metadata and a read-only workspace index; never guesses a workspace name."""
import json,hashlib,re
from pathlib import Path
from datetime import datetime,timedelta,timezone
R=Path(__file__).resolve().parent.parent;D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120/余19原workspace续查');D.mkdir(exist_ok=True)
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
remaining=read(R/'美术资产/交付暂存/A主城_20261119/LW角色发黑_01a1f6a7/冲刺_1356/剩余候选与原参考_当前.json')['missing_original_PNG_ids']
scope={r['id']:r for r in read(Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120/approved_scope.json'))['records']}
indexpath=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120/旧LW工作区只读索引_1912.json');workspaces=read(indexpath);assert isinstance(workspaces,list)
roots=[Path('D:/CompetitorRender_fromE')/n for n in ['LWFront_01a1f32a_20261119','LWFrontTransfer_01a1f316_20261120','LWNova_01a1f316_20261120']];assert all(p.is_dir() for p in roots)
receipts=[]
for root in roots:
 for p in root.rglob('receipt.json'):
  if re.fullmatch(r'\d{8}-\d{6}-[0-9a-f]{6}',p.parent.parent.name):receipts.append(p)
rows=[]
for sid in remaining:
 r=scope[sid];old=r['approved_record'];direct={str(old[k]) for k in ['source_job','native_job','original_capture_job','original_job'] if isinstance(old.get(k),str) and re.fullmatch(r'\d{8}-\d{6}-[0-9a-f]{6}',old[k])};visual=[]
 for parent in {Path(r['manifest']).parent,Path(old['cover']['path']).parent.parent}:
  p=parent/('视觉核验_'+sid+'.json')
  if p.is_file():
   v=read(p);job=v.get('source_job')
   if isinstance(job,str) and re.fullmatch(r'\d{8}-\d{6}-[0-9a-f]{6}',job):direct.add(job);visual.append({'path':str(p),'sha256':sha(p),'source_job':job})
 candidates=[]
 for p in receipts:
  job=p.parent.parent.name
  if direct and job not in direct:continue
  cycle=p.parent/sid/'cycle'
  if not (cycle/'frames.jsonl').is_file() or not (cycle/'probe.json').is_file() or not (cycle/'done.json').is_file():continue
  frames=[x for x in (cycle/'frames.jsonl').read_text(encoding='utf-8-sig').splitlines() if x.strip()];probe=read(cycle/'probe.json')
  cam=probe.get('cameraPosition');oldcam=old['camera']['position'];camera_matches=isinstance(cam,dict) and all(abs(cam[k]-oldcam[k])<.0001 for k in ['x','y','z'])
  frame_count_matches=len(frames)==old['details'].get('original_source_frames',old['details'].get('frames'))
  if not camera_matches or not frame_count_matches:continue
  receipt=read(p);assert receipt.get('job',job)==job
  start=datetime.strptime(job[:15],'%Y%m%d-%H%M%S').replace(tzinfo=timezone.utc)
  possible=[w for w in workspaces if w.get('home')=='mac13' and w.get('name','').lower().startswith('lw') and w.get('lastUsed') and start<=datetime.fromisoformat(w['lastUsed'].replace('Z','+00:00'))<=start+timedelta(minutes=30)]
  candidates.append({'source_job':job,'local_receipt':str(p),'receipt_sha256':sha(p),'local_cycle':str(cycle),'cycle_metadata_SHA256':{n:sha(cycle/n) for n in ['done.json','probe.json','frames.jsonl']},'frame_count':len(frames),'source_job_explicitly_bound':job in direct,'workspace_candidates':[{'name':w['name'],'home':w['home'],'lastUsed':w['lastUsed']} for w in possible]})
 rows.append({'id':sid,'approved_manifest':r['manifest'],'legacy_deleted_ZIP':old['original_frames'],'explicit_old_job_ids':sorted(direct),'visual_source_evidence':visual,'metadata_job_candidates':candidates,'not_recovered_yet':True})
result={'at':datetime.now().astimezone().isoformat(),'workspace_index':str(indexpath),'workspace_index_SHA256':sha(indexpath),'rows':rows,'E_written':False,'source_metadata_written':False}
(D/'plan.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'plan':str(D/'plan.json'),'ids':len(rows),'summary':[{'id':r['id'],'jobs':len(r['metadata_job_candidates']),'explicit_jobs':r['explicit_old_job_ids'],'workspace_candidates':sum(len(c['workspace_candidates']) for c in r['metadata_job_candidates'])} for r in rows]},ensure_ascii=False))
