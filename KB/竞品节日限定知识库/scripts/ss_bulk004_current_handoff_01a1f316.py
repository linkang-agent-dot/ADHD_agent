"""Share exact current bulk004 media/rejection state without changing final ownership or counts."""
import json,argparse
from pathlib import Path
from datetime import datetime
from ss_scope_guard_01a1f316_20261120 import current_scope
ap=argparse.ArgumentParser();ap.add_argument('--revision',default='2010');args=ap.parse_args();assert args.revision.isascii() and args.revision.replace('_','').isalnum()
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));ids=['29201189','29201190','29201419','29201479','29201472','29201475','29201179','29201180','29201178','29201052'];closed=current_scope()['completed'];root=read(A/'manifest.json');byid={r['id']:r for r in root['records']};approved={r['id']:r for r in read(A/'leader已批_汇总/manifest.json')['records']};remaining={r['id']:r for r in read(Path(read(A/'当前剩余.json')['manifest']))['records']};rows=[]
for sid in ids:
 row={'id':sid,'globally_approved_complete':sid in closed,'new_count_from_handoff':0}
 if sid in closed:row.update(status='already_approved_do_not_reencode_report_or_count',approved_record=approved[sid])
 elif byid.get(sid,{}).get('qualified'):row.update(status='self_reviewed_only_leader_pending_do_not_recount',current_record=byid[sid],frozen_submissions=[b for b in root.get('bulk_review_batches',[]) if sid in b['ids']])
 else:row.update(status='rejected_small_still_blocked',current_blocker=remaining.get(sid),current_record=byid.get(sid))
 rows.append(row)
out={'at':datetime.now().astimezone().isoformat(),'request':'Main window reported receipt of09:06 bulk004 transfer at19:55; this snapshot supplies current state without rolling back09:21 final/09:32 rejection policy.','ids':ids,'records':rows,'new_bulk004_jobs_in_this_turn':0,'new_bulk004_production_paused_to_avoid_overlap':True,'ownership_or_approved_set_modified':False,'existing_frames_media_and_frozen_manifests_preserved':True,'cover1178_candidate':str(A/'回补报审_1178近景封面_1335/manifest.json'),'cover1178_is_not_new_appearance_or_full_cycle_fix':True,'canonical_policy':str(A/'最终口径_0921.json'),'current_pending_index':str(A/'当前待审索引.json'),'new_A_B_C':[0,0,0]}
out.update(current_assignment_overlay=str(A/'bulk004_接回主城_执行覆盖_2018.json'),request='Latest19:55 production transfer overlay for six unfinished IDs; original approved closure and09:32 rejection remain binding. Historical2010 snapshot is superseded by this corrected state.')
p=A/('bulk004_当前交接入口_'+args.revision+'.json');assert not p.exists();p.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'entry':str(p),'approved_closed':[r['id'] for r in rows if r['globally_approved_complete']],'self_reviewed_pending':[r['id'] for r in rows if r['status']=='self_reviewed_only_leader_pending_do_not_recount'],'blocked':[r['id'] for r in rows if r['status']=='rejected_small_still_blocked'],'new_count':0},ensure_ascii=False))
