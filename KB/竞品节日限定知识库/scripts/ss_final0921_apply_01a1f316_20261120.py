"""Apply final leader policy: globally approved IDs closed; finish existing native captures without recounting."""
import copy,hashlib,json,shutil,zipfile
from collections import Counter
from datetime import datetime
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';M=A.parent/'SS_后半_01a1f32a';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
ids='29201419,29201479,29201179,29201180,29201418,29201259,29201257,29201258,29201417,29201249'.split(',');S=M/'报审_首批10款_0912/manifest.json';sourcehash='5f2cd817bedc1f6266305dfcc2a3f3c54c514298dfe09b9c39325935c3544352';assert sha(S)==sourcehash;s=read(S);assert s['ids']==ids and len(s['records'])==10
aggregate=A/'leader已批_汇总';previous=read(aggregate/'manifest.json');previous_sha=sha(aggregate/'manifest.json');assert previous['leader_accepted_count']==20
closed=set(previous['ids'])|set(ids);assert len(closed)==30
base=set(read(A/'当前执行分工_1110.json')['own_ids']);original37=set(read(M/'37在途归还LZ_裁定0859_0920.json')['delegated_ids']);own=base-closed;retained=original37-closed
print(json.dumps({'base':len(base),'completed_intersection':len(base&closed),'unapproved':len(own),'retained_unapproved_back':len(retained),'retained_closed':len(original37&closed)},ensure_ascii=False),flush=True)
assert len(base)==173 and len(own)==153 and retained<=own
root=read(A/'manifest.json');byid={r['id']:r for r in root['records']};done=sorted(set(byid)&own);assert len(done)==26
back004=read(A/'bulk004交回主城_0906补达/manifest.json');resume=set(back004['ids'])-closed;assert resume=={'29201189','29201190','29201472','29201475','29201178','29201052'}
# Original native capture evidence for the six unapproved bulk004 IDs is local; no new rental.
native_proofs=[]
for sid in sorted(resume):
 if sid in byid:
  rec=byid[sid];assert rec['qualified'];frames=Path(rec['original_frames']['path']);assert frames.is_file() and frames.stat().st_size==rec['original_frames']['bytes'];native_proofs.append({'id':sid,'native_job':rec['source_native_job'],'native_input':rec['source_native_input'],'original_frame_archive':str(frames),'original_frames_sha256':rec['original_frames']['sha256'],'self_review_passed':True})
 else:
  assert sid=='29201052';job='20261120-032520-1b0026';export=E/'导出作业/20261120-033405-9eb80d';p=export/'out'/sid/'probe.json';pr=read(p);assert pr['phase']=='done' and pr['frames']>0 and read(export/'job_status.json')['state']=='passed';archive=export/'out'/sid/'native_frames.zip';assert archive.is_file()
  with zipfile.ZipFile(archive) as z:assert len([n for n in z.namelist() if n.startswith('frames/frame_') and n.endswith('.png')])==pr['frames']
  native_proofs.append({'id':sid,'native_job':job,'encode_job':'20261120-033405-9eb80d','probe':str(p),'probe_sha256':sha(p),'original_frame_archive':str(archive),'original_frames_sha256':sha(archive),'frames':pr['frames'],'self_review_passed':False,'warning':'Original V8 capture complete, body extremely small; not qualified. Original frames retained in verified encoder ZIP; no duplicate loose native download asserted.'})
