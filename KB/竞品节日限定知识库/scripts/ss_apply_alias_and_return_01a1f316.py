"""Apply an explicit leader alias/counting decision and withdraw rejected candidates."""
import argparse,copy,hashlib,json
from datetime import datetime
from pathlib import Path
from ss_online_receipt_sources import resolve_receipt
from ss_scope_guard_01a1f316_20261120 import current_scope

R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316'
STATE=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,j):p.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8')
ap=argparse.ArgumentParser();ap.add_argument('--canonical',required=True);ap.add_argument('--aliases',required=True);ap.add_argument('--returned',required=True);ap.add_argument('--source',required=True);ap.add_argument('--authority',required=True);ap.add_argument('--output',required=True);args=ap.parse_args()
aliases=args.aliases.split(',');returned=args.returned.split(',');assert len(set(aliases+returned))==len(aliases)+len(returned)
out=Path(args.output);assert out.drive.upper()=='D:' and not (out/'执行回执.json').exists();out.mkdir(parents=True,exist_ok=True)
closed=read(A/'已批闭集_最新.json');scope=read(A/'本窗当前_范围与进度.json');old=set(closed['completed_ids'])
assert args.canonical in old and set(aliases+returned)==set(scope['ids'])==set(scope['leader_pending_ids'])
ptr=read(A/'当前待审索引.json');previous=Path(ptr['manifest']);assert sha(previous)==ptr['sha256'];index=read(previous);rows={x['id']:x for x in index['records']}
source=Path(args.source);source_rows={x['id']:x for x in read(source)['records']};assert set(aliases+returned)<=source_rows.keys()
aggpath=Path(closed['approved_manifest']);agg=read(aggpath);canonical=copy.deepcopy(next(x for x in agg['records'] if x['id']==args.canonical))
published=resolve_receipt(Path(canonical['online_delivery_receipt']));assert published is not None
assert canonical['key'] in published[2]
published_row=published[2][canonical['key']]['row']
for k in ['cover','detail','mp4','original_frames']:
    assert canonical[k]['sha256']==published_row[k]['sha256']
    if k!='original_frames':assert sha(Path(canonical[k]['path']))==canonical[k]['sha256']
archive=Path(canonical['original_frames']['path'])
if not archive.exists():
    cleanup=read(A/'已批原帧ZIP授权清理_当前索引.json')
    matches=[x for x in cleanup['deleted_frame_archives'] if x['path'].lower()==str(archive).lower() and x['sha256']==canonical['original_frames']['sha256']]
    assert matches,'Canonical archive missing without authorized cleanup evidence'
    canonical['original_frames'].update(status='原帧已按授权清理',availability='removed_by_authorized_cleanup',cleanup_index=str(A/'已批原帧ZIP授权清理_当前索引.json'),do_not_restore_or_rerecord=True)
state=read(STATE);removed_events=[e for e in state['qualified_events'] if e['key'].rsplit('-',1)[-1] in set(aliases+returned)]
assert len(removed_events)==len(aliases)+len(returned)
for p in [aggpath,A/'已批闭集_最新.json',A/'本窗当前_范围与进度.json',A/'当前待审索引.json',A/'当前剩余.json',A/'manifest.json',STATE]:
    (out/('previous_'+p.name)).write_bytes(p.read_bytes())
