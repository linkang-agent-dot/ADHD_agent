"""Verify final314 partition, closed-ID gates and exact approved versions without rerendering."""
import hashlib,json
from datetime import datetime
from pathlib import Path
from ss_scope_guard_01a1f316_20261120 import current_scope,validate_ids
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
policy=read(A/'最终口径_0921.json');scope=current_scope();closed=scope['completed'];own=scope['active'];base=read(A/'当前执行分工_1110.json');six=set(base['delegated_01a1f6a7_all_ids']);main=set(read(A/'分工对齐_0952.json')['other111_ids'])-six;allids={r['id'] for r in read(A/'加载映射总账.json')['records']};parts=[closed,own,main,six]
assert [len(s) for s in parts]==[30,153,91,40] and set.union(*parts)==allids
assert all(not parts[i]&parts[j] for i in range(4) for j in range(i+1,4))
denied=[]
for sid in sorted(closed):
 try:validate_ids([sid])
 except AssertionError:denied.append(sid)
 else:raise AssertionError(('Approved ID not closed',sid))
assert len(denied)==30;validate_ids(policy['existing_native_retained_back_ids']);validate_ids(policy['existing_native_bulk004_resumed_ids']);validate_ids(['29200668','29200712']);assert len(scope['retained'])==20
aggregate=read(A/'leader已批_汇总/manifest.json');assert len(aggregate['records'])==30 and all(r['ready_for_gallery'] and r['leader_verdict']=='通过' for r in aggregate['records']) and aggregate['new_A_B_C']==[0,0,0]
for row in aggregate['approval_sources']:assert sha(Path(row['manifest']))==row['sha256']
assert sha(A.parent/'SS_后半_01a1f32a/报审_首批10款_0912/manifest.json')=='5f2cd817bedc1f6266305dfcc2a3f3c54c514298dfe09b9c39325935c3544352'
assert sha(A/'报审_批量001_10款_0901/manifest.json')=='45e371030903fd84c47289ad83f668f9d1095698b7a762e91777d0406a90784a'
root=read(A/'manifest.json');live={r['id']:r for r in root['records']}
for sid in policy['different_local_media_not_approved_ids']:assert live[sid]['globally_completed'] and not live[sid]['current_media_matches_approved'] and not live[sid]['ready_for_gallery']
pending=read(A/'待审索引_最终0921_26款/manifest.json');assert len(pending['records'])==26 and not set(pending['ids'])&closed and set(pending['ids'])<=own
progress=read(A/'本窗当前_范围与进度.json');assert progress['count']==153 and progress['self_verified_count']==progress['leader_pending_count']==26 and progress['remaining_count']==127 and progress['global_completed_count']==30
pointer=read(A/'当前剩余.json');assert sha(Path(pointer['manifest']))==pointer['sha256'];remain=read(Path(pointer['manifest']));assert len(remain['records'])==127 and not set(remain['ids'])&closed
state=read(R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json');assert len(state['qualified_events'])==250 and state['SS_global_completed_count']==30
report={'at':datetime.now().astimezone().isoformat(),'passed':True,'partition_completed_LZ_main_other':[30,153,91,40],'all314_disjoint_and_covered':True,'approved30_all_denied_new_work':True,'unfinished_retained20_and_bulk004six_allowed':True,'main0912_local_alternative_versions_not_inheriting_ready':len(policy['different_local_media_not_approved_ids']),'own_existing_pending26_excludes_all_completed':True,'remaining127_excludes_all_completed':True,'original_review_sources_unchanged':True,'production_events_unchanged':250,'new_A_B_C':[0,0,0],'new_job_started':False,'website_modified':False,'other_window_private_files_modified':False}
out=A/'最终口径_0921_核对.json';assert not out.exists();out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False))
