"""Record source-ready exact candidates awaiting native capture, without altering frozen submissions."""
import argparse,hashlib,json,shutil
from collections import Counter
from datetime import datetime
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--revision',required=True);p.add_argument('--phase',choices=['disk_blocked','resumed'],default='disk_blocked');a=p.parse_args();assert a.revision.replace('_','').isalnum()
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
from ss_scope_guard_01a1f316_20261120 import current_scope
scope=current_scope();pointer=read(A/'当前剩余.json');m=read(Path(pointer['manifest']));remaining={r['id'] for r in m['records']};at=datetime.now().astimezone().isoformat();free=shutil.disk_usage('D:/').free
assert (free<5*2**30 if a.phase=='disk_blocked' else free>=5*2**30),'Disk phase disagrees with fresh free space'
specs=[('S701_1655','v16',['ss_visibility_S701_v16_1702','ss_visibility_S702_v16_1702']),('S801_1659','v17',['ss_visibility_S801_v17_1707','ss_visibility_S802_v17_1707']),('S901_1704','v18',[])]
pending=[]
for rev,version,inputs in specs:
 claim=A/('认领_前段Visibility_'+rev+'.json');c=read(claim);b=E/'批量303'/('前段Visibility_'+rev);closure=b/'原根与闭包/十根原对象引用闭包.json';interval=b/'原区间计划.json';events=b/'原AnimationEvents构建前审计.json';g=read(closure);it=read(interval);assert {r['id'] for r in g['records']}==set(c['ids'])=={r['id'] for r in it['records']};assert all(r['all_original_PPtrs_resolved'] for r in g['records']) and read(events)['all_empty']
 byid={}
 for inp in inputs:
  f=E/'原生输入'/inp/'input.json';identity=read(f);assert identity['sha256']==sha(f.parent/'SsOriginalCapture.apk')
  for sid in identity['ids']:byid[sid]=str(f.parent)
 if inputs:assert set(byid)==set(c['ids'])
 for sid in c['ids']:
  pending.append({'id':sid,'claim':str(claim),'source_object_closure':str(closure),'source_interval_plan':str(interval),'source_events_audit':str(events),'original_source_ready':True,'source_bundles_missing':False,'host_revision':version,'native_input':byid.get(sid),'host_build_state':'built_and_frozen' if inputs else 'prepared; current build state in UnityProject/outputs/v18','blocker':'awaiting_native_after_worker_restart_and_D_disk_floor' if a.phase=='disk_blocked' else 'awaiting_native_capture','qualified':False,'ready_for_gallery':False})
ids={r['id'] for r in pending};assert len(pending)==len(ids)==29 and ids<=remaining and ids<=scope['active'] and not ids&scope['completed']
byid={r['id']:r for r in pending}
for r in m['records']:
 if r['id'] in byid:r.update(prior_blocker=r['blocker'],blocker=byid[r['id']]['blocker'],prepared_native_capture=byid[r['id']])
D=A/('当前剩余_'+a.revision);assert not D.exists();D.mkdir();(D/'逐款JSON').mkdir()
for r in m['records']:(D/'逐款JSON'/(r['id']+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
m.update(at=at,global_completed_count=len(scope['completed']),counts=dict(Counter(r['blocker'] for r in m['records'])),prepared_native_pending_count=29)
(D/'manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
pointer.update(at=at,global_completed_count=len(scope['completed']),manifest=str(D/'manifest.json'),sha256=sha(D/'manifest.json'),counts=m['counts'],prepared_native_pending_count=29)
(A/'当前剩余.json').write_text(json.dumps(pointer,ensure_ascii=False,indent=2),encoding='utf-8')
proof={'at':at,'phase':a.phase,'D_free_bytes':free,'minimum_D_free_bytes':5*2**30,'no_new_render_or_build_started_below_floor':True,'ids':[r['id'] for r in pending],'records':pending,'current_remaining':str(D/'manifest.json'),'A_B_C_added':[0,0,0],'lost_jobs':['20261120-090911-527aaa','20261120-090404-8161a2'],'original_lost_job_raw_complete_unqualified_ids':['29200307','29200308','29200317'],'note':'Lost-job logs are not accepted media. No source resources marked missing. Resume only after D>=5GiB, fresh device/worker checks and tool return proof.'}
(D/'已备源29_恢复.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'checkpoint':str(D/'已备源29_恢复.json'),'D_free_GiB':round(free/2**30,3),'prepared':29,'remaining':len(m['records']),'global_completed':len(scope['completed']),'new_A_B_C':[0,0,0]},ensure_ascii=False))
