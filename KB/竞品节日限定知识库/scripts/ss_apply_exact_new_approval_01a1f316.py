"""Apply exact new leader-approved IDs before publication; preserve version bindings."""
import argparse,copy,json,hashlib
from ss_online_receipt_sources import resolve_receipt
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,j):p.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8')
def media_fields(row):
    if row.get('media_kind')=='static_native_preview':
        assert row.get('static_qualified') is True and row.get('dynamic_qualified') is False
        return ['cover','original_first_frame']
    return ['cover','detail','mp4','original_frames']
ap=argparse.ArgumentParser();ap.add_argument('--source',required=True);ap.add_argument('--ids',required=True);ap.add_argument('--authority',required=True);ap.add_argument('--output',required=True);ap.add_argument('--technical-approved-source',action='store_true',help='Ingest an existing formal approval for IDs in the technical transfer; never own production');ap.add_argument('--peer-approved-handoff',help='Formal external-owner handoff; requires exact peer approval receipt and media bindings');args=ap.parse_args()
out=Path(args.output);assert out.drive.upper()=='D:' and not (out/'执行核对.json').exists();out.mkdir(parents=True,exist_ok=True)
source=Path(args.source);m=read(source);ids=args.ids.split(',');assert len(ids)==len(set(ids));byid={str(x['id']):x for x in m['records']};assert set(ids)<=byid.keys()
closed=read(A/'已批闭集_最新.json');old=set(closed['completed_ids']);assert not old&set(ids),'Already-approved ID: acknowledge/version-check separately, never recount'
scope=read(A/'本窗当前_范围与进度.json');own_approved=set(ids)&set(scope['ids'])
assert not (args.technical_approved_source and args.peer_approved_handoff)
if args.peer_approved_handoff:
    handoff=read(Path(args.peer_approved_handoff));assert not own_approved and set(ids)<=set(handoff['ids'])
    assert m.get('ready_for_gallery') is True and m.get('leader_approved_count')==len(ids)
    receipt=Path(m['approval_receipt']);assert sha(receipt)==m['approval_receipt_sha256'];decision=read(receipt)
    assert set(ids)==set(decision['approved_ids'])
    frozen=Path(m['source_frozen_manifest']);assert sha(frozen)==m['source_frozen_manifest_sha256']==decision['source_manifest_sha256']
    frozen_rows={str(x['id']):x for x in read(frozen)['records']};bindings={x['id']:x for x in decision['exact_media_binding']}
    assert all(all(byid[sid][k]['sha256']==frozen_rows[sid][k]['sha256']==bindings[sid]['media_sha256'][k] for k in media_fields(byid[sid])) for sid in ids)
elif args.technical_approved_source:
    transferred=set(read(A/'技术15_让渡01a1f6a7_2200_执行覆盖.json')['transferred_unapproved_ids'])
    assert set(ids)<=transferred and not own_approved
    assert m.get('ready_for_gallery') is True and m.get('leader_verdict')=='approved'
    assert all(byid[sid].get('ready_for_gallery') is True for sid in ids)
    frozen=Path(m['source_manifest']);assert sha(frozen)==m['source_manifest_sha256']
    frozen_rows={str(x['id']):x for x in read(frozen)['records']}
    assert all(all(byid[sid][k]['sha256']==frozen_rows[sid][k]['sha256'] for k in media_fields(byid[sid])) for sid in ids)
else:
    assert set(ids)<=set(scope['ids'])
at=datetime.now().astimezone().isoformat()
authority=out/('协作窗正式批准引用.md' if args.technical_approved_source or args.peer_approved_handoff else 'leader_用户转交批准原文.md');authority.write_text(args.authority+'\n',encoding='utf-8')
online=set();proofs=[]
for p in (R/'美术资产').glob('SS*线上交付*.json'):
    resolved=resolve_receipt(p)
    if resolved is None:continue
    receipt,policy,bindings,proof=resolved
    online|={key.rsplit('-',1)[1] for key in bindings};proofs.append(proof)
