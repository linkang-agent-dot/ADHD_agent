"""Prepare compatible first10 old-camera inputs offline; never launches native bulk before color approval."""
import hashlib,json,os
from collections import Counter
from datetime import datetime
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';D=A/'LW角色发黑_01a1f6a7/冲刺_1356';E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120');OUT=E/'冲刺准备_第一10';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();now=datetime.now().astimezone().isoformat()
risk=read(A/'LW角色发黑_修复清单_20261120.json');allrows={r['id']:r for r in read(E/'approved_scope.json')['records']};samples={'16166','16216','16054'};supported={'SceneLODEffect','ParticleRenderAdjuster','TrailRenderAdjuster','ObjectScalePasser','ShadowLODComponent','SignalReceiver'};plans=[];defer=[]
for sid in risk['repair_candidate_ids']:
 if sid in samples:continue
 row=allrows[sid];old=row['approved_record'];media=Path(old['cover']['path']).parent.parent;req=media/'原证据'/sid/'capture_request.json'
 if not req.is_file():defer.append({'id':sid,'reason':'旧capture_request未在该版媒体原证据路径，需按原manifest追，不猜输入'});continue
 cfg=read(req);scripts=set(cfg.get('originalScripts',[]));reason=[]
 if cfg.get('expectedDirectors')!=1:reason.append('现冻结V28宿主限原单Timeline，按其他兼容宿主后排')
 if not scripts<=supported:reason.append('原脚本超出现冻结V28宿主范围:'+','.join(sorted(scripts-supported)))
 if not old.get('camera',{}).get('position'):reason.append('原已批机位缺position，不猜机位')
 if reason:defer.append({'id':sid,'reason':'；'.join(reason)});continue
 record={'id':sid,'name':row['name'],'old_capture_request':str(req),'old_capture_request_sha256':sha(req),'old_approved_record_source':row['manifest'],'old_cover':old['cover'],'camera':old['camera'],'original_scripts':sorted(scripts),'expected_directors':1,'source_bundles':cfg['bundles'],'old_record':old,'source_request':cfg,'status':'offline_compatibility_plan_only; await color approval before native bulk'};plans.append(record)
selected=plans[:10];assert len(selected)==10,{'compatible':len(plans),'deferred':len(defer)};assert not OUT.exists();OUT.mkdir();(OUT/'requests').mkdir()
for p in selected:
 cfg=dict(p['source_request']);cam=p['camera'];cfg.update(fixedComparisonCamera=True,comparisonCameraPosition=cam['position'],comparisonCameraEuler=dict(zip(['x','y','z'],cam['euler'])),comparisonCameraFOV=cam.get('FOV',cam.get('field_of_view',10)))
 for capture,label in [(False,'diagnostic'),(True,'cycle')]:q=dict(cfg,capture=capture,runId=p['id']+'-'+label);(OUT/'requests'/(p['id']+'-'+label+'.json')).write_text(json.dumps(q,ensure_ascii=False,indent=2),encoding='utf-8')
 p['staged_request_dir']=str(OUT/'requests');p.pop('source_request')
report={'at':now,'selected_ids':[r['id'] for r in selected],'records':selected,'compatible_candidate_count':len(plans),'deferred_count':len(defer),'deferred':defer,'candidate_pool_count':risk['repair_candidate_count'],'remaining_candidate_pool_count':risk['repair_candidate_count']-3,'source_semantic_scope':'Current V28 frozen Timeline-only original script compatibility; preserves original camera/state/bundle SHA, other source routes deferred rather than force-admitted.','color_approval_required':True,'native_bulk_submitted':False,'new_leases':0,'media_changed':False,'stage':str(OUT),'new_disk_policy':'13:56 new files E even if D<5; no old D-low render stop carried into future sprint drivers','per_asset_skip_rule':'Any single-ID actual diagnosis >30min goes待续+reason, no perfection blocking other IDs'}
(D/'下一10_离线兼容计划.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');(OUT/'plan.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
s=read(D/'状态.json');s.update(checkpoint_at=now,next10_plan=str(D/'下一10_离线兼容计划.json'),next10_ids=report['selected_ids'],current_phase='SS40 delivered; first10 old-camera requests prepared offline; color approval remains prerequisite for LW native batch');(D/'状态.json').write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'selected_ids':report['selected_ids'],'compatible':len(plans),'deferred':len(defer),'plan':str(D/'下一10_离线兼容计划.json'),'native_submitted':False},ensure_ascii=False))
