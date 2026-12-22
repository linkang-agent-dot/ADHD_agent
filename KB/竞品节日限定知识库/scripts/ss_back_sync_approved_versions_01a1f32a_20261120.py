"""Sync explicit historical approvals by exact four-media SHA, preserving frozen submissions."""
import argparse,json,hashlib,copy
from pathlib import Path
from datetime import datetime
ap=argparse.ArgumentParser();ap.add_argument('--out',required=True,type=Path);a=ap.parse_args()
A=Path('C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119');B=A/'SS_后半_01a1f32a';L=A/'SS_01a1f316';assert a.out.resolve().is_relative_to(B.resolve()) and not a.out.exists()
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
scopepath=B/'范围与进度.json';before=scopepath.read_bytes();scope=rd(scopepath);closedpath=L/'已批闭集_最新.json';closed=rd(closedpath);globalpath=Path(closed['approved_manifest']);assert sha(globalpath)==closed['approved_manifest_sha256'];approved={r['id']:r for r in rd(globalpath)['records']}
incoming='29201419,29201479,29201179,29201180,29201418,29201259,29201257,29201258,29201417,29201249'.split(',');assert set(incoming)<=set(approved)
for sid in ['29201257','29201258']:assert '主体偏小·待重取景' in approved[sid]['warnings']
active=[r for r in scope['records'] if not r.get('delegated_to')];inter=[r for r in active if r['id'] in approved];assert len(active)==97 and len(inter)==53
cache={};records=[];cover_pending=[];source_proofs=[];at=datetime.now().astimezone().isoformat()
for own in inter:
 sid=own['id'];r=approved[sid];current=own.get('media_record');current=rd(Path(current)) if isinstance(current,str) else current;assert current and own['qualified'] and r['approval_bound_to_exact_media_SHA']
 p=Path(r['approval_source_manifest']);receipt=Path(r['online_delivery_receipt']);dispatch=Path(r['approval_authority']['leader_dispatch'])
 if str(p) not in cache:
  assert sha(p)==r['approval_source_manifest_sha256'] and sha(receipt)==r['online_delivery_receipt_sha256'];d=rd(receipt);assert d['result']=='PASS';cache[str(p)]=rd(p);source_proofs.append(dict(manifest=str(p),manifest_sha256=sha(p),receipt=str(receipt),receipt_sha256=sha(receipt),leader_dispatch=str(dispatch),leader_dispatch_sha256=sha(dispatch),authority_label=r['approval_authority_label']))
 assert sid in dispatch.read_text(encoding='utf-8-sig');original=next(x for x in cache[str(p)]['records'] if str(x['id'])==sid)
 for k in ['cover','detail','mp4','original_frames']:assert original[k]['sha256']==r[k]['sha256']
 same=[k for k in ['cover','detail','mp4','original_frames'] if current[k]['sha256']==r[k]['sha256']]
 own.update(globally_approved_configuration=True,global_approved_manifest=str(globalpath),global_approved_manifest_sha256=sha(globalpath))
 if len(same)==4:
  new=copy.deepcopy(current);new.update(ready_for_gallery=True,leader_verdict='已批·原明确leader派单和PASS回执按四媒体SHA同步',approval_authority=r['approval_authority'],approval_source_manifest=str(p),approval_source_manifest_sha256=sha(p),online_delivery_receipt=str(receipt),online_delivery_receipt_sha256=sha(receipt),approval_bound_to_exact_media_SHA=True,approval_sync_at=at,source_pending_submission_unchanged=True)
  new['warnings']=list(dict.fromkeys(new.get('warnings',[])+r.get('warnings',[])));records.append(new);own.update(ready_for_gallery=True,state='leader_approved_exact_current_media',current_cover_approval_pending=False,current_version_approval=str(a.out/'approved_manifest.json'))
 else:
  assert same==['detail','mp4','original_frames'];cover_pending.append(dict(id=sid,approved_cover=r['cover'],pending_cover=current['cover'],approved_four_media_sha={k:r[k]['sha256'] for k in ['cover','detail','mp4','original_frames']},source_pending_manifest=own.get('manifest'),reason='ID旧版已批，当前新封面SHA不同，只保留旧版批准，不继承给新版'))
  own.update(ready_for_gallery=False,state='approved_ID_new_cover_pending',current_cover_approval_pending=True)
