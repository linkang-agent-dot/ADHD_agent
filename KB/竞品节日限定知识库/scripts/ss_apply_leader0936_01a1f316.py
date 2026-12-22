"""Apply explicit09:36 approval/rejections by exact source version; close peer duplicates without recount."""
import copy,json,hashlib,shutil
from pathlib import Path
from datetime import datetime
from collections import Counter
from PIL import Image
from ss_scope_guard_01a1f316_20261120 import current_scope
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';P=A.parent/'SS_后半_01a1f32a';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(4*2**20),b''):h.update(b)
 return h.hexdigest()
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
approved=['29201660','29200909','29200911','29200963'];duplicates=['29201420','29201337','29201528','29201146','29201061','29201064'];rejected=['29201248','29201659','29201668','29201669'];at=datetime.now().astimezone().isoformat();scope=current_scope();root=read(A/'manifest.json');oldagg=read(A/'leader已批_汇总/manifest.json');oldclosed=read(A/'已批闭集_最新.json');assert len(scope['completed'])==70 and not (set(approved+duplicates)&scope['completed']);assert set(approved)<=scope['active'] and not set(duplicates)&scope['active']
source=A/'报审_批量003_6款_0936/manifest.json';own=read(source);byown={r['id']:r for r in own['records']};peer_paths=[P/'报审_111首批10款_0923_来源补齐/manifest.json',P/'报审_111第二批10款_0934_来源补齐/manifest.json'];sources={sid:source for sid in approved};records={sid:copy.deepcopy(byown[sid]) for sid in approved};peer_missing=[]
for p in peer_paths:
 m=read(p)
 for row in m['records']:
  if row['id'] not in duplicates:continue
  parent=Path(row['parent_frozen_manifest']);assert sha(parent)==row['parent_frozen_manifest_sha256'];prior=next(r for r in read(parent)['records'] if r['id']==row['id']);assert all(row[k]['sha256']==prior[k]['sha256'] for k in ['cover','detail','mp4','original_frames']);records[row['id']]=copy.deepcopy(row);sources[row['id']]=p
assert set(records)==set(approved+duplicates)
for sid,row in records.items():
 availability={}
 for key in ['cover','detail','mp4','original_frames']:
  info=row[key];p=Path(info['path']);exists=p.is_file();availability[key]={'path':str(p),'exists':exists,'size_matches':exists and p.stat().st_size==info['bytes']}
  if exists:assert p.stat().st_size==info['bytes'] and sha(p)==info['sha256'],(sid,key)
  else:assert sid in duplicates and key=='original_frames';peer_missing.append({'id':sid,'path':str(p),'sha256':info['sha256'],'bytes':info['bytes']})
 assert row['combined_media_sha256']==hashlib.sha256(''.join(row[k]['sha256'] for k in ['cover','detail','mp4','original_frames']).encode()).hexdigest()
 row.update(qualified=True,leader_verdict='通过',ready_for_gallery=True,approval_authority='User-forwarded leader linkang-25 2026-11-20 09:36; received20:38',approval_source_manifest=str(sources[sid]),approval_source_manifest_sha256=sha(sources[sid]),approval_bound_to_exact_media_SHA=True,current_media_availability=availability)
 if sid=='29200911':row['warnings']=list(dict.fromkeys(row.get('warnings',[])+['主体偏小·待重取景']));row['retake_pending']=True
rootby={r['id']:r for r in root['records']};assert all(rootby[sid]['combined_media_sha256']==records[sid]['combined_media_sha256'] for sid in approved)
for sid in approved:rootby[sid].update(leader_verdict='通过',ready_for_gallery=True,approval_source_manifest=str(source),approval_source_manifest_sha256=sha(source),approval_bound_combined_media_sha256=records[sid]['combined_media_sha256'],warnings=records[sid].get('warnings',[]))
rejection_proofs=[]
for sid in rejected:
 r=rootby.get(sid)
 if r:
  before=copy.deepcopy(r);r.update(qualified=False,leader_verdict='退回重取景',ready_for_gallery=False,retake_pending=True);r.setdefault('warnings',[])
  if '主体只一小点·退回重取景' not in r['warnings']:r['warnings'].append('主体只一小点·退回重取景')
  r['leader0936_rejection']={'at':at,'reason':'主体只一小点；不得以偏小标签代替通过','source_version_note':'1668 later10:45 pixelFit remains tiny on fresh contact review; held independently, original files retained.' if sid=='29201668' else 'Original09:36 submission rejected; no approved replacement.'};rejection_proofs.append({'id':sid,'prior_record':before,'current_record':copy.deepcopy(r)})
