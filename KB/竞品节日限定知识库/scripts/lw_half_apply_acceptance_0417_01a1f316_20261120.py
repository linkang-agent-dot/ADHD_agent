"""Apply exact3 new releases and2 cover-only replacements, preserving sealed submissions."""
import copy,hashlib,json
from pathlib import Path
from datetime import datetime
from lw_half_acceptance_registry_01a1f316 import MEDIA,apply_acceptance,export_accepted,audit_exports,prefer_for_delivery
from lw_half_leader_acceptance_01a1f316_20261120 import aggregate_status
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316';F=A.parent/'LW_前半让渡_01a1f316';C=A/'主体回补_5根候选_0221';D=A/'leader已批5_0417'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
new_ids=['16176','16203','16274'];cover_ids=['16255','16309'];ids=new_ids+cover_ids
books=[A/'leader验收_0417.json',A/'leader验收_0417_封面.json'];check=D/'验收应用检查.json'
if check.is_file():
 result=read(check);assert result['result']=='PASS'
 assert read(A/'leader已批_汇总/manifest.json')['configuration_count']==158
 for p,digest in result['frozen_manifests'].items():assert sha(Path(p))==digest
 print(json.dumps({'result':'ALREADY_APPLIED','ids':ids,'approved_total':158,'manifest':str(D/'manifest.json')},ensure_ascii=False));raise SystemExit(0)
assert not any(p.exists() for p in books),'Partial acceptance requires inspecting retained preflight, not overwriting receipts'
master=read(A/'manifest.json');old={r['id']:r for r in master['records']};candidates={r['id']:r for r in read(C/'manifest.json')['records']}
assert set(candidates)==set(ids) and master['configuration_count']==158 and master['leader_accepted_count']==155
frozen={}
for root in (A,F):
 for p in [*root.glob('*/manifest.json'),*root.glob('*/*/manifest.json')]:
  m=read(p)
  if m.get('review_batch_frozen') or m.get('sealed_at'):frozen[str(p)]=sha(p)
assert str(C/'manifest.json') in frozen
now=datetime.now().astimezone().isoformat();prior=copy.deepcopy(old);approved=[]
for sid in ids:
 new=candidates[sid];assert new['qualified'] and new['cover']['duration_ms']<=6000 and new['cover']['bytes']<=3*2**20
 for key in MEDIA:assert sha(Path(new[key]['path']))==new[key]['sha256']
 if sid in new_ids:
  assert not old[sid]['ready_for_gallery'] and all(old[sid][k]['sha256']==new[k]['sha256'] for k in MEDIA)
  row=copy.deepcopy(new)
 else:
  assert old[sid]['ready_for_gallery'];row=copy.deepcopy(old[sid]);row['supersedes_cover']=copy.deepcopy(old[sid]['cover'])
  for key in ('cover','cover_excerpt_start_seconds','cover_label','cover_selection','cover_crop_union_selected_interval','cover_crop_basis','cover_selection_reason'):
   if key in new:row[key]=copy.deepcopy(new[key])
  row['cover_replacement_proof']={'scope':'cover only; original approved details/MP4/PNG unchanged','source_frozen_manifest':str(C/'manifest.json'),'source_frozen_manifest_sha256':frozen[str(C/'manifest.json')],'source_job':new['source_job'],'cover_render_original_frames':new['original_frames'],'candidate_full_media_retained_as_history_only':{k:new[k] for k in MEDIA if k!='cover'}}
  assert all(row[k]['sha256']==old[sid][k]['sha256'] for k in MEDIA if k!='cover')
 row.update(reviewed_at=now,display_label='主体偏小·待重取景',display_warnings=list(dict.fromkeys([*row.get('display_warnings',[]),'主体偏小·待重取景'])),retake_pending=True,retake_goal_assessment='leader04:17接受原回补候选；六秒封面可辨性改善，保小主体标签，不宣称全周期尺度已修复')
 approved.append(row)
write(A/'源审计/0417_验收应用前.json',{'at':now,'frozen_manifests':frozen,'before_approved_count':155,'before_media':{sid:{k:prior[sid][k] for k in MEDIA} for sid in ids},'candidate_manifest':str(C/'manifest.json'),'new_unique_approvals':new_ids,'cover_only_replacements':cover_ids})
for p,scope,export,kind in [(books[0],new_ids,'leader新增3_0417','three previously self-verified configurations newly released'),(books[1],cover_ids,'leader封面替换2_0417','cover-only replacement; zero new appearances')]:
 subset=[r for r in approved if r['id'] in scope]
 write(p,{'leader_directive_at':'2026-11-20T04:17:00+08:00','applied_at':now,'authority':'用户转发leader linkang-25：16176/16203/16274新增放行，后半158/172；16255/16309封面替换；接着转交50先复用QRS。','configuration_count':len(scope),'ids':scope,'scope':kind,'export_directory':export,'approved_media':{r['id']:{k:r[k] for k in MEDIA} for r in subset},'previous_approved_media':{sid:{k:prior[sid][k] for k in MEDIA} for sid in scope if sid in cover_ids},'warnings':{sid:'主体偏小·待重取景' for sid in scope},'source_frozen_manifest':str(C/'manifest.json'),'source_frozen_manifest_sha256':frozen[str(C/'manifest.json')],'new_self_verified_A_B_C':[0,0,0],'new_unique_leader_approvals':len(scope) if p==books[0] else 0,'website_modified':False})
