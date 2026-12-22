"""Close exact online-approved IDs and resubmit only two owned, readable old captures."""
import argparse,copy,hashlib,json,shutil
from collections import Counter
from datetime import datetime
from pathlib import Path
from PIL import Image,ImageDraw
from ss_scope_guard_01a1f316_20261120 import current_scope,validate_ids
ap=argparse.ArgumentParser();ap.add_argument('--revision',required=True);a=ap.parse_args();assert a.revision.isascii() and a.revision.replace('_','').isalnum()
R=Path(__file__).resolve().parent.parent;ART=R/'美术资产';A=ART/'交付暂存/A主城_20261119/SS_01a1f316'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def write(p,x):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
at=datetime.now().astimezone().isoformat();scope=current_scope();assert len(scope['completed'])==80
root=read(A/'manifest.json');byid={r['id']:r for r in root['records']};online={};evidence=[]
receipts=[]
for p in ART.glob('SS*线上交付*.json'):
 x=read(p)
 if x.get('result')=='PASS':receipts.append((x.get('accepted_at',''),p,x))
for _,p,x in sorted(receipts,key=lambda z:(z[0],z[1].name)):
 q=Path(x['approved_scope']);assert sha(q)==x['approved_scope_sha256'];policy=read(q);src=Path(policy['source_manifest_snapshot']);assert sha(src)==policy['source_manifest_snapshot_SHA']
 keys=x['keys'];assert set(keys)<=set(policy['approved_keys']);rows={r['key']:r for r in read(src)['records']}
 for key in keys:
  assert key.startswith('State_of_Survival-skin-');sid=key.rsplit('-',1)[1];row=copy.deepcopy(rows[key]);assert str(row['id'])==sid
  row.update(qualified=True,ready_for_gallery=True,leader_verdict='已批；线上交付清单闭合',approval_source_manifest=str(src),approval_source_manifest_sha256=sha(src),online_delivery_receipt=str(p),online_delivery_receipt_sha256=sha(p),approval_authority=policy.get('authority'),approval_authority_label=policy.get('authority_label'),approval_bound_to_exact_media_SHA=True)
  if sid in x.get('quality_warning_ids',[]):row['warnings']=list(dict.fromkeys(row.get('warnings',[])+['主体偏小·待重取景']))
  online[sid]=row
 evidence.append({'path':str(p),'sha256':sha(p),'keys':keys,'approved_scope':str(q),'approved_scope_sha256':sha(q),'source_manifest':str(src),'source_manifest_sha256':sha(src)})
assert len(online)==161 and scope['completed']<=set(online)
approved=['29201011','29201010','29201516','29200992'];rejected=['29201517'];duplicates=['29201529','29201518','29201519','29200991'];selected=['29201212','29201213'];small=['29201297','29200941'];foreign=['29201283']
batchpaths=[A/'报审_批量007_8款_0941/manifest.json',A/'报审_批量008_7款_0944/manifest.json',A/'报审_批量009_3款_0938/manifest.json'];batch6=A/'报审_批量006_9款_0939/manifest.json';b6={r['id']:r for r in read(batch6)['records']}
receipt6=next(e for e in evidence if Path(e['path']).name=='SS批量006明确4_线上交付_20261120.json');online6={r['id']:r for r in read(Path(receipt6['source_manifest']))['records']};approvedrecords={}
for sid in approved:
 assert byid[sid]['combined_media_sha256']==b6[sid]['combined_media_sha256']==online6[sid]['combined_media_sha256']
 assert all(online6[sid][k]['sha256']==b6[sid][k]['sha256'] for k in ['cover','detail','mp4','original_frames'])
 row=copy.deepcopy(b6[sid]);row.update(qualified=True,ready_for_gallery=True,leader_verdict='通过',retake_pending=True,approval_source_manifest=str(batch6),approval_source_manifest_sha256=sha(batch6),approval_bound_to_exact_media_SHA=True,approval_authority='User-forwarded leader09:38 exact original006 version; newer online versions remain separately bound');row['warnings']=list(dict.fromkeys(row.get('warnings',[])+['主体偏小·待重取景']));approvedrecords[sid]=row
allrows={};exclusions=[]
for p in batchpaths:
 for row in read(p)['records']:
  sid=row['id'];assert sid not in allrows;allrows[sid]=(row,p)
  if sid in online:reason='已上线；不再报审或计数'
  elif sid not in scope['active']:reason='主城窗已认领；不再由本窗报审'
  elif sid in small:reason='自检原区间主体过小；本次剔除，不用封面放大冒充全区间修好'
  else:assert sid in selected;continue
  exclusions.append({'id':sid,'reason':reason,'source_manifest':str(p),'source_manifest_sha256':sha(p),'approved_online_receipt':online.get(sid,{}).get('online_delivery_receipt')})
