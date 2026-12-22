"""Exact three-cover approval; retain old approved full media and all source history."""
import copy,hashlib,json
from datetime import datetime
from pathlib import Path
from lw_half_acceptance_registry_01a1f316 import apply_acceptance,export_accepted,audit_exports,prefer_for_delivery,MEDIA
from lw_half_leader_acceptance_01a1f316_20261120 import aggregate_status
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316';C=A/'R7回补三根_六秒裁空白_0115';BOOK=A/'leader验收_0257_封面.json';ids=['16184','16189','16215']
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not BOOK.exists(),'Immutable acceptance already exists; refresh with generic acceptance instead'
master=read(A/'manifest.json');source=read(C/'manifest.json');current={r['id']:r for r in master['records']};candidates={r['id']:r for r in source['records']}
assert set(candidates)==set(ids) and master['leader_accepted_count']==154 and master['configuration_count']==158
before={sid:copy.deepcopy(current[sid]) for sid in ids};now=datetime.now().astimezone().isoformat();approved=[]
backup=C/'manifest_原生重录详情候选_0257前.json';assert not backup.exists();backup.write_bytes((C/'manifest.json').read_bytes())
for sid in ids:
 old,new=before[sid],candidates[sid];assert old['ready_for_gallery'] and new['qualified']
 for item in (old,new):
  for key in MEDIA:assert sha(Path(item[key]['path']))==item[key]['sha256']
 row=copy.deepcopy(old);row['supersedes_cover']=copy.deepcopy(old['cover'])
 for key in ('cover','cover_excerpt_start_seconds','cover_label','cover_selection','cover_crop_union_selected_interval','cover_crop_basis'):row[key]=copy.deepcopy(new[key])
 row.update(reviewed_at=now,retake_goal_assessment='leader02:57接受六秒封面可辨性改善；不宣称全周期主体偏小修好',display_label='主体偏小·待重取景',display_warnings=list(dict.fromkeys([*old.get('display_warnings',[]),'主体偏小·待重取景'])),retake_pending=True)
 row['cover_replacement_proof']={'scope':'cover only; full approved details/MP4/PNG unchanged','source_manifest_before_acceptance':str(backup),'source_job':new['source_job'],'cover_render_original_frames':new['original_frames'],'cover_render_evidence_directory':new.get('original_evidence_directory'),'candidate_full_media_retained_as_history_only':{k:new[k] for k in MEDIA if k!='cover'}}
 assert all(row[k]['sha256']==old[k]['sha256'] for k in MEDIA if k!='cover');approved.append(row)
write(BOOK,{'leader_directive_at':'2026-11-20T02:57:00+08:00','applied_at':now,'authority':'用户本轮转发leader linkang-25：16184/16189/16215六秒裁空白封面接受ready=true，主体偏小标签保留，不宣称全周期修好；其余偏小根不再同参数耗时，转WOS。','configuration_count':3,'ids':ids,'scope':'cover-only revision of already-approved configurations; zero new appearances','export_directory':'leader已批3_0257_封面','approved_media':{r['id']:{k:r[k] for k in MEDIA} for r in approved},'warnings':{sid:'主体偏小·待重取景' for sid in ids},'previous_approved_media':{sid:{k:before[sid][k] for k in MEDIA} for sid in ids},'website_modified':False})
apply_acceptance(approved)
for row in approved:
 sid=row['id'];assert row['ready_for_gallery'] and row['leader_verdict']=='passed'
 assert prefer_for_delivery(before[sid],row)['cover']['sha256']==row['cover']['sha256'] and prefer_for_delivery(row,before[sid])['cover']['sha256']==row['cover']['sha256']
 current[sid]=row;write(C/'逐款JSON'/(sid+'.json'),row)
master['records']=[current[r['id']] for r in master['records']];aggregate_status(master);master['at']=now;write(A/'manifest.json',master)
source.update(at=now,records=approved,ids=ids,ready_for_gallery=True,leader_verdict='passed',self_review='passed',acceptance_receipt=str(BOOK),approval_scope='cover only; original approved details unchanged',new_A_B_C=[0,0,0]);write(C/'manifest.json',source)
export_accepted(master);result=audit_exports(master);assert result['approved_configuration_count']==154 and result['leader_pending']==4
write(C/'封面批准自检_0257.json',{'at':now,'result':'PASS','ids':ids,'ready_for_gallery':True,'approved_cover_hashes':{r['id']:r['cover']['sha256'] for r in approved},'all_original_approved_detail_media_hashes_unchanged':True,'old_candidate_manifest_backup':str(backup),'new_A_B_C':[0,0,0],'website_modified':False})
(C/'README.md').write_text('''# R7三根六秒封面：leader02:57已批

精确ID：16184、16189、16215；ready=true，仅接受六秒裁空白封面的可辨性改善。主体偏小标签保留，不宣称全周期机位或主体尺度已修好。新manifest组合已批原详情/MP4/PNG与新封面；三类原长版媒体SHA全部不变，原封面保留。

封面分别12~18s/1289916B、10~16s/1186370B、12~18s/1461239B，均原速6秒、<=3MiB。重录的另套长版/原帧在manifest_原生重录详情候选_0257前.json及cover_replacement_proof保留，仅作封面来源/历史候选，未混成已批详情。验收回执见../leader验收_0257_封面.json，机器检查见封面批准自检_0257.json；全量已批见../leader已批_汇总/manifest.json，仍154配置，新增A/B/C=0/0/0。

其余偏小根依02:57指令留以后，不再同参数重录；先前已完成的5根候选保留，不自动放行。WOS已接续取源：../../WOS_01a1f316/README.md及manifest.json，10根新取仍60B，旧patch无法闭合同版本CDN/原根依赖，0合格已报阻塞。本窗设备0/渲染0，网页未改。
''',encoding='utf-8')
task_path=A/'主体回补_0221/任务与进度.json';task=read(task_path);phase='02:57三根封面批准已应用，原已批长版与主体偏小标签保留；其余偏小根不再追加重录，既有候选保留；已转WOS，源阻塞证据已交'
task.update(latest_directive_at='2026-11-20T02:57:00+08:00',further_retake_deferred=True,accepted_cover_only_ids=ids,active_jobs=[],phase=phase);write(task_path,task)
state_path=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(state_path);state.update(checkpoint_at=now,phase=phase,owned_active_AWM_jobs=[]);state['current_files']['LW_cover_acceptance_0257']=str(BOOK);state['next_steps']=['其余偏小根留以后，不再同参数重录','WOS缺匹配版本CDN/完整原索引与有效bundle，10根空壳不重复空跑；见WOS交付README'];write(state_path,state)
progress=read(A/'后半进度.json');progress.update(at=now,phase=phase,active_jobs=[]);write(A/'后半进度.json',progress)
print(json.dumps({'result':'PASS','ids':ids,'ready_for_gallery':True,'approved_total':154,'leader_pending':4,'original_detail_hashes_unchanged':True,'manifest':str(C/'manifest.json')},ensure_ascii=False))
