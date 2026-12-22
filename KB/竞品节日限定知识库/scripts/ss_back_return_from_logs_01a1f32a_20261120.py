"""Return only own passed device job using verbatim uninstall log; original receipt follows with artifacts."""
import argparse,json,subprocess,hashlib,sys
from pathlib import Path
from datetime import datetime
ap=argparse.ArgumentParser();ap.add_argument('--job',required=True);a=ap.parse_args()
S=Path(__file__).resolve().parent;D=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
jobs=read(D/'作业.json')['jobs'];j=next(v for k,v in jobs.items() if k.startswith('own_') and v['native_job']==a.job)
def run(args):return subprocess.check_output([AWM,*args],encoding='utf-8')
st=json.loads(run(['status',a.job,'--json']));assert st['state']=='passed' and st.get('hasOutputs')
vf=json.loads(run(['verify',a.job,'--dir',j['native_input'],'--no-git','--json']));assert vf['matches']
logs=run(['logs',a.job,'--tail','200']);returns=[json.loads(x[len('OWN_TOOL_RETURN '):]) for x in logs.splitlines() if x.startswith('OWN_TOOL_RETURN ')]
assert len(returns)==1;r=returns[0]
assert r['serial']==st['device']['serial'] and r['package']=='com.tap4fun.ssoriginal' and r['uninstall']=='Success' and r['viewer_present_after'] is False and r['preexisting_target'] is False
O=D/'设备回执';O.mkdir(exist_ok=True);lp=O/(a.job+'_原作业日志.txt');lp.write_text(logs,encoding='utf-8')
p=O/(a.job+'_日志取证归还.json');assert not p.exists()
proof=dict(at=datetime.now().astimezone().isoformat(),scope='Log-derived cleanup evidence, not a replacement for the original receipt.json. Original receipt and raw artifacts remain in passed native job and are collected separately.',native_job=a.job,status=st,input_verify=vf,verbatim_log=str(lp),verbatim_log_sha256=hashlib.sha256(lp.read_bytes()).hexdigest(),observed_return=r,local_native_bulk_fetched=False)
p.write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
subprocess.run([sys.executable,'-X','utf8',str(S/'la_device_original_lease.py'),'--release','--serial',r['serial'],'--owner','主城Codex01a1f32a / SS后半原资源','--request','SS原生作业完成，原日志卸载Success/工具不存在，立即归还；原receipt与原帧另行取回','--ended-job',a.job,'--receipt',str(p)],check=True)
print(p)
