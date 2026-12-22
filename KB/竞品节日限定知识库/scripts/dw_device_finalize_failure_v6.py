import json,subprocess
from datetime import datetime,timezone
from pathlib import Path
cache=Path(r'D:\gamelab_cache\la_device_presentation_20261117');kb=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\LA_真机展示\DW')
kb.mkdir(exist_ok=True)
awm=r'C:\Users\linkang\AppData\Local\awm\bin\awm.exe';job='20261117-153354-f422f5';cleanup='20261117-153540-8c3b88'
source=cache/'viewer_sources/621a731e9699e17c_capture_f96457ccb3b8_9552eab8bbe0';out=cache/'viewer_results'/job/'out'/job
probe=json.loads((out/'final-probe.json').read_text(encoding='utf-8-sig'));complete=json.loads((out/'final-completion.json').read_text(encoding='utf-8-sig'));session=json.loads((out/'session-report.json').read_text(encoding='utf-8-sig'))
log=out/'viewer-logcat-12719.txt';evidence=[{'line':i+1,'text':line} for i,line in enumerate(log.read_text(encoding='utf-8-sig').splitlines()) if 'Invalid serialized file version.' in line]
assert len(evidence)==18 and probe['loaded_bundles']==0 and complete['frames_written']==0
assert probe['graphics_api']=='OpenGLES3' and probe['color_space']=='Linear'
assert all('Expected version: 2022.3.61f1c1. Actual version: 2021.3.58f1.' in e['text'] for e in evidence)
verify=json.loads(subprocess.check_output([awm,'verify',job,'--json'],cwd=source,text=True,encoding='utf-8'));assert verify['matches'] is True
cleanupsource=cache/'cleanup_viewer_v6_20261118-033548-003'
cleanupverify=json.loads(subprocess.check_output([awm,'verify',cleanup,'--json'],cwd=cleanupsource,text=True,encoding='utf-8'));assert cleanupverify['matches'] is True
cleanupout=cache/'viewer_results'/cleanup/'out'/cleanup
clean=json.loads((cleanupout/'cleanup.json').read_text(encoding='utf-8-sig'));assert clean['only_new_viewer_uninstalled'] and clean['other_packages_unchanged'] and clean['recovered']
devices=json.loads(subprocess.check_output([awm,'devices','--json'],text=True,encoding='utf-8'));device=next(d for d in devices if d['serial']=='5a6cd7d3');assert device['status']=='ready' and not device.get('job')
report={'checked_at_utc':datetime.now(timezone.utc).isoformat(),'root':'40001','job':job,'status':'failed_before_root_load','apk_sha256':'621a731e9699e17cc6d0909d8a3004fd1b718c5871cf821a918bf84ab61b67f9','version':'0.6.0/code6','output':str(out),'probe':probe,'completion':complete,'session':session,'verify':verify,'raw_native_log':str(log),'version_error_evidence':evidence,'root_cause':'Original serialized file Unity 2021.3.58f1 rejected by player Unity 2022.3.61f1c1; all 18 target bundles failed before dependency/material/root inspection.','root_40002_status':'staged_not_submitted_same_18_bundle_version_failure','cleanup_job':cleanup,'cleanup':clean,'cleanup_verify':cleanupverify,'device_release':device,'game_presentation_accepted':False}
(cache/'dw_v6_release_device.json').write_text(json.dumps(device,ensure_ascii=False,indent=2),encoding='utf-8')
(kb/'viewer_v6_result.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'report':str(kb/'viewer_v6_result.json'),'native_version_errors':len(evidence),'loaded_bundles':0,'frames':0,'device_ready':True},ensure_ascii=False))