at=datetime.now().astimezone().isoformat();authority=out/'leader_用户转交业务裁定.md';authority.write_text(args.authority+'\n',encoding='utf-8')
formal=[]
for sid in aliases:
    row=copy.deepcopy(rows[sid]);variant={k:copy.deepcopy(row[k]) for k in ['cover','detail','mp4','original_frames']}
    for k in ['cover','detail','mp4','original_frames']:row[k]=copy.deepcopy(canonical[k])
    row.update(qualified=True,ready_for_gallery=True,leader_verdict='approved_alias_by_explicit_leader_decision',is_same_image_alias=True,alias_of=canonical['key'],canonical_id=args.canonical,canonical_key=canonical['key'],independent_appearance_count=0,new_appearance_count=0,alias_semantics='leader-directed gallery display/counting alias, not a claim that original prefabs or character portraits are identical',retained_variant_media_not_approved_for_independent_display=variant,alias_authority=str(authority),alias_authority_sha256=sha(authority),canonical_approved_source_manifest=canonical['approval_source_manifest'],canonical_approved_source_manifest_sha256=canonical['approval_source_manifest_sha256'],online_status='pending alias configuration admission; canonical itself already published',approved_not_online_cleanup_forbidden=True,display_note='按leader23:01作为0149同图别名展示；原角色贴花差异证据保留，不独立计外观',combined_media_sha256=canonical['combined_media_sha256'])
    formal.append(row)
formalpath=out/'approved_alias_manifest.json';write(formalpath,{'at':at,'ids':aliases,'records':formal,'configuration_count':len(aliases),'approved_alias_configuration_count':len(aliases),'independent_appearance_count':0,'canonical_id':args.canonical,'canonical_key':canonical['key'],'ready_for_gallery':True,'authority':str(authority),'authority_sha256':sha(authority),'source_review_manifest':str(source),'source_review_manifest_sha256':sha(source),'new_A_B_C':[0,0,0]})
remaining=[]
for sid in returned:
    row=copy.deepcopy(rows[sid]);reason='主体不可见，待查原启用/相机与有效主体' if sid=='29201474' else '旧放大封面退回；正常规格恢复版仍未获批，按23:01重取景要求续做，不再靠放大原像素'
    row.update(qualified=False,ready_for_gallery=False,leader_verdict='returned_by_leader2301',leader_review_hold=True,self_review_hold=True,blocker='leader2301_requires_new_visible_body_framing',reason=reason,last_leader_rejected_source_cover=copy.deepcopy(source_rows[sid]['cover']),last_leader_rejected_source_manifest=str(source),last_leader_rejected_source_manifest_sha256=sha(source),latest_available_normal_resolution_is_not_approved=sid!='29201474')
    remaining.append(row)