assert len(allrows)==18 and len(exclusions)==16 and set(allrows)-{x['id'] for x in exclusions}==set(selected)
validate_ids(selected);net=[]
for sid in selected:
 old,p=allrows[sid];row=copy.deepcopy(old);assert row['qualified'] and not row['ready_for_gallery'] and not row.get('warnings')
 for k in ['cover','detail','mp4','original_frames']:
  info=row[k];f=Path(info['path']);assert f.is_file() and f.stat().st_size==info['bytes'] and sha(f)==info['sha256'],(sid,k)
 assert row['cover']['duration_ms']<=6000 and row['cover']['bytes']<=3*2**20
 row.update(parent_frozen_manifest=str(p),parent_frozen_manifest_sha256=sha(p),resubmission_review_at=at,resubmission_note='Fresh cover/full GIF review: complete readable body; no force zoom or new capture. Original full interval kept.',ready_for_gallery=False,leader_verdict='pending')
 net.append(row)
out=A/('报审_007_009净新增2_'+a.revision);assert not out.exists();out.mkdir()
sheet=Image.new('RGB',(1000,1000),(245,245,245));draw=ImageDraw.Draw(sheet);visual=[]
for i,row in enumerate(net):
 for j,kind in enumerate(['cover','detail']):
  path=Path(row[kind]['path']);n=4 if kind=='cover' else 5;top=i*500+j*250;cell=1000//n
  with Image.open(path) as im:
   indices=[round((im.n_frames-1)*k/(n-1)) for k in range(n)];durations=[]
   for k in range(im.n_frames):im.seek(k);durations.append(im.info.get('duration',0))
   for k,idx in enumerate(indices):
    im.seek(idx);frame=im.convert('RGB');frame.thumbnail((cell-10,220));x=k*cell+(cell-frame.width)//2;sheet.paste(frame,(x,top+25+(220-frame.height)//2));draw.text((k*cell+4,top+3),f"{row['id']} {kind} {sum(durations[:idx])/1000:.2f}s",fill=(0,0,0))
  visual.append({'id':row['id'],'kind':kind,'path':str(path),'sha256':row[kind]['sha256'],'decoded_frame_indices':indices})
sheet.save(out/'封面与原详情实际解码接触表.png')
write(out/'manifest.json',{'at':at,'game':'SS','ids':selected,'records':net,'configuration_count':2,'appearance_count':2,'qualified_count':2,'leader_pending_count':2,'leader_accepted_count':0,'ready_for_gallery':False,'resubmission_of_existing_candidates':True,'new_A_B_C':[0,0,0],'source_batch_manifests':[{'path':str(p),'sha256':sha(p)} for p in batchpaths],'contact_sheet':str(out/'封面与原详情实际解码接触表.png'),'contact_sheet_sha256':sha(out/'封面与原详情实际解码接触表.png'),'decoded_contact_proof':visual,'excluded_ids':exclusions,'shared_assignment_sha256':sha(A/'分工_SS_20261120.md'),'online_approval_evidence':evidence,'native_jobs_started':0,'website_modified':False})
for sid in approved:
 byid[sid].update(leader_verdict='通过',ready_for_gallery=True,warnings=approvedrecords[sid]['warnings'],retake_pending=True,approval_source_manifest=str(batch6),approval_source_manifest_sha256=sha(batch6),approval_bound_combined_media_sha256=byid[sid]['combined_media_sha256'])
for sid in rejected+small:
 byid[sid].update(qualified=False,ready_for_gallery=False,retake_pending=True,leader_verdict='退回重取景' if sid in rejected else '自检剔除·主体过小',review0938={'at':at,'source_manifest':str(batch6 if sid in rejected else allrows[sid][1]),'reason':'主体过小；原区间未修好，旧媒体保留'})
for sid in duplicates:
 byid[sid].update(qualified=False,ready_for_gallery=False,leader_verdict='本窗重复；主城原版本已批',global_ID_closed=True,approval_not_inherited_by_this_duplicate=True)
