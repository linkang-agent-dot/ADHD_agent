"""Freeze current counts/blockers/ownership boundaries and known archive recovery blockers for cold takeover."""
import argparse,json,hashlib,shutil
from pathlib import Path
from datetime import datetime
from collections import defaultdict
from ss_scope_guard_01a1f316_20261120 import current_scope,validate_ids
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';DATA=Path('D:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--revision',required=True);a=ap.parse_args();assert a.revision.isascii() and a.revision.replace('_','').isalnum();scope=current_scope();root=read(A/'manifest.json');rows=[r for r in root['records'] if r['id'] in scope['active'] and r.get('qualified')];pending={r['id'] for r in rows};remaining_path=Path(read(A/'当前剩余.json')['manifest']);remaining=read(remaining_path);assert {r['id'] for r in remaining['records']}==scope['active']-pending
byid={r['id']:r for r in root['records']};assert byid['29201178']['qualified'] is False;validate_ids(['29200494','29200713']);denied={}
for sid in ['29201472','29201178','29201419']:
 try:validate_ids([sid])
 except AssertionError as error:denied[sid]=str(error)
 else:raise AssertionError('Transferred/approved ID unexpectedly admitted:'+sid)
groups=defaultdict(list)
for r in remaining['records']:groups[r['blocker']].append(r['id'])
state=read(R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json');keys=[e['key'] for e in state['qualified_events']];assert len(keys)==len(set(keys)) and 'state_of_survival-skin-29201178' not in keys
reg=read(A/'批量原生作业.json');proof=[]
for group in ['Z494','Z713']:
 t=reg['jobs'][group];assert t['released'];p=Path(t['failed_probe_evidence']);v=read(p);assert not v['qualified'] and not v['captured'] and v['uninstall']=='Success' and v['viewer_present_after'] is False;proof.append({'group':group,'evidence':str(p),'sha256':sha(p),'error':v['error'].splitlines()[0]})
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');new_paths=['宿主源码/v23_冻结宿主.json','原生输入/ss_visibility_M417_v23_1941','导出输入/ss_M417_D_encode_1943','导出作业/20261120-114116-943054','审图分段/M417','批量303/前段Visibility_M417_1927/原AnimationEvents审计.json'];assert all(not (E/p).exists() for p in new_paths)
result={'at':datetime.now().astimezone().isoformat(),'own_scope_count':len(scope['active']),'self_reviewed_pending_count':len(pending),'not_qualified_count':len(remaining['records']),'global_approved_count':len(scope['completed']),'main_window_unapproved_count':314-len(scope['completed'])-len(scope['active']),'total_configurations':314,'ownership_denial_checks':denied,'owned_probe_ids_still_admitted':['29200494','29200713'],'rejected1178_not_qualified':True,'qualified_event_keys_unique':True,'qualified_events_count':len(keys),'blocker_groups':dict(groups),'remaining_manifest':str(remaining_path),'failed_null_slot_probe_proofs':proof,'new_A_B_C':[0,0,0],'E_new_pipeline_paths_all_absent':new_paths,'large_output_root':str(DATA),'C_D_E_free_GiB':{d:round(shutil.disk_usage(d+':/').free/2**30,3) for d in ['C','D','E']},'archive_recovery_remaining_count':15,'archive_recovery_worker':'node16','last_recovery_job':'20261120-110247-45e2a8','last_recovery_job_state':'cancelled while queued beyond15minutes','archive_recovery_note':'29 identical-SHA archives recovered earlier; remaining15 at exact original node16 workspaces await a free machine slot. New recovery onlyD, use identical-SHA path map, never recreate original frames by rendering.','current_availability':str(A/'当前交付文件可用性.json'),'frozen_submissions_or_original_media_modified':False,'GUI_or_gallery_modified':False}
D=DATA/'任务回执';D.mkdir(exist_ok=True);p=D/('当前边界与接管_'+a.revision+'.json');assert not p.exists();p.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'checkpoint':str(p),'own':len(scope['active']),'pending':len(pending),'not_qualified':len(remaining['records']),'blocker_groups':dict(groups),'ownership_checks_passed':True,'events':len(keys)},ensure_ascii=False))