completed=old|set(aliases);helper=set(read(A/'技术15_让渡01a1f6a7_2200_执行覆盖.json')['transferred_unapproved_ids'])-completed;own=set(returned);main=314-len(completed)-len(own)-len(helper);assert main>=0
agg['records']+=formal;agg.update(at=at,ids=sorted(completed),configuration_count=len(completed),leader_accepted_count=len(completed),approved_alias_configuration_count=sum(bool(x.get('is_same_image_alias')) for x in agg['records']));agg.setdefault('explicit_alias_decisions',[]).append({'manifest':str(formalpath),'sha256':sha(formalpath),'ids':aliases,'canonical_id':args.canonical,'independent_new_appearances':0});write(aggpath,agg)
online=set(closed['online_ids']);closed.update(at=at,completed_ids=sorted(completed),completed_count=len(completed),approved_manifest_sha256=sha(aggpath),approved_pending_online_ids=sorted(completed-online),partition_completed_own_main_other=[len(completed),len(own),main,len(helper)],approved_alias_configuration_count=agg['approved_alias_configuration_count']);write(A/'已批闭集_最新.json',closed)
scope.update(at=at,ids=sorted(own),count=len(own),self_verified_ids=[],self_verified_count=0,leader_pending_ids=[],leader_pending_count=0,remaining_count=len(own),dynamic_pending_count=0,static_pending_count=0,global_completed_ids=sorted(completed),global_completed_count=len(completed),technical_helper_count=len(helper));write(A/'本窗当前_范围与进度.json',scope)
pending=out/'当前待审0.json';write(pending,{'at':at,'ids':[],'records':[],'configuration_count':0,'qualified_count':0,'leader_pending_count':0,'submitted_pending_count':0,'own_unapproved_count':len(own),'dynamic_candidate_count':0,'static_candidate_count':0,'ready_for_gallery':False,'completed_or_returned_previous_manifest':str(previous),'completed_or_returned_previous_manifest_sha256':sha(previous),'source_alias_decision':str(formalpath),'returned_ids':returned,'new_A_B_C':[0,0,0]})
ptr.update(at=at,manifest=str(pending),sha256=sha(pending),count=0,submitted_pending_count=0,own_unapproved_count=len(own),remaining_count=len(own),dynamic_pending_count=0,static_pending_count=0,global_completed_count=len(completed));write(A/'当前待审索引.json',ptr)
rp=out/'当前剩余3.json';write(rp,{'at':at,'ids':returned,'records':remaining,'remaining_count':len(remaining),'own_unapproved_count':len(own),'own_leader_pending_count':0,'global_completed_count':len(completed),'counts':{'leader_returned_new_framing':len(remaining)},'new_A_B_C':[0,0,0]})
remaining_ptr=read(A/'当前剩余.json');remaining_ptr.update(at=at,manifest=str(rp),sha256=sha(rp),remaining=len(own),own_unapproved_count=len(own),own_pending_review=0,global_completed_count=len(completed),counts={'leader_returned_new_framing':len(remaining)});write(A/'当前剩余.json',remaining_ptr)
updates={x['id']:x for x in formal+remaining};root=read(A/'manifest.json');root['records']=[updates.get(x['id'],x) for x in root['records']];root.update(at=at,scope_count=len(own),own_scope_count=len(own),own_unapproved_scope_count=len(own),own_unapproved_count=len(own),own_unapproved_self_verified_count=0,own_unapproved_remaining_count=len(own),own_assigned_leader_pending_count=0,SS_dynamic_pending_count=0,SS_static_pending_count=0,global_completed_ids=sorted(completed),global_completed_count=len(completed),approved_manifest_sha256=sha(aggpath));write(A/'manifest.json',root)
state['qualified_events']=[e for e in state['qualified_events'] if e not in removed_events]
for e in removed_events:state['qualified_event_retractions'].append({'at':at,'event':e,'reason':'leader23:01 classifies as0149same-image alias; not independent appearance' if e['key'].rsplit('-',1)[-1] in aliases else 'leader23:01 returned pending visible-body/native framing; prior candidate not qualified','not_current_hour_negative_production':True})
state.update(checkpoint_at=at,SS_own_assigned_self_verified_ids=[],SS_own_leader_pending_count=0,SS_own_unapproved_count=len(own),SS_leader_approved_ids=sorted(completed),SS_leader_approved_count=len(completed),SS_global_completed_count=len(completed),SS_review_manifest=str(pending),SS_review_manifest_sha256=sha(pending),SS_remaining_manifest=str(rp),phase='23:01待审清零：18已批+9按0149别名；3退回待重取景，静图16已批，技术15已移交收口')
state['sprint'].update(globally_approved=len(completed),own_scope=len(own),pending_leader=0,production_remaining=len(own),ready_delivery=str(out/'README.md'),eta='3退回待重取景；原余31中的静图16已批、技术15已正式移交后续收口，不重复开工',first_time_qualified_this_step=0,requalified_this_step=0,alias_configuration_count=len(aliases),alias_independent_appearance_count=0)
write(STATE,state)
proof={'at':at,'canonical':args.canonical,'approved_alias_ids':aliases,'returned_ids':returned,'own_pending':0,'own_remaining':len(own),'partition':[len(completed),len(own),main,len(helper)],'qualification_withdrawals':{'aliases':len(aliases),'returned':len(returned)},'unique_qualified_events_after':len(state['qualified_events']),'new_appearances':0,'new_AWM':0}
write(out/'执行回执.json',proof);assert current_scope()['active']==own
print(json.dumps(proof,ensure_ascii=False))