for e in exclusions:byid[e['id']]['resubmission0938_exclusion']=e
formal=A/'leader已批_批006四款_0938补达';assert not formal.exists();write(formal/'manifest.json',{'at':at,'ids':approved,'records':[approvedrecords[sid] for sid in approved],'ready_for_gallery':True,'leader_accepted_count':4,'new_A_B_C':[0,0,0],'authority':'User-forwarded leader linkang-25 2026-11-20 09:38; all4 retain small-body warning','source_frozen_manifest':str(batch6),'source_frozen_manifest_sha256':sha(batch6)})
onlinefolder=A/('线上已批闭合_'+a.revision);assert not onlinefolder.exists();write(onlinefolder/'manifest.json',{'at':at,'ids':sorted(online),'records':[online[sid] for sid in sorted(online)],'configuration_count':161,'leader_accepted_count':161,'ready_for_gallery':True,'new_A_B_C':[0,0,0],'approval_receipts':evidence,'note':'Exact receipt keys only; frozen source rows outside approved_keys excluded. No live website changes or new approval claimed.'})
agg=A/'leader已批_汇总/manifest.json';history=agg.parent/('历史_80款_'+a.revision)/'manifest.json';history.parent.mkdir();shutil.copyfile(agg,history);shutil.copyfile(onlinefolder/'manifest.json',agg)
closed=read(A/'已批闭集_最新.json');closed.update(at=at,completed_ids=sorted(online),completed_count=161,approved_manifest=str(agg),approved_manifest_sha256=sha(agg),online_receipts_manifest=str(onlinefolder/'manifest.json'));write(A/'已批闭集_最新.json',closed)
newown=scope['active']-set(online);done={r['id'] for r in root['records'] if r['id'] in newown and r.get('qualified')};progress=read(A/'本窗当前_范围与进度.json');progress.update(at=at,ids=sorted(newown),count=len(newown),self_verified_ids=sorted(done),self_verified_count=len(done),leader_pending_ids=sorted(done),leader_pending_count=len(done),remaining_count=len(newown-done),global_completed_ids=sorted(online),global_completed_count=161);write(A/'本窗当前_范围与进度.json',progress)
root.update(at=at,own_scope_count=len(newown),own_assigned_self_verified_count=len(done),own_assigned_leader_pending_count=len(done),global_completed_count=161,leader_accepted_count=161);write(A/'manifest.json',root)
ptr=read(A/'当前剩余.json');old=Path(ptr['manifest']);rem=read(old);remain={r['id']:r for r in rem['records']}
for sid in small:
 remain[sid]=copy.deepcopy(byid[sid]);remain[sid]['blocker']='visual_body_too_small_self_review0938'
rows=[r for sid,r in remain.items() if sid in newown-done];assert {r['id'] for r in rows}==newown-done
dest=A/('当前剩余_'+a.revision);assert not dest.exists();rem.update(at=at,previous_snapshot=str(old),previous_snapshot_sha256=sha(old),records=rows,ids=[r['id'] for r in rows],counts=dict(Counter(r['blocker'] for r in rows)),global_completed_count=161,own_unapproved_count=len(newown),self_verified_count=len(done),own_leader_pending_count=len(done),remaining_count=len(rows));write(dest/'manifest.json',rem)
for row in rows:write(dest/'逐款JSON'/(row['id']+'.json'),row)
ptr.update(at=at,manifest=str(dest/'manifest.json'),sha256=sha(dest/'manifest.json'),global_completed_count=161,own_unapproved_count=len(newown),own_pending_review=len(done),remaining=len(rows),counts=rem['counts']);write(A/'当前剩余.json',ptr)
index=A/('待审索引_'+a.revision)/'manifest.json';write(index,{'at':at,'ids':sorted(done),'records':[r for r in root['records'] if r['id'] in done],'leader_pending_count':len(done),'ready_for_gallery':False});write(A/'当前待审索引.json',{'at':at,'manifest':str(index),'count':len(done),'globally_approved_ids_excluded':True})
statepath=ART/'交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(statepath);remove={'state_of_survival-skin-'+sid for sid in rejected+small+duplicates};withdrawn=[e for e in state['qualified_events'] if e['key'] in remove];assert {e['key'] for e in withdrawn}=={'state_of_survival-skin-'+sid for sid in small}
state['qualified_events']=[e for e in state['qualified_events'] if e['key'] not in remove]
for e in withdrawn:state.setdefault('qualified_event_retractions',[]).append({'at':at,'event':e,'reason':'09:38 resubmission self-review removes tiny full-interval body','not_current_hour_negative_production':True})
state.update(checkpoint_at=at,SS_global_completed_count=161,SS_leader_approved_count=161,SS_leader_approved_ids=sorted(online),SS_leader_approved_manifest=str(agg),SS_own_assigned_self_verified_ids=sorted(done),SS_own_leader_pending_count=len(done),phase=f'SS线上已批161闭合；本窗{len(newown)}={len(done)}待审+{len(rows)}未过；007–009净新增仅1212/1213合并重报，不新增A事件。');write(statepath,state)
assert current_scope()['active']==newown
audit={'at':at,'approved4':approved,'rejected1':rejected,'duplicates4':duplicates,'resubmitted_ids':selected,'excluded18_count':len(exclusions),'exclusions':exclusions,'source_online_receipts':evidence,'partition':[161,len(newown),314-161-len(newown)],'own_pending':len(done),'own_remaining':len(rows),'self_review_events_retracted':withdrawn,'event_count':len(state['qualified_events']),'new_A_B_C':[0,0,0],'website_modified':False,'submitted_manifest':str(out/'manifest.json'),'submitted_manifest_sha256':sha(out/'manifest.json')};write(A/('验收回写_'+a.revision+'.json'),audit)
print(json.dumps({k:v for k,v in audit.items() if k in ['partition','own_pending','own_remaining','event_count','submitted_manifest','submitted_manifest_sha256','resubmitted_ids']},ensure_ascii=False))
