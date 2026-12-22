"""Fresh independent package-absence evidence when the original disk-full receipt is unreadable."""
import json,subprocess,sys
from datetime import datetime
from pathlib import Path
E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');R=Path(__file__).resolve().parent;AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');owner='Codex01a1f6a7 / SS让渡Night20';request='SS让渡20原资源Visibility受限宿主原生验证；不装游戏、不登录、不抢job/镜像；未恢复分支失败即停，卸本窗工具归还'
def run(args):return subprocess.run(args,capture_output=True,encoding='utf-8',errors='replace',check=True)
raw=run([AWM,'logs','20261120-045003-e90506']).stdout;(E/'rescue_sender/observed_job.log').write_text(raw,encoding='utf-8')
checks=[json.loads(x.split('PACKAGE_CHECK ',1)[1]) for x in raw.splitlines() if x.startswith('PACKAGE_CHECK ')];assert len(checks)==2 and all(c['present'] is False and not c['stdout'] for c in checks)
regp=E/'jobs.json';reg=json.loads(regp.read_text(encoding='utf-8-sig'))
for key in ['001','002']:
    row=reg['jobs'][key];check=next(c for c in checks if c['serial']==row['serial']);state=json.loads(run([AWM,'status',row['job'],'--json']).stdout);assert state['state'] in ['passed','failed']
    p=E/'设备回执'/f'{key}_远端磁盘后独立核包.json';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'original_job':row['job'],'original_job_state':state['state'],'original_receipt_success_not_assumed':True,'independent_check_job':'20261120-045003-e90506','serial':row['serial'],'package':check['package'],'viewer_present_after':False,'evidence':str(E/'rescue_sender/observed_job.log'),'uninstall_success_in_original002_log':key=='002'},ensure_ascii=False,indent=2),encoding='utf-8')
    result=run([sys.executable,'-X','utf8',str(R/'la_device_original_lease.py'),'--owner',owner,'--request',request,'--serial',row['serial'],'--release','--receipt',str(p),'--ended-job',row['job']]);print(result.stdout.strip(),flush=True);row.update(released=True,receipt=str(p),last_status=state,independent_cleanup_verified=True)
regp.write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8')
