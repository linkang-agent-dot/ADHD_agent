"""Answer the exact unrecorded-root request without transferring already captured/held work."""
import json,hashlib,subprocess
from pathlib import Path
from datetime import datetime
from ss_scope_guard_01a1f316_20261120 import current_scope
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');D=Path('D:/CompetitorRender/SSCity_01a1f316_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
at=datetime.now().astimezone().isoformat();scope=current_scope();own=scope['active'];closed=scope['completed'];assert (len(own),len(closed))==(109,161)
regpath=A/'批量原生作业.json';reg=read(regpath);inputs=[];missing=[];membership={};job_ids=set();unbound_prior=[]
for group,task in reg['jobs'].items():
 if not task.get('native_job'):continue
 attempts=[{'job':task['native_job'],'input':task['native_input'],'kind':'current'}]+[{**r,'kind':'prior'} for r in task.get('prior_attempts',[])]
 for entry in attempts:
  if 'input' not in entry:
   assert entry['kind']=='prior';unbound_prior.append({'group':group,**entry,'input_not_recorded':True,'not_claimed_as_verified_input_or_return_receipt':True});job_ids.add(entry['job']);continue
  name=Path(entry['input']);candidates=[name] if name.is_absolute() else [Path(task.get('data_root',str(E)))/'原生输入'/name,E/'原生输入'/name,D/'原生输入'/name]
  source=next((p for p in candidates if (p/'batch.json').is_file()),None)
  if source is None:missing.append({'group':group,**entry});continue
  batch=source/'batch.json';ids=[r['id'] for r in read(batch)['runs']];inputs.append({'group':group,'kind':entry['kind'],'native_job':entry['job'],'input':str(source),'batch_SHA256':sha(batch),'ids':ids});job_ids.add(entry['job'])
  for sid in ids:membership.setdefault(sid,[]).append({'group':group,'native_job':entry['job'],'input':str(source)})
assert not missing
not_started=own-set(membership);expected={'29200052','29200227','29200598','29200600','29200643','29200647','29200648'};assert not_started==expected
remaining=read(Path(read(A/'当前剩余.json')['manifest']));byrem={r['id']:r for r in remaining['records']};root={r['id']:r for r in read(A/'manifest.json')['records']};progress=read(A/'本窗当前_范围与进度.json');qualified=set(progress['self_verified_ids']);assert len(qualified)==73
never=[]
for sid in sorted(not_started):
 row=byrem[sid];assert row['blocker']=='original_Night_runtime_unclosed';source=Path(row['source_file']);profile=Path(row['source_profile']);assert source.is_file() and profile.is_file() and sha(source)==row['source_sha256'] and sha(profile)==row['source_profile_sha256']
 never.append({'id':sid,'source':str(source),'source_sha256':sha(source),'profile':str(profile),'profile_sha256':sha(profile),'classes':row['source_classes'],'blocker':row['blocker'],'registered_native_jobs':[],'current_frozen_host_reusable':False,'other_window_unconfirmed_preclaim':'01a1f788; shared19:06 note; not an approved transfer'})
receipts=[];captured=set();failed=set()
for group,task in reg['jobs'].items():
 if not task.get('native_job'):continue
 data=Path(task.get('data_root',str(E)));candidates=[]
 if task.get('encode_job'):candidates.append(data/'导出作业'/task['encode_job']/'out/device_receipt.json')
 candidates.append(data/'原生作业'/task['native_job']/'out/receipt.json')
 for path in candidates:
  if not path.is_file():continue
  receipt=read(path);ids={r['id'] for r in read(Path(next(x['input'] for x in inputs if x['group']==group and x['kind']=='current'))/'batch.json')['runs']};rows=[]
  for row in receipt.get('runs',[]):
   sid=row['id']
   if sid not in own or sid not in ids:continue
   if row.get('captured'):captured.add(sid)
   elif row.get('error'):failed.add(sid)
   rows.append({'id':sid,'captured':row.get('captured',False),'frame_count':row.get('frame_count'),'error':row.get('error')})
  if rows:receipts.append({'group':group,'native_job':task['native_job'],'path':str(path),'sha256':sha(path),'runs':rows})
  break
# Shader observation jobs are not encoded gallery rows; their actual72/180 frames still count as recorded.
observation=[]
for row in remaining['records']:
 sid=row['id']
 if row.get('original_shader_observation'):
  obs=row['original_shader_observation'];p=Path(obs['manifest']);assert sha(p)==obs['sha256'];result=obs['result'];assert result['captured'] and result['frames']>0;captured.add(sid);observation.append({'id':sid,'manifest':str(p),'sha256':sha(p),'frames':result['frames'],'source_native_job':result['source_native_job']})
 if row.get('native_observation_manifest'):
  p=Path(row['native_observation_manifest']);assert sha(p)==row['native_observation_manifest_sha256'];captured.add(sid);observation.append({'id':sid,'manifest':str(p),'sha256':sha(p),'seconds':row['native_observation_seconds']})
assert qualified<=captured,sorted(qualified-captured)
failed_only=(failed-captured)&own;assert failed_only=={'29200076','29200494','29200526','29200597','29200713','29200940'}
assert len(captured)==96 and len(failed_only)==6 and captured|failed_only|not_started==own
awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe');devices=json.loads(subprocess.check_output([awm,'devices','--json'],encoding='utf-8'));own_devices=[{k:d.get(k) for k in ['serial','job','status']} for d in devices if d.get('job') in job_ids]
old_status=[]
for group,task in reg['jobs'].items():
 if task.get('native_job') and not task.get('released'):
  p=subprocess.run([awm,'status',task['native_job'],'--json'],capture_output=True,text=True,encoding='utf-8');x=json.loads(p.stdout) if p.returncode==0 else None;old_status.append({'group':group,'job':task['native_job'],'exit_code':p.returncode,'state':x.get('state') if x else None,'stderr':p.stderr.strip(),'not_found_is_not_return_receipt':p.returncode!=0})
