import hashlib,json,math,subprocess
from datetime import datetime,timezone
from pathlib import Path
from PIL import Image
root=Path(r'D:\gamelab_cache\la_device_presentation_20261117');kb=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\LA_真机展示')
awm=r'C:\Users\linkang\AppData\Local\awm\bin\awm.exe'
cases=[('1005','20261117-151718-e60efd','4dd7073fc0f4d6f5_capture_19ee5e970499_8e296802d500'),('1013','20261117-151837-723c18','4dd7073fc0f4d6f5_capture_aa712cc126de_8e296802d500')]
report={'checked_at_utc':datetime.now(timezone.utc).isoformat(),'apk_sha256':'4dd7073fc0f4d6f56a8c0ca1b3b26ef26c25dfa03d2c4ca35bec34a7cceb1fe2','version':'0.5.0/code5','game_presentation_accepted':False,'cases':[]}
for skin,job,dirname in cases:
    source=root/'viewer_sources'/dirname;out=root/'viewer_results'/job/'out'/job
    verify=json.loads(subprocess.check_output([awm,'verify',job,'--json'],cwd=source,text=True,encoding='utf-8'));assert verify['matches'] is True
    (root/f'viewer_v5_{skin}_verify.json').write_text(json.dumps(verify,indent=2),encoding='utf-8')
    session=json.loads((out/'session-report.json').read_text(encoding='utf-8-sig'));probe=json.loads((out/'final-probe.json').read_text(encoding='utf-8-sig'));complete=json.loads((out/'final-completion.json').read_text(encoding='utf-8-sig'));request=json.loads((source/'request.json').read_text(encoding='utf-8-sig'))
    assert str(probe['expected_root']['skinId'])==skin and probe['root_path_id']==request['rootPathId']
    assert session['automation_passed'] and session['other_package_paths_unchanged'] and session['new_viewer_uninstalled'] and not session['errors'] and not probe['errors']
    assert complete['mode']=='full_original_timeline' and complete['capture_complete'] is True
    run=out/'runs'/complete['run_id'];frames=out/complete['frames_relative_dir'];rows=[json.loads(line) for line in (run/'frames.jsonl').read_text(encoding='utf-8-sig').splitlines() if line.strip()]
    expected=math.ceil(request['expectedDuration']*12-0.000001);assert len(rows)==expected==complete['frames_written']
    assert math.isclose(sum(r['duration_seconds'] for r in rows),request['expectedDuration'],abs_tol=1e-8)
    images=[]
    for row in rows:
        p=frames/row['file']
        with Image.open(p) as im:assert im.size==(2048,2048);im.verify()
        images.append({'index':row['index'],'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size})
    report['cases'].append({'skin':skin,'job':job,'output':str(out),'run_directory':str(run),'frame_directory':str(frames),'source':str(source),'verify':verify,'session':session,'probe':probe,'completion':complete,'pngs':images,'jsonl_rows':len(rows),'hold_sum':sum(r['duration_seconds'] for r in rows),'unique_png_sha256':len({p['sha256'] for p in images})})
devices=json.loads(subprocess.check_output([awm,'devices','--json'],text=True,encoding='utf-8'));device=next(d for d in devices if d['serial']=='5a6cd7d3');assert device['status']=='ready' and not device.get('job')
report['device_release']=device
(root/'viewer_v5_release_device.json').write_text(json.dumps(device,ensure_ascii=False,indent=2),encoding='utf-8')
(kb/'viewer_v5_result.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'report':str(kb/'viewer_v5_result.json'),'device_ready':True,'cases':[{'skin':c['skin'],'job':c['job'],'frame_directory':c['frame_directory'],'pngs':len(c['pngs']),'unique_png_sha256':c['unique_png_sha256'],'duration':c['hold_sum']} for c in report['cases']]},ensure_ascii=False))
