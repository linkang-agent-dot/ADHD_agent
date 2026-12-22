"""Prefer unsubmitted, source-supported front-half roots with fewer native components."""
import argparse,json
from pathlib import Path
from datetime import datetime
ROOT=Path(__file__).resolve().parent.parent;STAGE=ROOT/'美术资产/交付暂存/A主城_20261119';BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
ap=argparse.ArgumentParser();ap.add_argument('--limit',type=int,default=10);ap.add_argument('--exclude',nargs='*',default=[]);args=ap.parse_args();assert 0<args.limit<=20
scope=read(STAGE/'LW_前半_范围与进度.json');owned={r['id']:r for r in scope['records']}
blocked=[{'id':'16001','reason':'Original full native pixel framing remained clipped; old PS bounds previously made camera too far','evidence':r'D:\gamelab_cache\_awm\20261120\lwcity_v13six_outputs\out\receipt.json'},
 {'id':'16007','reason':'Original native full pixel framing remained clipped','evidence':r'D:\gamelab_cache\_awm\20261120\lwcity_v13six_outputs\out\receipt.json'},
 {'id':'16018','reason':'Original native full pixel framing remained clipped','evidence':r'D:\gamelab_cache\_awm\20261120\lwcity_v13six_outputs\out\receipt.json'},
 {'id':'10019','reason':'Original idle Default length2s sampled time0 and playingfalse; do not force animation','evidence':str(STAGE/'LastWar原节日_两款重整_0100/manifest.json')},
 {'id':'16013','reason':'Original Default did not bind','evidence':r'D:\gamelab_cache\_awm\20261119\lwcity_v9c2_outputs\out\receipt.json'}]
block_path=STAGE/'LW_前半_阻塞清单.json'
existing=read(block_path)['records'] if block_path.exists() else []
merged={r['id']:r for r in blocked};merged.update({r['id']:r for r in existing});blocked=list(merged.values())
blocked_ids={r['id'] for r in blocked}
for r in blocked:r['name']=owned[r['id']]['name'];r['resume_condition']='New source-proven host/init/framing support and fresh native self-review; no quality override'
(STAGE/'LW_前半_阻塞清单.json').write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'records':blocked},ensure_ascii=False,indent=2),encoding='utf-8')
excluded=set(args.exclude)
excluded.update(scope.get('delegation',{}).get('ids',[]))
active_path=STAGE/'LW_前半_在途作业.json'
if active_path.exists():
    active=read(active_path)
    for job in active.get('jobs',[])+active.get('prepared',[]):
        excluded.update(job.get('captured_ids',[]))
        if job.get('state_at_snapshot') in ('submitted','running') or ('job' in job and job['job'] is None):excluded.update(job.get('ids',[]))
rows=[r for r in read(BASE/'night/front_timeline_candidates.json')['records'] if not owned[r['id']].get('staged_self_review_pass') and r['id'] not in blocked_ids|excluded]
rows.sort(key=lambda r:(r['priority'],r['component_counts'].get('ParticleSystem',0)+10*r['component_counts'].get('Animator',0),r['ordinal']))
selected=rows[:args.limit]
target=BASE/'night/front_next_supported.json';target.write_text(json.dumps({'records':selected,'eligible_remaining':len(rows),'scope':'front172 only; component-count ranking is a scheduling heuristic, not playback or quality approval'},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'eligible':len(rows),'next10':[{'id':r['id'],'name':r['name'],'particles':r['component_counts'].get('ParticleSystem',0),'animators':r['component_counts'].get('Animator',0)} for r in selected],'output':str(target)},ensure_ascii=False))