for sid in duplicates:
 if sid in rootby:rootby[sid].update(qualified=False,leader_verdict='本窗重复版本不计；主城原版本已批',ready_for_gallery=False,global_ID_closed=True,approved_peer_manifest=str(sources[sid]),approved_peer_manifest_sha256=sha(sources[sid]),approval_not_inherited_by_this_duplicate=True)
newclosed=scope['completed']|set(approved+duplicates);newown=scope['active']-newclosed;done={r['id'] for r in root['records'] if r['id'] in newown and r.get('qualified')};assert (len(newclosed),len(newown),len(done))==(80,143,108)
statefile=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(statefile);remove={'state_of_survival-skin-'+sid for sid in rejected+duplicates};withdrawn=[e for e in state['qualified_events'] if e['key'] in remove];assert {e['key'] for e in withdrawn}=={'state_of_survival-skin-'+sid for sid in ['29201248','29201659','29201668']};state['qualified_events']=[e for e in state['qualified_events'] if e['key'] not in remove]
for e in withdrawn:state.setdefault('qualified_event_retractions',[]).append({'at':at,'event':e,'reason':'leader09:36 rejects tiny body;1668 later attempt still tiny on fresh review','not_current_hour_negative_production':True})
assert len(state['qualified_events'])==341
D=A/'leader已批_批003四款_0936补达';Q=A/'leader已批_主城六款_0936补达';D.mkdir(exist_ok=True);Q.mkdir(exist_ok=True)
def contacts(dest,ids):
 for key,rowh,name in [('contact_sheet',270,'封面实际解码接触表.png'),('native_contact_sheet',225,'原区间接触表.png')]:
  pieces=[]
  for sid in ids:
   m=read(sources[sid]);runs=read(Path(m['records'][0]['source_native_input'])/'batch.json')['runs']
   with Image.open(m[key]) as im:
    if im.width==1000 and im.height==len(m['records'])*220:layout=m['records'];source_h=220
    elif im.height==len(m['records'])*rowh:layout=m['records'];source_h=rowh
    else:layout=runs;source_h=rowh
    slots={r['id']:i for i,r in enumerate(layout)};assert im.height==len(slots)*source_h;pieces.append(im.crop((0,slots[sid]*source_h,im.width,(slots[sid]+1)*source_h)).convert('RGB'))
  assert len({piece.width for piece in pieces})==1;out=Image.new('RGB',(pieces[0].width,sum(piece.height for piece in pieces)),'white');y=0
  for piece in pieces:out.paste(piece,(0,y));y+=piece.height
  out.save(dest/name)
for dest,ids,label in [(D,approved,'本窗原批003四款明确放行'),(Q,duplicates,'主城原版本已批六款补闭合；本窗重复不计')]:
 if (dest/'manifest.json').exists():
  existing=read(dest/'manifest.json');assert existing['ids']==ids and all(r['combined_media_sha256']==records[r['id']]['combined_media_sha256'] for r in existing['records']);continue
 contacts(dest,ids);write(dest/'manifest.json',{'at':at,'game':'SS','ids':ids,'records':[records[sid] for sid in ids],'leader_accepted_count':len(ids),'ready_for_gallery':True,'authority':'leader09:36 explicit dispatch','scope':label,'new_A_B_C':[0,0,0],'approval_is_not_new_production':True,'contact_sheet':str(dest/'封面实际解码接触表.png'),'native_contact_sheet':str(dest/'原区间接触表.png'),'source_frozen_manifests':[{'manifest':str(p),'sha256':sha(p)} for p in dict.fromkeys(sources[sid] for sid in ids)],'current_missing_original_archives':[r for r in peer_missing if r['id'] in ids]})
