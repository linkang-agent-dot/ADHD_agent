"""Refresh only this window's registered jobs and import per-run failures honestly."""
import argparse,json,subprocess
from datetime import datetime
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--job',required=True);ap.add_argument('--input',required=True,type=Path);ap.add_argument('--native-dir',type=Path);ap.add_argument('--prepared',nargs='*',type=Path,default=[]);args=ap.parse_args()
ROOT=Path(__file__).resolve().parent.parent;STAGE=ROOT/'美术资产/交付暂存/A主城_20261119';AWM=r'C:\Users\linkang\AppData\Local\awm\bin\awm.exe'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
write=lambda p,v:p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
scope=read(STAGE/'LW_前半_范围与进度.json');owned={r['id']:r for r in scope['records']}
target=STAGE/'LW_前半_在途作业.json';doc=read(target);jobs={j['id']:j for j in doc['jobs']}
OWN_E=Path('E:/CompetitorRender/LWFront_01a1f32a_20261119').resolve()
def input_spec(p):
    p=p.resolve();assert p.is_relative_to((STAGE/'原AWM输入').resolve()) or p.is_relative_to(OWN_E/'原AWM输入')
    batch=read(p/'batch.json');ids=[a['id'] for r in batch['runs'] for a in r['aliases']];assert set(ids)<=owned.keys()
    return {'input':str(p), 'ids':ids}
jobs[args.job]={**jobs.get(args.job,{}),'id':args.job,'kind':'native_capture',**input_spec(args.input)}
if args.native_dir:
    p=args.native_dir.resolve();assert p.is_relative_to(OWN_E/'原AWM作业') or p.is_relative_to((STAGE/'原AWM作业').resolve());jobs[args.job]['native_dir']=str(p)
blockpath=STAGE/'LW_前半_阻塞清单.json';blocked={r['id']:r for r in read(blockpath)['records']}
terminal={'passed','failed','cancelled','error','lost'}
for j in jobs.values():
    if j.get('backend_state') not in terminal or j['id']==args.job:
        status=json.loads(subprocess.check_output([AWM,'status',j['id'],'--json'],encoding='utf-8'))
        j['backend_state']=status['state'];j['backend_checked_at']=datetime.now().astimezone().isoformat()
        if status.get('device'):j['serial']=status['device']['serial']
    j['state_at_snapshot']=j.get('state_at_snapshot') if j.get('state_at_snapshot')=='passed_imported' else j['backend_state']
    receipt=Path(j.get('native_dir',str(STAGE/'原AWM作业'/j['id']/'out')))/'receipt.json'
    if j['kind']!='native_capture' or not receipt.exists():continue
    r=read(receipt);j['receipt']=str(receipt);j['tool_uninstalled']=r.get('uninstall')=='Success' and r.get('viewer_present_after') is False
    j['captured_ids']=[x['id'] for x in r['runs'] if x['captured']];j['blocked_ids']=[x['id'] for x in r['runs'] if not x['captured']]
    for x in r['runs']:
        if x['captured']:continue
        assert x['id'] in owned
        row={**blocked.get(x['id'],{}),'id':x['id'],'name':owned[x['id']]['name'],'reason':x.get('error','Native capture did not complete'),'evidence':str(receipt),'source_job':j['id'],'resume_condition':'Source-proven material/init/framing correction and a fresh complete native capture plus visual review; no quality override'}
        probe_path=receipt.parent/x['id']/'failure-outputs/probe.json'
        if probe_path.exists():
            probe=read(probe_path);row['failure_probe']=str(probe_path)
            row['native_source_gate']={k:probe.get(k) for k in ('sourceCountsMatch','particles','animators','directors','missingScripts','loadErrors','error')}
        blocked[x['id']]=row
resolved={r['id'] for r in scope['records'] if r.get('staged_self_review_pass')}
for manifest in STAGE.glob('LastWar原Timeline_*/manifest.json'):
    m=read(manifest)
    for x in m.get('blocked_runs',[]):
        if not x.get('postprocess_blocked'):continue
        sid=x['id'];assert sid in owned
        blocked[sid]={**blocked.get(sid,{}),'id':sid,'name':owned[sid]['name'],'reason':x['postprocess_blocked'],'postprocess_evidence':x,'evidence':str(manifest),'source_job':m.get('source_job'),'resume_condition':'Original-frame/source proof and explicit visual review; preserve original colors and do not infer an engine error from a pixel count alone.'}
for sid in resolved:blocked.pop(sid,None)
doc.update(at=datetime.now().astimezone().isoformat(),jobs=list(jobs.values()),prepared=[{**input_spec(p),'job':None} for p in args.prepared])
native=[j for j in doc['jobs'] if j['kind']=='native_capture'];terminal={'passed','failed','cancelled','error','lost'}
recent=[j for j in native if j['backend_state'] in terminal][-2:]+[j for j in native if j['backend_state'] not in terminal]
doc['summary']='；'.join([j['id']+' '+j['backend_state']+(' captured='+','.join(j['captured_ids']) if 'captured_ids' in j else '') for j in recent])+'；准备'+str(len(doc['prepared']))+'组。完整历史见jobs，数量以逐款视觉审查及总账为准。'
delegated=set(scope.get('delegation',{}).get('ids',[]));active_blocks=[r for sid,r in blocked.items() if sid not in delegated];delegated_history=[r for sid,r in blocked.items() if sid in delegated]
write(target,doc);write(blockpath,{'at':doc['at'],'records':list(blocked.values()),'retained_active_records':active_blocks,'retained_active_count':len(active_blocks),'delegated_historical_records':delegated_history,'delegated_historical_count':len(delegated_history),'scope_note':'Delegated failures are historical handoff evidence, not the receiving windows current status. This window only owns the retained scope.'})
print(json.dumps({'register':str(target),'summary':doc['summary'],'blocked_configurations':len(blocked)},ensure_ascii=False))
