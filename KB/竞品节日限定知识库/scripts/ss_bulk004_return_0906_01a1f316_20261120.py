"""Apply the latest explicit bulk004 owner correction; keep all frozen reports and original media."""
import copy,hashlib,json,re
from collections import Counter
from datetime import datetime
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');M=A.parent/'SS_后半_01a1f32a'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
ids='29201189,29201190,29201419,29201479,29201472,29201475,29201179,29201180,29201178,29201052'.split(',');exclude=set(ids);at=datetime.now().astimezone().isoformat();D=A/'bulk004交回主城_0906补达';assert not D.exists()
scope=read(A/'本窗当前_范围与进度.json');old=set(scope['ids']);assert len(old)==173 and exclude<=old
retained=set(read(M/'37在途归还LZ_裁定0859_0920.json')['delegated_ids']);assert len(retained)==37 and exclude<=retained
root=read(A/'manifest.json');existing={r['id']:r for r in root['records']};handoff_done=exclude&set(existing);assert len(handoff_done)==9 and exclude-handoff_done=={'29201052'}
assert all(existing[sid]['leader_verdict']!='通过' for sid in handoff_done)
snapshot=read(Path(read(A/'当前剩余.json')['manifest']));pending={r['id']:r for r in snapshot['records']};assert pending['29201052']['blocker']=='visual_body_too_small'
statefile=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(statefile);events_before=copy.deepcopy(state['qualified_events']);retracted=[e for e in events_before if e.get('key','').casefold() in {'state_of_survival-skin-'+sid for sid in handoff_done}];assert len(retracted)==9
records=[]
for sid in ids:
 rec=copy.deepcopy(existing[sid] if sid in existing else pending[sid]);rec.update(delegated_to='01a1f32a',delegated_at=at,delegation_authority='user-forwarded leader09:06 explicit bulk004 correction received now',counted_in_01a1f316_scope=False,new_recording_needed=False if sid in handoff_done else 'Original V8 full capture exists, visual body too small; no mandatory re-record claimed',handoff_state='existing_self_verified_media_pending_new_owner_review' if sid in handoff_done else 'original_capture_and_candidate_exist_but_visual_held');records.append(rec)
jobreg=read(A/'批量原生作业.json')['jobs'];jobrefs=[]
for group,job in jobreg.items():
 inp=job.get('native_input');p=Path(inp) if inp and Path(inp).is_absolute() else E/'原生输入'/str(inp) if inp else None
 if p and (p/'batch.json').is_file():
  overlap=exclude&{r['id'] for r in read(p/'batch.json')['runs']}
  if overlap:jobrefs.append({'group':group,'matching_ids':sorted(overlap),'native_job':job.get('native_job'),'native_input':str(p),'encode_job':job.get('encode_job'),'encode_input':job.get('encode_input'),'scope_warning':'Only matching_ids transferred; other roots in mixed jobs retain their existing owners. Existing raw/media paths are for reuse; do not replay whole mixed batch.'})
