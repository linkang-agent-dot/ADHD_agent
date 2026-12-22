import json,hashlib
from pathlib import Path
from datetime import datetime
D=Path(r'D:\gamelab_cache\_awm\20261119\pns_night_01a1f316_cdn_results')
def text(p):
 raw=p.read_bytes();return raw.decode('utf-16' if raw.startswith((b'\xff\xfe',b'\xfe\xff')) else 'utf-8-sig')
status=json.loads(text(D/'job_final.json'));log=text(D/'worker_cleanup.log');preflight=text(D/'out/preflight.txt')
assert status['id']=='20261119-130243-2144f1' and status['state']=='passed' and status['exitCode']==0
assert status['device']['serial']=='RFCW70RHYGA' and 'preexisting_target=false' in preflight
assert '[awm] device cleanup: uninstalled com.global.ztmslg' in log
receipt={'at':datetime.now().astimezone().isoformat(),'job':status['id'],'serial':'RFCW70RHYGA','package':'com.global.ztmslg','preexisting_target':False,'terminal_state':status['state'],'exit_code':status['exitCode'],'cleanup_verified_by_worker':'[awm] device cleanup: uninstalled com.global.ztmslg','cleanup_log':str(D/'worker_cleanup.log'),'cleanup_log_sha256':hashlib.sha256((D/'worker_cleanup.log').read_bytes()).hexdigest(),'job_receipt':str(D/'job_final.json'),'scope':'Only this jobs newly installed original P&S; no other apps/jobs/mirrors touched','native_outcome':'Game network dialog Cannot resolve destination host; public original resource config endpoint recovered from own PID resource URL, no raw logcat retained','resource_probe':str(D/'out/resource_cdn_probe.json')}
(D/'return_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(receipt,ensure_ascii=False))
