import hashlib,json,math,subprocess
from datetime import datetime,timezone
from pathlib import Path
from PIL import Image
root=Path(r'D:\gamelab_cache\la_device_presentation_20261117');kb=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\LA_真机展示')
awm=r'C:\Users\linkang\AppData\Local\awm\bin\awm.exe'
cases=[('1005','20261117-150714-560c07','bba89824a5942775_capture_19ee5e970499_8e296802d500'),('1013','20261117-150912-894485','bba89824a5942775_capture_aa712cc126de_8e296802d500'),('1017','20261117-151020-a245f5','bba89824a5942775_capture_20bb3fa47f63_8e296802d500')]
report={'checked_at_utc':datetime.now(timezone.utc).isoformat(),'apk_sha256':'bba89824a5942775fe8aa7b0e5e20fe1850da1525433525e76508a28d5f2e2eb','version':'0.3.0/code3','game_presentation_accepted':False,'cases':[]}
for skin,job,dirname in cases:
    source=root/'viewer_sources'/dirname;out=root/'viewer_results'/job/'out'/job
    verify=json.loads(subprocess.check_output([awm,'verify',job,'--json'],cwd=source,text=True,encoding='utf-8'));assert verify['matches'] is True
    (root/f'viewer_v3_{skin}_verify.json').write_text(json.dumps(verify,indent=2),encoding='utf-8')
    session=json.loads((out/'session-report.json').read_text(encoding='utf-8-sig'))
    probe=json.loads((out/'final-probe.json').read_text(encoding='utf-8-sig'));complete=json.loads((out/'final-completion.json').read_text(encoding='utf-8-sig'))
    request=json.loads((source/'request.json').read_text(encoding='utf-8-sig'))
    assert str(probe['expected_root']['skinId'])==skin and probe['root_path_id']==request['rootPathId']
    assert session['other_package_paths_unchanged'] is True
    entry={'skin':skin,'job':job,'output':str(out),'verify':verify,'session':session,'probe':probe,'completion':complete,'source':str(source),'pngs':[]}
    if session['automation_passed']:
        assert complete['mode']=='full_original_timeline' and complete['capture_complete'] is True and not probe['errors']
        run=out/'runs'/complete['run_id'];frames=out/complete['frames_relative_dir'];rows=[json.loads(line) for line in (run/'frames.jsonl').read_text(encoding='utf-8-sig').splitlines() if line.strip()]
        expected=math.ceil(request['expectedDuration']*12-0.000001)
        assert len(rows)==expected==complete['frames_written'] and math.isclose(sum(r['duration_seconds'] for r in rows),request['expectedDuration'],abs_tol=1e-8)
        for row in rows:
            p=frames/row['file']
            with Image.open(p) as im:assert im.size==(2048,2048);im.verify()
            entry['pngs'].append({'index':row['index'],'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size})
        entry.update(run_directory=str(run),frame_directory=str(frames),jsonl_rows=len(rows),hold_sum=sum(r['duration_seconds'] for r in rows),unique_png_sha256=len({p['sha256'] for p in entry['pngs']}))
    else:assert probe['phase']=='failed' and probe['errors'] and complete['frames_written']==0
    report['cases'].append(entry)
devices=json.loads(subprocess.check_output([awm,'devices','--json'],text=True,encoding='utf-8'));device=next(d for d in devices if d['serial']=='5a6cd7d3');assert device['status']=='ready' and not device.get('job')
report['device_release']=device
(root/'viewer_v3_release_device.json').write_text(json.dumps(device,ensure_ascii=False,indent=2),encoding='utf-8')
(kb/'viewer_v3_result.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'report':str(kb/'viewer_v3_result.json'),'device_ready':True,'cases':[{'skin':c['skin'],'passed':c['session']['automation_passed'],'errors':c['probe']['errors'],'frame_directory':c.get('frame_directory'),'pngs':len(c['pngs']),'unique_png_sha256':c.get('unique_png_sha256')} for c in report['cases']]},ensure_ascii=False))