new=old-exclude;done=[sid for sid in scope['self_verified_ids'] if sid in new];approved=[sid for sid in scope['leader_approved_ids'] if sid in new];assert len(new)==163 and len(done)==37 and len(approved)==10
D.mkdir();receipt={'at':at,'authority':'latest user-forwarded leader2026-11-20 09:06 explicit correction overrides earlier bulk004 handling; other later exact20 releases retained','ids':ids,'from':'01a1f316','to':'01a1f32a','original_retained37_count':37,'now_retained27_ids':sorted(retained-exclude),'old_own173_ids':sorted(old),'own_ids':sorted(new),'own_count':163,'expected_other_owner_count_after_accepting':101,'other_owner_ledger_not_modified':True,'other6a7_count':40,'approved_first10_separate':10,'expected_total':314,'self_verified_media_reusable_count':9,'blocked_count':1,'records':records,'related_existing_jobs':jobrefs,'production_event_retractions':retracted,'events_before':len(events_before),'events_after':len(events_before)-len(retracted),'new_A_B_C':[0,0,0],'source_or_media_deleted':False,'frozen_reviews_modified':False,'new_job_started':False,'formal_SS_approved20_unchanged':True}
write(D/'manifest.json',receipt)
for rec in records:write(D/'逐款JSON'/(rec['id']+'.json'),rec)
# Exclusion is consumed before any subsequent native job, encoding registration or publishing.
write(A/'bulk004_0906_禁发与交回.json',{'at':at,'ids':ids,'delegated_to':'01a1f32a','authority':receipt['authority'],'handoff_manifest':str(D/'manifest.json'),'handoff_manifest_sha256':sha(D/'manifest.json')})
for sid in handoff_done:existing[sid].update(delegated_to='01a1f32a',delegated_at=at,delegation_authority_manifest=str(D/'manifest.json'),counted_in_own_scope=False)
root.update(at=at,records=list(existing.values()),own_assigned_self_verified_count=37,own_assigned_leader_approved_count=10,own_assigned_leader_pending_count=27,own_scope_count=163,bulk004_delegated_manifest=str(D/'manifest.json'));write(A/'manifest.json',root)
scope.update(at=at,authority=str(D/'manifest.json'),ids=sorted(new),count=163,self_verified_ids=done,self_verified_count=37,leader_approved_ids=approved,leader_approved_count=10,leader_pending_ids=[sid for sid in done if sid not in approved],leader_pending_count=27,remaining_count=126,bulk004_0906_delegated_ids=ids);write(A/'本窗当前_范围与进度.json',scope)
write(A/'当前执行分工_0906补达.json',{'at':at,'own_ids':sorted(new),'own_count':163,'retained_back_ids':sorted(retained-exclude),'delegated_bulk004_ids':ids,'handoff_manifest':str(D/'manifest.json'),'previous_scope':str(A/'当前执行分工_1110.json'),'other_expected_count':101,'other6a7_count':40,'approved_first10_count':10})
remaining=[r for r in snapshot['records'] if r['id'] in new];assert len(remaining)==126;N=A/'当前剩余_0906补达';assert not N.exists();N.mkdir()
for rec in remaining:write(N/'逐款JSON'/(rec['id']+'.json'),rec)
snapshot.update(at=at,scope_count=163,self_verified_count=37,own_leader_approved_count=10,own_leader_pending_count=27,leader_status='SS total20 approved; own37 self-reviewed includes10 approved and27 pending. No readiness inferred for remaining126.',remaining_count=126,ids=[r['id'] for r in remaining],records=remaining,counts=dict(Counter(r['blocker'] for r in remaining)),bulk004_delegated_manifest=str(D/'manifest.json'));write(N/'manifest.json',snapshot);write(A/'当前剩余.json',{'at':at,'manifest':str(N/'manifest.json'),'sha256':sha(N/'manifest.json'),'counts':snapshot['counts'],'remaining':126,'current_approval_status':{'approved_total_including_first10':20,'own_self_verified':37,'own_approved':10,'own_pending_leader':27,'remaining':126}})
state['qualified_events']=[e for e in events_before if e not in retracted];assert len(state['qualified_events'])==250;state.update(checkpoint_at=at,phase='按最新09:06补达bulk004十根交主城窗，保留旧媒体；本窗163，自验37中10已批27待批，余126。9个旧A归属撤回，当前累计250；V9两根仍因mac13空间门禁阻塞。',SS_own_assigned_self_verified_ids=done,SS_own_leader_approved_ids=approved,SS_own_leader_pending_count=27,SS_bulk004_0906_handoff_manifest=str(D/'manifest.json'),SS_bulk004_0906_retracted_events=retracted)
start=datetime.fromisoformat('2026-11-20T12:00:00+08:00');end=datetime.fromisoformat('2026-11-20T13:00:00+08:00');hour=[e for e in state['qualified_events'] if start<=datetime.fromisoformat(e['at'])<end];counts={k:sum(e.get('category')==k for e in hour) for k in ['A','B','C']};state['hourly_20261120_1300']={'recorded_at':at,'period_start':start.isoformat(),'period_end':end.isoformat(),'new':counts,'events':hour,'bulk004_historical_A_retracted':9,'current_total_events':250};write(statefile,state)
shared=A/'分工_SS_20261120.md';s=shared.read_text(encoding='utf-8-sig');prefix='''<!-- BULK004_RETURN_LATEST_0906_RECEIVED -->
# 最新收到09:06明确修正：bulk004十根交回主城窗

最新用户转发leader要求优先于下方“37全归LZ”的旧处理：29201189,29201190,29201419,29201479,29201472,29201475,29201179,29201180,29201178,29201052 的编码/报审归01a1f32a，01a1f316不再生产或报审这10根。原37例外剩27；之后不扩后半新ID。11:10两份前后窗各20让给01a1f6a7的明确释放继续保留，不回滚。

因此本窗有效163；主城窗原91加本10应为101（请主城窗读取交接后更新自己的账，本窗不改其文件）；另窗40、首10已批另记，合计314。9款现成自验媒体可直接复用，29201052原V8完整录制仍主体极小未合格；不得拿它计通过。逐款原媒体/原帧/新旧job及来源SHA见[bulk004交接](bulk004交回主城_0906补达/manifest.json)。旧37回执、旧批冻结报审、媒体全部保留。LZ已撤这9个本窗新增归属事件，避免两窗重复计数；SS正式已批20不含本10且不受影响。

---

''';assert 'BULK004_RETURN_LATEST_0906_RECEIVED' not in s;shared.write_text(prefix+s,encoding='utf-8')
(D/'README.md').write_text('# bulk004十根交主城窗：现成媒体与原帧复用\n\n最新用户转发leader09:06明确修正，精确ID：'+','.join(ids)+'。本窗不再编码/报审这10根。后窗旧09:20按08:59收37的回执是此前依据；按最新这条排除本10，其余27保留给本窗。两次各20的后续明确释放不撤回。\n\n9款现有自验媒体、原区间、宿主/源/四媒体SHA和相关作业见manifest及逐款JSON；不需要重复租机录这9款。29201052已有V8完整原帧及候选编码，但主体极小自验拒收，需保待重取景，不拿作业passed当合格。混合job只转 matching_ids，不重跑整个批。原冻结报审/媒体全部保留，未删改。\n\n本窗163、自验37(10已批27待批)、余126；主城窗从91应加至101，请读取交接后自行更新自己的账。SS正式已批20不受影响。9个原本窗A事件已撤回并留原记录，避免重复累计；不是9款新产出。\n',encoding='utf-8')
print(json.dumps({'handoff_manifest':str(D/'manifest.json'),'SHA256':sha(D/'manifest.json'),'own_scope':163,'own_self_verified':37,'own_approved':10,'own_pending_leader':27,'remaining':126,'reusable':9,'held':['29201052'],'retracted_own_A':9,'events_total':250,'hourly_12_to_13':counts,'no_media_deleted':True},ensure_ascii=False))