aggpath=A/'leader已批_汇总/manifest.json';history=A/'leader已批_汇总/历史_70款_0936补达前';assert not history.exists();history.mkdir();(history/'manifest.json').write_bytes(aggpath.read_bytes());agg=copy.deepcopy(oldagg);agg.update(at=at,ids=oldagg['ids']+approved+duplicates,records=oldagg['records']+[records[sid] for sid in approved+duplicates],configuration_count=80,appearance_count=80,leader_accepted_count=80,latest_approval_authority='leader09:36 received20:38',new_A_B_C=[0,0,0]);agg['approval_sources']+= [{'manifest':str(dest/'manifest.json'),'sha256':sha(dest/'manifest.json')} for dest in [D,Q]];write(aggpath,agg)
oldclosed.update(at=at,completed_ids=sorted(newclosed),completed_count=80,approved_manifest=str(aggpath),approved_manifest_sha256=sha(aggpath),source_approvals=agg['approval_sources'],partition_completed_own_main_other=[80,143,91,0],new_A_B_C=[0,0,0]);write(A/'已批闭集_最新.json',oldclosed)
root.update(at=at,global_completed_count=80,leader_accepted_count=80,approved_manifest=str(aggpath),approved_manifest_sha256=sha(aggpath));write(A/'manifest.json',root);progress=read(A/'本窗当前_范围与进度.json');progress.update(at=at,ids=sorted(newown),count=143,self_verified_ids=sorted(done),self_verified_count=108,leader_pending_ids=sorted(done),leader_pending_count=108,remaining_count=35,global_completed_ids=sorted(newclosed),global_completed_count=80);write(A/'本窗当前_范围与进度.json',progress)
pointer=read(A/'当前剩余.json');rem=read(Path(pointer['manifest']));byrem={r['id']:r for r in rem['records']}
for sid in rejected:
 if sid not in newown:continue
 if sid not in byrem:byrem[sid]=copy.deepcopy(rootby[sid]);byrem[sid]['blocker']='visual_body_too_small_leader0936'
 byrem[sid]['leader0936_rejection']={'reason':'主体只一小点，退回重取景','original_media_retained':True}
rows=[r for sid,r in byrem.items() if sid in newown-done];assert len(rows)==35 and {r['id'] for r in rows}==newown-done;rem.update(at=at,records=rows,ids=[r['id'] for r in rows],global_completed_count=80,own_unapproved_count=143,self_verified_count=108,own_leader_pending_count=108,remaining_count=35,counts=dict(Counter(r['blocker'] for r in rows)));nextdir=A/'当前剩余_0936验收补达_2048';assert not nextdir.exists();write(nextdir/'manifest.json',rem)
for r in rows:write(nextdir/'逐款JSON'/(r['id']+'.json'),r)
pointer.update(at=at,manifest=str(nextdir/'manifest.json'),sha256=sha(nextdir/'manifest.json'),global_completed_count=80,own_unapproved_count=143,remaining=35,own_pending_review=108,counts=rem['counts']);write(A/'当前剩余.json',pointer);state.update(checkpoint_at=at,SS_global_completed_count=80,SS_leader_approved_count=80,SS_leader_approved_ids=sorted(newclosed),SS_leader_approved_manifest=str(aggpath));write(statefile,state)
audit={'at':at,'authority':'User-forwarded leader09:36 received20:38','newly_bound_approved_own_ids':approved,'previously_approved_peer_IDs_closed':duplicates,'rejected_ids':rejected,'rejection_version_proofs':rejection_proofs,'retracted_old_self_review_events':withdrawn,'current_hour_new_A_B_C':[0,0,0],'new_event_count':341,'partition':[80,143,91,0],'own_pending':108,'own_not_qualified':35,'missing_peer_original_archives':peer_missing,'frozen_submissions_and_media_not_modified':True,'own_approval_manifest':str(D/'manifest.json'),'peer_approval_manifest':str(Q/'manifest.json')};out=Path('D:/CompetitorRender/SSCity_01a1f316_20261120/任务回执/leader0936_验收回写_2048.json');assert not out.exists();write(out,audit);assert current_scope()['active']==newown
print(json.dumps({'audit':str(out),'approved_closed':80,'own_scope':143,'own_pending':108,'own_remaining':35,'main_unapproved':91,'withdrawn_events':len(withdrawn),'events':341,'peer_missing_ZIPs':len(peer_missing),'own_approved_manifest':str(D/'manifest.json'),'peer_approved_manifest':str(Q/'manifest.json')},ensure_ascii=False))