assert len(records)==50 and {r['id'] for r in cover_pending}=={'29201189','29201190','29201472'}
a.out.mkdir();manifest=dict(at=at,records=records,configuration_count=50,leader_accepted_count=50,ready_for_gallery=True,new_A_B_C=[0,0,0],approval_sync_only_no_new_human_approval=True,source_approval_proofs=source_proofs,global_approved_manifest=str(globalpath),global_approved_manifest_sha256=sha(globalpath),original_frozen_submissions_unchanged=True)
(a.out/'approved_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
correction=dict(at=at,incoming_0911_ids=incoming,incoming_already_in_formal_closed_set=True,incoming_warning_ids=['29201257','29201258'],new_accepted_configuration_events=0,approved_IDs_in_own97=[r['id'] for r in inter],approved_current_version_count=50,approved_ID_old_version_new_cover_pending=cover_pending,unapproved_ID_count=44,self_reviewed_current_version_pending_count=22,self_reviewed_unapproved_ID_count=19,unqualified_remaining_count=25,qualified_count_unchanged=72,global_20_to21_hour_new_A_GIF_correction=dict(prior=5,corrected=3,removed_duplicate_IDs=['29201189','29201190']),bulk004_new_global_A_correction=dict(prior=3,corrected=1,only_new_ID='29201052'),old_bulk004_manifest_immutable=dict(path=str(B/'报审_bulk004十责任_6待审4已批_2045/manifest.json'),sha256=sha(B/'报审_bulk004十责任_6待审4已批_2045/manifest.json')),approved_current_manifest=str(a.out/'approved_manifest.json'),approved_current_manifest_sha256=sha(a.out/'approved_manifest.json'),new_A_B_C=[0,0,0])
(a.out/'同步与计数更正.json').write_text(json.dumps(correction,ensure_ascii=False,indent=2),encoding='utf-8')
scope.update(at=at,ready_count=50,approved_configuration_count=53,unapproved_configuration_count=44,self_reviewed_current_version_pending_count=22,self_reviewed_unapproved_configuration_count=19,pending_approved_ID_cover_updates=3,latest_approval_sync=str(a.out/'同步与计数更正.json'),next_work='历史责任97：53 ID已有正式批准；当前版本50 ready，3旧版已批新封面仍待审。44未批ID=19自验待批+25未合格。原灯2待凑批；不重算批准或换封面为新增。')
scope.setdefault('historical_report_withdrawals',[]).append(dict(at=at,reason='跨窗口明确批准源新鲜同步，撤回重复新增1189/1190；72全待批旧状态更正',correction=str(a.out/'同步与计数更正.json'),corrected_20_to21_A_dynamic=3,new_production_event=False))
assert scopepath.read_bytes()==before and sum(bool(r['ready_for_gallery']) for r in active)==50 and scope['qualified_count']==72
scopepath.write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8')
(a.out/'README.md').write_text('# 明确验收同步与计数更正\n\n补达09:11十款已经正式闭合，1257/1258偏小标签保留，新增批准事件0。其他历史明确派单与PASS回执逐款按四媒体SHA同步：本窗50当前版本ready；3旧版已批但新封面仍待审。原冻结报审文件不改。历史责任97中53已批ID、44未批ID（19自验待批、25未合格）；另3已批ID的封面更新待审。\n\n20–21时新增A动态5更正3；1189/1190为已有已批ID的封面更新，非新增。bulk004新增3更正1（1052）。本目录仅同步，不新增生产或批准事件。\n',encoding='utf-8')
print(json.dumps(dict(out=str(a.out),current_version_ready=50,approved_IDs=53,unapproved_IDs=44,new_ID_self_review_pending=19,pending_cover_updates=3,not_qualified=25,new_events=0),ensure_ascii=False))