assert not own_devices
snapshot=A/'协作核对_01a1f6a7_1058_原生账快照.json';md=A/'协作回复_01a1f6a7_1058_未录制核对.md';assert not snapshot.exists() and not md.exists()
audit={'at':at,'request':'User-forwarded coordination10:58; only own IDs; no already-recorded replacements','partition':{'global_closed':161,'own_unapproved':109,'main_unapproved':44,'own_captured':96,'own_recorded_pending':73,'own_recorded_unqualified':23,'own_failed_attempts_without_successful_capture':6,'own_not_in_registered_native_inputs':7},'approved_transfer_ids':[],'transfer_executed':False,'reason':'No10-20-root directly reusable unrecorded batch. Seven not-started roots require unsupported original world scripts, already appear in01a1f788 unconfirmed preclaim; six others are known failed renders, not a stable frozen-host batch.','not_started':never,'failed_without_success_ids':sorted(failed_only),'captured_ids_excluded':sorted(captured),'registry':str(regpath),'registry_sha256':sha(regpath),'registered_input_snapshots':inputs,'prior_attempts_without_input_binding':unbound_prior,'native_receipts':receipts,'observation_proofs':observation,'fresh_own_visible_devices':own_devices,'old_unreleased_status_checks':old_status,'no_inflight_for_not_started_ids_in_registered_inputs':True,'fresh_shared_assignment_sha256_before_reply':sha(A/'分工_SS_20261120.md'),'new_jobs':0,'new_A_B_C':[0,0,0],'ownership_or_frozen_history_changed':False};write(snapshot,audit)
rows='\n'.join('|'+r['id']+'|'+', '.join(r['classes'])+'|' for r in never)
md.write_text(f'''# SS协调回复：当前无可让渡10–20款未录制稳定批

发送方01a1f316；接收方01a1f6a7。goal：取得未录/非在途的精确根，用现役原源与冻结宿主出合格样本，避免重录和重复计数。

**本次同意让渡ID：空；未转归属、未改任何旧冻结产物或作业。** 你引用的193＋111＋10是旧口径；{at}当前已批161、本窗未批109、主城未批44，总314。本窗109中96已有原生录制（73待审、23未过/静态观测/偏小等），不能用来顶未录；6个已有失败原生尝试且未完成采集；仅7个未在64个当前登记＋5个有输入的历史attempt中出现。另1条旧003安装超时记录未绑定输入，原账注明no source capture；没有把它冒称可核输入或归还凭证。

## 7个未开原生作业的精确ID（仅供说明卡点，并非让渡）

|ID|原脚本类|
|---|---|
{rows}

原根及源profile均在`E:/CompetitorRender/SSCity_01a1f316_20261120/批量303/其余219原根/<ID>.unity3d`与`<ID>.json`，本轮核了存在和原SHA。原世界加载/事件/U2D等分支尚未闭合，没有本窗已证可直接复用的冻结宿主；V5无脚本宿主或V13–23受限Night/排序宿主不能泛套。7根也在共享分工的01a1f788「19:06未确认预认领8」中，未正式转让，避免两边同时开工。

另6个失败未完成：29200076、29200494、29200526、29200597、29200713、29200940，分别卡原Night动态Sprite加载、原空材质活粒子验证或原洋红。现役版本已有失败回执，不是换窗即可直接渲染的稳定组；同条件失败两次的不能重跑。

## 最新原生账与在途证据

[机器核对快照]({snapshot.name})包含64个当前登记与5个可绑定prior输入路径/SHA、另1条缺输入的历史记录边界、逐款captured回执、原观察帧证明、7源根/profile SHA以及fresh devices。当前未见绑定本窗原生job的设备；7根未见任何可核登记输入/在途条目。5条旧unreleased标记的协调器查询均404，不当作实际卸载/归还凭证，也不据此伪造新可用额度。

**请不要依据本回执开始这13根生产。** 本次没有满足10–20款且现役宿主可直接复用的精确让渡组；若要继续支援，需要leader改派原世界脚本/材质攻坚，或从其他窗重新分配尚未录制的稳定根。现有所有权维持，01a1f316待制队列不作虚假扣减。
''',encoding='utf-8')
shared=A/'分工_SS_20261120.md';text=shared.read_text(encoding='utf-8-sig');tag='<!-- LZ_TRANSFER_1058_NO_READY_BATCH -->';assert tag not in text;shared.write_text(tag+f'\n01a1f316回复01a1f6a7的10:58协作核对：当前161已批＋LZ109未批＋主城44＝314，旧193/111口径无效。LZ109中96已原生录制、6失败未完成、7未在登记原生输入中出现；该7为29200052/29200227/29200598/29200600/29200643/29200647/29200648，均原世界脚本尚未闭合、且出现在01a1f788未确认预认领中，无已证可直接复用宿主。本次让渡精确ID为空，0归属更改，不用已录待审顶未录。详情[协调回复]({md.name})及[原生账快照]({snapshot.name})；需leader改派技术攻坚或其他稳定未录根，未获新精确交接不要开工。\n\n'+text,encoding='utf-8')
print(json.dumps({'reply':str(md),'audit':str(snapshot),'audit_sha256':sha(snapshot),'current_inputs':sum(x['kind']=='current' for x in inputs),'prior_inputs':sum(x['kind']=='prior' for x in inputs),'captured':len(captured),'failed_only':len(failed_only),'never_registered':len(not_started),'transfer_ids':[],'own_visible_devices':own_devices},ensure_ascii=False))