statefile=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(statefile);events=copy.deepcopy(state['qualified_events']);at=datetime.now().astimezone().isoformat();D=A/'leader已批_主城0912_最终0921';assert not D.exists();records=[];keys=['cover','detail','mp4','original_frames']
for original in s['records']:
 rec=copy.deepcopy(original);assert rec['id'] in closed and rec['qualified']
 for key in keys:
  info=rec[key];p=Path(info['path']);assert p.is_file() and p.stat().st_size==info['bytes'] and sha(p)==info['sha256']
 assert hashlib.sha256(''.join(rec[k]['sha256'] for k in keys).encode()).hexdigest()==rec['combined_media_sha256']
 rec.update(leader_verdict='通过',ready_for_gallery=True,leader_confirmation_time='2026-11-20 09:21',leader_confirmation_received_at=at,approval_time_note='09:21 confirms this exact0912 batch was already approved; original first-approval timestamp not restated.',approval_source_manifest=str(S),approval_source_manifest_sha256=sourcehash,no_reencoding_or_resubmission_by_ID=True)
 records.append(rec)
D.mkdir();formal=copy.deepcopy(s);formal.update(at=at,records=records,leader_accepted_count=10,leader_pending_count=0,ready_for_gallery=True,leader_confirmation_time='2026-11-20 09:21',source_frozen_manifest=str(S),source_frozen_manifest_sha256=sourcehash,original_batch_A_B_C=s.get('new_A_B_C'),new_A_B_C=[0,0,0],confirmation_only_already_delivered_to_night_by_leader=True);write(D/'manifest.json',formal)
for rec in records:write(D/'逐款JSON'/(rec['id']+'.json'),rec)
for key,hkey in [('contact_sheet','contact_sheet_sha256'),('native_contact_sheet','native_contact_sheet_sha256')]:
 p=Path(s[key]);assert sha(p)==s[hkey];shutil.copyfile(p,D/p.name)
history=aggregate/'历史_20款_0901';assert not history.exists();history.mkdir();(history/'manifest.json').write_bytes((aggregate/'manifest.json').read_bytes());assert sha(history/'manifest.json')==previous_sha
allrecords=previous['records']+records;assert len(allrecords)==30 and len({r['id'] for r in allrecords})==30
allm=copy.deepcopy(previous);allm.update(at=at,ids=[r['id'] for r in allrecords],records=allrecords,configuration_count=30,appearance_count=30,leader_accepted_count=30,leader_confirmation_time='2026-11-20 09:21',no_reencoding_or_resubmission_by_ID=True,new_A_B_C=[0,0,0]);allm['approval_sources'].append({'manifest':str(D/'manifest.json'),'sha256':sha(D/'manifest.json')});write(aggregate/'manifest.json',allm)
(aggregate/'README.md').write_text('# SS最终口径：已批30，均已完成\n\n首10＋LZ批量00110＋主城窗0912精确10。leader09:21确认都已交夜班接库；不按产出窗口区分完成状态，不再编码/报审/重计这些ID。此manifest只绑定各原批准媒体版本，本窗同ID其他版本不继承ready。旧20汇总见历史_20款_0901。新A/B/C=0，未改网页。\n',encoding='utf-8')
(D/'README.md').write_text('# 主城窗0912精确10：leader最终确认已批\n\n'+','.join(ids)+'。09:21确认已完成并交夜班接库；这里只登记原0912冻结版本，未重渲染/重报审/计新增。四类媒体SHA一致，其他同ID版本不得继承ready。主城窗原文件未改。\n',encoding='utf-8')
combo=lambda r:r.get('combined_media_sha256') or hashlib.sha256(''.join(r[k]['sha256'] for k in ['cover','detail','mp4','original_frames']).encode()).hexdigest()
approved_by_id={r['id']:r for r in allrecords};different=[]
for sid,rec in byid.items():
 if sid in closed:
  approved=approved_by_id[sid];same=combo(rec)==combo(approved);rec.update(globally_completed=True,completion_authority='leader09:21 final policy',approved_version_manifest=str(D/'manifest.json') if sid in ids else rec.get('approval_source_manifest',str(aggregate/'manifest.json')),current_media_matches_approved=same,completion_source_combined_media_sha256=combo(approved),no_further_encoding_or_resubmission=True)
  if same:rec.update(leader_verdict='通过',ready_for_gallery=True)
  else:rec.update(leader_verdict='completed_ID_other_exact_version_approved',ready_for_gallery=False);different.append(sid)
 elif sid in own:rec.update(pending_finish_owner='01a1f316',delegation_status='final0921_existing_native_owner_finishes',delegated_to=None,counted_in_own_scope=True)
