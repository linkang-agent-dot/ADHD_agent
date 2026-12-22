"""Persist terminal cancellation evidence without copying redundant original PNGs."""
import argparse,json,subprocess
from pathlib import Path
from datetime import datetime

E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120')
ap=argparse.ArgumentParser();ap.add_argument('--job',required=True);ap.add_argument('--input',required=True);a=ap.parse_args()
awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe');src=E/'原生输入'/a.input
assert src.is_dir()
def call(*args):return subprocess.check_output([awm,*args],encoding='utf-8',errors='replace')
status=json.loads(call('status',a.job,'--json'));assert status['state']=='cancelled'
verify=json.loads(call('verify',a.job,'--dir',str(src),'--no-git','--json'));assert verify['matches']
log=call('logs',a.job);assert 'device cleanup: uninstalled com.tap4fun.ssoriginal' in log
d=E/'原生作业'/a.job;d.mkdir(parents=True,exist_ok=True)
for name,v in [('job_status.json',status),('source_verify.json',verify)]:
 (d/name).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
(d/'job.log').write_text(log,encoding='utf-8')
receipt={'at':datetime.now().astimezone().isoformat(),'job':a.job,'input':str(src),'terminal_state':'cancelled','input_matches':True,'backend_explicitly_uninstalled_owned_tool':True,'package':'com.tap4fun.ssoriginal','independent_pm_absence_check_claimed':False,'other_apps_or_mirrors_modified':False,'qualified_media_from_cancelled_job':False,'source_status':str(d/'job_status.json'),'source_log':str(d/'job.log')}
(d/'取消与后端清理回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(receipt,ensure_ascii=False))
