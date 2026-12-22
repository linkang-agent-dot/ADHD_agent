"""Close newly published exact approved IDs without changing frozen review files."""
import argparse,copy,json,hashlib
from ss_online_receipt_sources import resolve_receipt
from datetime import datetime
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,j):p.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8')
def media_fields(row):
    if row.get('media_kind')=='static_native_preview':
        assert row.get('static_qualified') is True and row.get('dynamic_qualified') is False
        return ['cover','original_first_frame']
    return ['cover','detail','mp4','original_frames']
ap=argparse.ArgumentParser();ap.add_argument('--output',required=True);args=ap.parse_args();out=Path(args.output)
assert out.drive.upper()=='D:';out.mkdir(parents=True,exist_ok=True)
closed=read(A/'已批闭集_最新.json');old=set(closed['completed_ids']);online={};evidence=[]
receipts=[]
for p in (R/'美术资产').glob('SS*线上交付*.json'):
    resolved=resolve_receipt(p)
    if resolved is not None:receipts.append((resolved[0].get('accepted_at',''),p,resolved))
for _,p,(j,policy,bindings,proof) in sorted(receipts,key=lambda x:(x[0],x[1].name)):
    for key,binding in bindings.items():
        sid=key.rsplit('-',1)[1];row=copy.deepcopy(binding['row'])
        row.update(qualified=True,ready_for_gallery=True,leader_verdict='已批；线上交付清单闭合',approval_source_manifest=binding['source_manifest'],approval_source_manifest_sha256=binding['source_manifest_sha256'],online_delivery_receipt=str(p),online_delivery_receipt_sha256=sha(p),approval_authority=policy.get('authority'),approval_authority_label=policy.get('authority_label'),approval_bound_to_exact_media_SHA=True)
        if sid in j.get('quality_warning_ids',[]) or sid in policy.get('quality_warning_ids',[]):row['warnings']=list(dict.fromkeys(row.get('warnings',[])+['主体偏小·待重取景']))
        online[sid]=row
    evidence.append(proof)
completed=old|set(online);added=set(online)-old
prior_online=set(closed.get('online_ids',old))
newly_online=set(online)-prior_online
assert prior_online<=set(online),'Previously published IDs disappeared from the online receipt ledger'
if not added and not newly_online:print('NO_NEW_ONLINE_IDS; existing direct approvals retained');raise SystemExit(0)
scope=read(A/'本窗当前_范围与进度.json');own=set(scope['ids'])-added
pending=set(scope['leader_pending_ids'])-added;verified=set(scope['self_verified_ids'])-added
transfer=read(A/'技术15_让渡01a1f6a7_2200_执行覆盖.json');helper=set(transfer['transferred_unapproved_ids'])-completed
main=314-len(completed)-len(own)-len(helper);assert main>=0
pending_sources=read(Path(read(A/'当前待审索引.json')['manifest']))['records'];static_pending=sum(x.get('media_kind')=='static_native_preview' for x in pending_sources if x['id'] in pending);dynamic_pending=len(pending)-static_pending
at=datetime.now().astimezone().isoformat()
for name in ['已批闭集_最新.json','本窗当前_范围与进度.json','当前待审索引.json','当前剩余.json']:
    (out/('previous_'+name)).write_bytes((A/name).read_bytes())
aggpath=A/'leader已批_汇总/manifest.json';aggregate=read(aggpath);(out/'previous_approved_manifest.json').write_bytes(aggpath.read_bytes())
approved_rows={row['id']:row for row in aggregate['records']}
for sid in newly_online&old:
    assert all(approved_rows[sid][k]['sha256']==online[sid][k]['sha256'] for k in media_fields(approved_rows[sid])),('Online media differs from exact direct approval; require explicit replacement approval',sid)
    approved_rows[sid].update(online_status='PASS',online_delivery_receipt=online[sid]['online_delivery_receipt'],online_delivery_receipt_sha256=online[sid]['online_delivery_receipt_sha256'],approved_not_online_cleanup_forbidden=False)