root.update(at=at,records=list(byid.values()),leader_accepted_count=30,global_completed_ids=sorted(closed),global_completed_count=30,approved_manifest=str(aggregate/'manifest.json'),approved_manifest_sha256=sha(aggregate/'manifest.json'),own_unapproved_scope_count=153,own_unapproved_self_verified_count=26,own_unapproved_remaining_count=127,ready_for_gallery=False,completion_policy='Approved IDs closed globally, only canonical exact media ready; unfinished native owner finishes.');write(A/'manifest.json',root)
# Reintroduce the held1052 to this window; keep prior snapshots frozen.
old_snapshot=read(Path(read(A/'当前剩余.json')['manifest']));remaining={r['id']:copy.deepcopy(r) for r in old_snapshot['records'] if r['id'] in own};held=next(r for r in back004['records'] if r['id']=='29201052');remaining['29201052']=copy.deepcopy(held);remaining['29201052'].update(delegated_to=None,pending_finish_owner='01a1f316',counted_in_01a1f316_scope=True);assert len(remaining)==127 and not set(remaining)&closed
N=A/'当前剩余_最终0921';assert not N.exists();N.mkdir()
for rec in remaining.values():write(N/'逐款JSON'/(rec['id']+'.json'),rec)
snapshot=copy.deepcopy(old_snapshot);snapshot.update(at=at,scope_count=153,scope_note='Active scope contains only unapproved IDs; global completed30 separate.',self_verified_count=26,leader_status='Global30 approved/delivered; own26 existing self-reviewed pending, remaining127 unresolved.',global_completed_count=30,own_leader_pending_count=26,remaining_count=127,ids=sorted(remaining),records=[remaining[sid] for sid in sorted(remaining)],counts=dict(Counter(r['blocker'] for r in remaining.values())));write(N/'manifest.json',snapshot)
progress={'at':at,'authority':'leader2026-11-20 09:21 final, overrides earlier conflicting ownership messages','ids':sorted(own),'count':153,'scope_note':'Only unfinished IDs; global30 already completed separate.','self_verified_ids':done,'self_verified_count':26,'leader_approved_ids':[],'leader_approved_count':0,'leader_pending_ids':done,'leader_pending_count':26,'remaining_count':127,'global_completed_ids':sorted(closed),'global_completed_count':30,'own_original173_historical_only':str(A/'当前执行分工_1110.json'),'retained_unapproved_back_ids':sorted(retained)};write(A/'本窗当前_范围与进度.json',progress);write(A/'当前剩余.json',{'at':at,'manifest':str(N/'manifest.json'),'sha256':sha(N/'manifest.json'),'remaining':127,'global_completed_count':30,'own_unapproved_count':153,'own_pending_review':26,'counts':snapshot['counts']})
policy={'at':at,'authority':'leader2026-11-20 09:21 final policy received now','completed_ids':sorted(closed),'completed_count':30,'approved_manifest':str(aggregate/'manifest.json'),'approved_manifest_sha256':sha(aggregate/'manifest.json'),'own_ids':sorted(own),'own_unapproved_count':153,'existing_native_retained_back_ids':sorted(retained),'existing_native_bulk004_resumed_ids':sorted(resume),'existing_native_bulk004_proofs':native_proofs,'other_main_unapproved_count':91,'other6a7_unapproved_count':40,'all314_partition':[30,153,91,40],'different_local_media_not_approved_ids':different,'claim_rule':'Before work, claim one line in shared document; approved ID never encode/review/count again; only original existing-native retained exceptions beyond front157.','supersedes_bulk004_0906_exclusion_for_unapproved_IDs':True,'new_A_B_C':[0,0,0],'historical_event_retractions_not_restored_or_recounted':True,'production_events_unchanged':len(events)};write(A/'最终口径_0921.json',policy)
pending_dir=A/'待审索引_最终0921_26款';assert not pending_dir.exists();write(pending_dir/'manifest.json',{'at':at,'ids':done,'records':[byid[sid] for sid in done],'leader_pending_count':26,'ready_for_gallery':False,'existing_media_index_only_no_new_submission_of_completed_IDs':True,'new_A_B_C':[0,0,0]})
state.update(checkpoint_at=at,phase='09:21最终口径：SS30已批完成并交夜班，不再编码/报审/重计。未批本窗153=已有自验26待leader+未完成127，主城91、另窗40；bulk004未批6有原生记录本窗收尾。无新增/无恢复旧A事件，worker空间仍守3GiB。',SS_final_policy=str(A/'最终口径_0921.json'),SS_leader_approved_count=30,SS_leader_approved_ids=sorted(closed),SS_leader_approved_manifest=str(aggregate/'manifest.json'),SS_own_assigned_self_verified_ids=done,SS_own_unapproved_count=153,SS_own_leader_pending_count=26,SS_global_completed_count=30);assert state['qualified_events']==events;write(statefile,state)
shared=A/'分工_SS_20261120.md';text=shared.read_text(encoding='utf-8-sig');prefix='''<!-- FINAL_SS_0921_RECEIVED -->
# SS最终口径09:21：已批30全部完成；未批按原生录制持有人收尾

首10＋LZ批量001＋主城窗0912精确10均已获leader批准并交夜班，双方不再编码/报审/重计这些ID。[已批30原版本入口](leader已批_汇总/manifest.json)；同ID其他本地版本只留历史，不继承批准。

认领：01a1f316继续自己原生已录的未批后半17根（原37扣已批20）；其中bulk004余未批6根29201189,29201190,29201472,29201475,29201178,29201052均已有本窗原生/原PNG证据，按最终“谁手上已有原生录制谁做完”收尾，不再按旧09:06把它们交来交去。5款现成自验媒体复用，1052仍主体极小拒收，不能计通过。原批准bulk004四根已关闭不再动。精确17及来源见[最终策略](最终口径_0921.json)。其余未开工按原序前157/后158~314；11:10明确各20让给6a7仍保留，不抢他窗在途。

统一分账：已批完成30＋LZ未批153（26已有自验待批、127未解）＋主城窗未批91＋6a7未批40＝314。这里153只列未批，不能与旧173/163包含已批的口径相加。每次开工先查已批闭集和共享认领；未知归属先顶部写认领，不再请leader重复裁定。此条覆盖下方冲突的37/27及bulk004全十移交历史，原文件和原媒体不删。

---

''';prefix=prefix.replace('未批后半17根（原37扣已批20）','未批后半'+str(len(retained))+'根（原37按精确ID扣已批'+str(len(original37&closed))+'）').replace('精确17及来源','精确'+str(len(retained))+'及来源');assert 'FINAL_SS_0921_RECEIVED' not in text;shared.write_text(prefix+text,encoding='utf-8')
assert sha(S)==sourcehash and sha(history/'manifest.json')==previous_sha and read(statefile)['qualified_events']==events
print(json.dumps({'final_policy':str(A/'最终口径_0921.json'),'policy_SHA256':sha(A/'最终口径_0921.json'),'approved30':str(aggregate/'manifest.json'),'main0912_formal_SHA256':sha(D/'manifest.json'),'completed':30,'own_unapproved':153,'pending_review_existing':26,'remaining':127,'resumed_bulk004_unapproved':sorted(resume),'local_different_versions_not_inheriting_approval':different,'new_A_B_C':[0,0,0],'events_unchanged':len(events)},ensure_ascii=False))