apply_acceptance(approved)
for row in approved:
 assert row['ready_for_gallery'] and row['leader_verdict']=='passed';old[row['id']]=row
 if row['id'] in cover_ids:
  assert prefer_for_delivery(prior[row['id']],row)['cover']['sha256']==row['cover']['sha256']
  assert prefer_for_delivery(row,prior[row['id']])['cover']['sha256']==row['cover']['sha256']
master.update(at=now,records=[old[r['id']] for r in master['records']]);aggregate_status(master)
assert master['leader_accepted_count']==158 and master['leader_final_release_pending']==0
write(A/'manifest.json',master);export_accepted(master);audit_exports(master)
published=read(A/'leader已批_汇总/manifest.json');pub={r['id']:r for r in published['records']}
for sid in old:
 if sid not in ids:assert all(old[sid][k]['sha256']==prior[sid][k]['sha256'] for k in MEDIA)
for sid in ids:assert pub[sid]['ready_for_gallery'] and all(pub[sid][k]['sha256']==old[sid][k]['sha256'] for k in MEDIA)
for sid in cover_ids:assert all(pub[sid][k]['sha256']==prior[sid][k]['sha256'] for k in MEDIA if k!='cover')
assert all(sha(Path(p))==digest for p,digest in frozen.items()),'Sealed submission changed'
for row in approved:write(D/'逐款JSON'/(row['id']+'.json'),row)
write(D/'manifest.json',{'at':now,'ids':ids,'configuration_count':5,'appearance_count':5,'records':approved,'new_unique_leader_approvals':new_ids,'cover_only_replacements':cover_ids,'leader_verdict':'passed','ready_for_gallery':True,'acceptance_receipts':[str(p) for p in books],'new_self_verified_A_B_C':[0,0,0],'website_modified':False})
(D/'README.md').write_text('''# leader04:17已批：三根新增＋两根封面替换

新放行16176/16203/16274；16255/16309只替封面，原已批完整GIF/MP4/PNG SHA全部保持。后半累计158/172已批，14阻塞，无自验待批。当前5根取本目录manifest或上级leader已批_汇总/manifest.json；原主体回补_5根候选_0221保持冻结历史，勿要求其ready=false改成true。

保留主体偏小标签，不宣称全周期尺度修好；封面原速6秒、≤3MiB。原资源中性宿主预览，不是原客户端全环境实拍。验收应用检查.json记录冻结清单字节未变、非目标媒体未改及两根详情保持。批准不增加自验A/B/C；本轮仅新增3个唯一批准，封面替换不计新外观。网页只由夜班写。
''',encoding='utf-8')
progress=read(A/'后半进度.json');progress.update(at=now,leader_accepted_count=158,leader_pending=0,phase='04:17批准已落：158自验全部放行，14阻塞；三新增两封面替换，原冻结报审不变；前半让渡50已收口另账');write(A/'后半进度.json',progress)
task_path=A/'主体回补_0221/任务与进度.json';task=read(task_path);task.update(latest_directive_at='2026-11-20T04:17:00+08:00',accepted_new_ids=new_ids,accepted_cover_only_ids=list(dict.fromkeys([*task.get('accepted_cover_only_ids',[]),*cover_ids])),acceptance_0417=str(D/'manifest.json'),active_jobs=[],phase=progress['phase']);write(task_path,task)
state_path=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(state_path);state.update(checkpoint_at=now,leader_accepted_count=158);state['current_files'].update(LW_leader_accepted_manifest=str(A/'leader已批_汇总/manifest.json'),LW_retake_acceptance_0417=str(D/'manifest.json'));write(state_path,state)
result={'at':now,'result':'PASS','ids':ids,'new_unique_approvals':new_ids,'cover_only_ids':cover_ids,'approved_total':158,'pending_leader':0,'blocked':len(master['blocked']),'all_other_media_unchanged':True,'cover_only_original_details_unchanged':True,'frozen_manifests':frozen,'frozen_manifests_byte_identical':True,'website_modified':False};write(check,result)
print(json.dumps({k:v for k,v in result.items() if k!='frozen_manifests'},ensure_ascii=False))
