"""Archive transferred in-flight source/native results after verify, uninstall and lease return."""
import hashlib,json,subprocess
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;STAGE=ROOT/'美术资产/交付暂存/A主城_20261119';OWN=Path('E:/CompetitorRender/LWFront_01a1f32a_20261119');AWM=r'C:\Users\linkang\AppData\Local\awm\bin\awm.exe'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
transfer=read(STAGE/'LW_前半_转交后50_0408.json');delegated=set(transfer['ids']);lease=read(Path('C:/ADHD_agent/KB/方法论/活动程序开发/X3云Unity接入_20261117/awm_device_lease.json'))
jobs=[]
for job,group in [('20261119-200329-56765f','Q5'),('20261119-200405-595b0b','R5'),('20261119-200500-be5784','S3')]:
    source=OWN/'原AWM输入'/('lwcity_v14-timeline-'+group+'-0407');native=OWN/'原AWM作业'/job/'out';rp=native/'receipt.json';receipt=read(rp)
    assert receipt['uninstall']=='Success' and receipt['viewer_present_after'] is False
    assert all(r['id'] in delegated for r in receipt['runs'])
    assert any(h.get('receipt')==str(rp) and h.get('state_after')=='released' and '01a1f32a' in h.get('owner','') for h in lease['history'])
    verification=json.loads(subprocess.check_output([AWM,'verify',job,'--dir',str(source),'--no-git','--json'],encoding='utf-8'));assert verification['matches']
    proof=native/'transfer_input_verify.json';proof.write_text(json.dumps(verification,ensure_ascii=False,indent=2),encoding='utf-8')
    runs=[]
    for run in receipt['runs']:
        sid=run['id'];done=native/sid/'cycle/done.json'
        if run['captured']:
            assert read(done)['capture_complete']
        runs.append({'id':sid,'native_capture_complete':run['captured'],'native_frames':str(native/sid/'cycle/frames') if run['captured'] else None,'timing':str(native/sid/'cycle/frames.jsonl') if run['captured'] else None,'done':str(done) if run['captured'] else None,'failure':run.get('error'),'run_receipt':run})
    jobs.append({'job':job,'input':str(source),'native_dir':str(native),'receipt':str(rp),'receipt_sha256':sha(rp),'input_verify':str(proof),'input_fingerprint_matches':True,'tool_uninstalled':True,'lease_return_in_history':True,'runs':runs})
value={'at':datetime.now().astimezone().isoformat(),'authority':'leader04:08 transfer of last50; no new render submissions','owner_next':'01a1f316-d2da-7420-be35-e7b1cfa90582','jobs':jobs,'captured_ids':[r['id'] for j in jobs for r in j['runs'] if r['native_capture_complete']],'failed_ids':[r['id'] for j in jobs for r in j['runs'] if not r['native_capture_complete']],
 'next':'Native complete is not GIF qualification. New owner may reuse original PNG/frames.jsonl/input directly to export full GIF+MP4+6s cover, visually review, then submit exact10. Failed runs retain probes. No source transform/PS edits and no GIF exports by former owner after transfer.'}
out=STAGE/'LW_转交50_QRS原帧交接_0413.json';out.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'handoff':str(out),'captured':value['captured_ids'],'failed':value['failed_ids'],'all_3_inputs_verify':True,'all_tools_uninstalled_and_leases_returned':True},ensure_ascii=False))