completed=old|set(ids);assert online<=completed,'Fresh additional online approvals must be synced before this new direct approval'
formal=[]
for sid in ids:
    row=copy.deepcopy(byid[sid])
    for k in media_fields(row):
        p=Path(row[k]['path']);assert p.is_file() and p.stat().st_size==row[k]['bytes'] and sha(p)==row[k]['sha256'],(sid,k)
    row.update(qualified=True,ready_for_gallery=True,leader_verdict='approved_by_explicit_dispatch',approval_source_manifest=str(source),approval_source_manifest_sha256=sha(source),approval_authority=str(authority),approval_authority_sha256=sha(authority),approval_bound_to_exact_media_SHA=True,online_status='PASS' if sid in online else 'pending night admission',approved_not_online_cleanup_forbidden=sid not in online)
    formal.append(row)
pending_ptr=read(A/'当前待审索引.json');pending_preflight=read(Path(pending_ptr['manifest']));pending_versions={x['id']:x for x in pending_preflight['records']}
assert all(pending_versions[sid]['combined_media_sha256']==byid[sid]['combined_media_sha256'] for sid in own_approved),'Pending version differs: separate replacement candidate before mutating approval ledger'
formalpath=out/'approved_manifest.json';write(formalpath,{'at':at,'ids':ids,'records':formal,'configuration_count':len(ids),'leader_accepted_count':len(ids),'ready_for_gallery':True,'source_frozen_manifest':str(source),'source_frozen_manifest_sha256':sha(source),'authority':str(authority),'authority_sha256':sha(authority),'new_A_B_C':[0,0,0]})
for name in ['已批闭集_最新.json','本窗当前_范围与进度.json','当前待审索引.json','当前剩余.json']:(out/('previous_'+name)).write_bytes((A/name).read_bytes())
aggpath=A/'leader已批_汇总/manifest.json';agg=read(aggpath);(out/'previous_approved_manifest.json').write_bytes(aggpath.read_bytes());agg['records']+=formal;agg.update(at=at,ids=sorted(completed),configuration_count=len(completed),leader_accepted_count=len(completed));agg.setdefault('direct_approval_sources',[]).append({'path':str(formalpath),'sha256':sha(formalpath),'ids':ids});write(aggpath,agg)
own=set(scope['ids'])-set(ids);pending=set(scope['leader_pending_ids'])-set(ids);verified=set(scope['self_verified_ids'])-set(ids);helper=set(read(A/'技术15_让渡01a1f6a7_2200_执行覆盖.json')['transferred_unapproved_ids'])-completed;main=314-len(completed)-len(own)-len(helper);assert main>=0
static_pending=sum(x.get('media_kind')=='static_native_preview' for x in pending_preflight['records'] if x['id'] in pending);dynamic_pending=len(pending)-static_pending
closed.update(at=at,completed_ids=sorted(completed),completed_count=len(completed),approved_manifest_sha256=sha(aggpath),online_ids=sorted(online),online_count=len(online),approved_pending_online_ids=sorted(completed-online),partition_completed_own_main_other=[len(completed),len(own),main,len(helper)],latest_direct_approval={'manifest':str(formalpath),'sha256':sha(formalpath),'ids':ids});write(A/'已批闭集_最新.json',closed)
scope.update(at=at,ids=sorted(own),count=len(own),self_verified_ids=sorted(verified),self_verified_count=len(verified),leader_pending_ids=sorted(pending),leader_pending_count=len(pending),remaining_count=len(own-pending),dynamic_pending_count=dynamic_pending,static_pending_count=static_pending,global_completed_ids=sorted(completed),global_completed_count=len(completed),globally_online_count=len(online),technical_helper_count=len(helper),approved_pending_online_ids=sorted(completed-online));write(A/'本窗当前_范围与进度.json',scope)
ptr=read(A/'当前待审索引.json');previous=Path(ptr['manifest']);idx=read(previous);versions={x['id']:x for x in idx['records']};assert all(versions[sid]['combined_media_sha256']==byid[sid]['combined_media_sha256'] for sid in own_approved),'Pending version differs: keep it in an approved-ID replacement queue before closing'
idx['records']=[x for x in idx['records'] if x['id'] in pending];idx.update(at=at,ids=sorted(pending),configuration_count=len(pending),qualified_count=len(pending),leader_pending_count=len(pending),submitted_pending_count=len(pending),dynamic_candidate_count=dynamic_pending,static_candidate_count=static_pending,own_unapproved_count=len(own),global_completed_count=len(completed),previous_manifest=str(previous),previous_manifest_sha256=sha(previous));index=out/'current_pending_manifest.json';write(index,idx);ptr.update(at=at,manifest=str(index),sha256=sha(index),count=len(pending),submitted_pending_count=len(pending),dynamic_pending_count=dynamic_pending,static_pending_count=static_pending,own_unapproved_count=len(own),global_completed_count=len(completed));write(A/'当前待审索引.json',ptr)
ptr=read(A/'当前剩余.json');rem=read(Path(ptr['manifest']));rem.update(at=at,own_unapproved_count=len(own),own_leader_pending_count=len(pending),global_completed_count=len(completed));rp=out/'current_static_manifest.json';write(rp,rem);ptr.update(at=at,manifest=str(rp),sha256=sha(rp),global_completed_count=len(completed),own_unapproved_count=len(own),own_pending_review=len(pending));write(A/'当前剩余.json',ptr)
formalbyid={x['id']:x for x in formal};root=read(A/'manifest.json');root['records']=[formalbyid.get(x['id'],x) for x in root['records']];root.update(at=at,SS_static_pending_count=static_pending,SS_dynamic_pending_count=dynamic_pending,global_completed_ids=sorted(completed),global_completed_count=len(completed),scope_count=len(own),own_scope_count=len(own),own_unapproved_scope_count=len(own),own_unapproved_count=len(own),own_unapproved_self_verified_count=len(verified),own_unapproved_remaining_count=len(own-pending),own_assigned_leader_pending_count=len(pending),approved_manifest_sha256=sha(aggpath));write(A/'manifest.json',root)
sp=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(sp);state.update(checkpoint_at=at,SS_global_completed_count=len(completed),SS_leader_approved_count=len(completed),SS_leader_approved_ids=sorted(completed),SS_own_assigned_self_verified_ids=sorted(verified),SS_own_leader_pending_count=len(pending),SS_global_online_count=len(online),phase=f'SS已批{len(completed)}/线上{len(online)}；本窗{dynamic_pending}动态+{static_pending}静图待批，未出{len(own-pending)}；已批未上不提前清理')
state['sprint'].update(globally_approved=len(completed),globally_online=len(online),pending_leader=len(pending),own_scope=len(own),production_remaining=len(own-pending),static_pending_count=static_pending,eta=f'{dynamic_pending}动态+{static_pending}合格静图待视觉验收；未出{len(own-pending)}，389封面替换另单，技术{len(helper)}归协作');write(sp,state)
proof={'at':at,'approved_exact_ids':ids,'approved_count':len(completed),'online_count':len(online),'approved_pending_online_ids':sorted(completed-online),'partition':[len(completed),len(own),main,len(helper)],'own_pending':len(pending),'own_remaining_production':len(own-pending),'own_static_pending':static_pending,'own_dynamic_pending':dynamic_pending,'new_A_B_C':[0,0,0],'new_AWM':0,'new_deletions':0};write(out/'执行核对.json',proof)
from ss_scope_guard_01a1f316_20261120 import current_scope
assert current_scope()['active']==own
print(json.dumps(proof,ensure_ascii=False))