aggregate['records']=[approved_rows[row['id']] for row in aggregate['records']]+[online[sid] for sid in sorted(added)];aggregate.update(at=at,ids=sorted(completed),configuration_count=len(completed),leader_accepted_count=len(completed),online_count=len(online));aggregate['approval_receipts']=evidence;write(aggpath,aggregate)
closed.update(at=at,completed_ids=sorted(completed),completed_count=len(completed),online_ids=sorted(online),online_count=len(online),approved_pending_online_ids=sorted(completed-set(online)),approved_manifest_sha256=sha(aggpath),partition_completed_own_main_other=[len(completed),len(own),main,len(helper)],latest_online_closure_sources=evidence);write(A/'已批闭集_最新.json',closed)
scope.update(at=at,ids=sorted(own),count=len(own),self_verified_ids=sorted(verified),self_verified_count=len(verified),leader_pending_ids=sorted(pending),leader_pending_count=len(pending),remaining_count=len(own-pending),dynamic_pending_count=dynamic_pending,static_pending_count=static_pending,global_completed_ids=sorted(completed),global_completed_count=len(completed),globally_online_count=len(online),approved_pending_online_ids=sorted(completed-set(online)),technical_helper_count=len(helper));write(A/'本窗当前_范围与进度.json',scope)
ptr=read(A/'当前待审索引.json');oldindex=Path(ptr['manifest']);index=read(oldindex);index['records']=[row for row in index['records'] if row['id'] in pending];assert len(index['records'])==len(pending)
index.update(at=at,ids=sorted(pending),leader_pending_count=len(pending),configuration_count=len(pending),qualified_count=len(pending),static_candidate_count=static_pending,dynamic_candidate_count=dynamic_pending,submitted_pending_count=len(pending)-len(index.get('self_review_defer_ids',[]))-len(index.get('leader_hold_ids',[])),own_unapproved_count=len(own),global_completed_count=len(completed),previous_manifest=str(oldindex),previous_manifest_sha256=sha(oldindex));write(out/'pending_manifest.json',index)
ptr.update(at=at,manifest=str(out/'pending_manifest.json'),sha256=sha(out/'pending_manifest.json'),count=len(pending),static_pending_count=static_pending,dynamic_pending_count=dynamic_pending,submitted_pending_count=index['submitted_pending_count'],own_unapproved_count=len(own),global_completed_count=len(completed));write(A/'当前待审索引.json',ptr)
ptr=read(A/'当前剩余.json');remaining=read(Path(ptr['manifest']));remaining.update(at=at,global_completed_count=len(completed),own_unapproved_count=len(own),own_leader_pending_count=len(pending));write(out/'remaining_manifest.json',remaining)
ptr.update(at=at,manifest=str(out/'remaining_manifest.json'),sha256=sha(out/'remaining_manifest.json'),global_completed_count=len(completed),own_unapproved_count=len(own),own_pending_review=len(pending));write(A/'当前剩余.json',ptr)
root=read(A/'manifest.json');root['records']=[approved_rows.get(row['id'],row) if row['id'] in newly_online else row for row in root['records']];root.update(at=at,SS_static_pending_count=static_pending,SS_dynamic_pending_count=dynamic_pending,scope_count=len(own),own_scope_count=len(own),own_unapproved_scope_count=len(own),own_unapproved_count=len(own),own_unapproved_self_verified_count=len(verified),own_unapproved_remaining_count=len(own-pending),own_assigned_leader_pending_count=len(pending),global_completed_ids=sorted(completed),global_completed_count=len(completed),global_online_count=len(online),approved_manifest_sha256=sha(aggpath));write(A/'manifest.json',root)
sp=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(sp);state.update(checkpoint_at=at,SS_global_completed_count=len(completed),SS_leader_approved_count=len(completed),SS_leader_approved_ids=sorted(completed),SS_global_online_count=len(online),SS_own_assigned_self_verified_ids=sorted(verified),SS_own_leader_pending_count=len(pending),phase=f'SS已批{len(completed)}/线上{len(online)}；本窗{len(own)}={dynamic_pending}动态+{static_pending}静图待审，未出{len(own-pending)}；技术{len(helper)}归协作窗')
state['sprint'].update(globally_approved=len(completed),globally_online=len(online),pending_leader=len(pending),production_remaining=len(own-pending),own_scope=len(own),static_pending_count=static_pending,eta=f'{dynamic_pending}动态+{static_pending}合格静图待视觉验收；未出{len(own-pending)}；已批未上线{len(completed-set(online))}，封面替换另单；技术{len(helper)}归01a1f6a7');write(sp,state)
proof={'at':at,'newly_closed_ids':sorted(added),'newly_online_ids':sorted(newly_online),'online_evidence':evidence,'partition':[len(completed),len(own),main,len(helper)],'online_count':len(online),'pending':len(pending),'remaining':len(own-pending),'new_A_B_C':[0,0,0],'new_AWM':0,'qualified_event_count_unchanged':len(state['qualified_events'])};write(out/'closure_receipt.json',proof)
from ss_scope_guard_01a1f316_20261120 import current_scope
assert current_scope()['active']==own
print(json.dumps({k:v for k,v in proof.items() if k!='online_evidence'},ensure_ascii=False))
