"""Read-only availability receipt for the authorized native march-FX line."""
import argparse,hashlib,json,shutil,subprocess
from collections import Counter
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
AWM=Path.home()/'AppData/Local/awm/bin/awm.exe'
ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);ap.add_argument('--probe',type=Path,required=True);a=ap.parse_args()
assert a.output.suffix=='.json' and not a.output.exists()
def call(*args):
    r=subprocess.run([str(AWM),*args],capture_output=True,encoding='utf-8',timeout=30)
    return json.loads(r.stdout) if r.returncode==0 else {'query_failed':True,'exit_code':r.returncode}
devices=call('devices','--json');assert isinstance(devices,list)
counts=Counter(d['status'] for d in devices)
one=next(d for d in devices if d['serial']=='5a6cd7d3')
one_status=call('status',one['job'],'--json') if one.get('job') else {}
probe=json.loads(a.probe.read_text(encoding='utf-8'))
lease_path=Path(r'C:\ADHD_agent\KB\方法论\活动程序开发\X3云Unity接入_20261117\awm_device_lease.json')
leases=json.loads(lease_path.read_text(encoding='utf-8-sig'))['devices']
job=call('status',probe['job'],'--json')
assert job['state']=='passed' and job['exitCode']==0 and probe['read_only']
row={'at':datetime.now().astimezone().isoformat(),'authority':'20261119_1711新派送：AWM仅补C及同类随附效果缺口，正常可见入口；DW/LastZ不重试。',
    'devices_total':len(devices),'device_status_counts':dict(counts),
    'busy_ratio':sum(bool(d.get('job')) for d in devices)/len(devices),
    'oneplus':{**{k:one.get(k) for k in ['serial','model','status','job','checkedAt']},
        'job_state':one_status.get('state'),'job_user':one_status.get('user'),'action':'他人任务，不接管、不取屏、不取消'},
    'S21':{'serial':probe['serial'],'probe':str(a.probe),'probe_sha256':hashlib.sha256(a.probe.read_bytes()).hexdigest(),
        'installed_LA':probe['installed'],'identity_matches_origin':probe['identity_matches_origin'],
        'game_launched':probe['game_launched'],'screen_captured':probe['screen_captured'],
        'our_registration_state':leases[probe['serial']]['state'],'job':probe['job'],'job_state':job['state']},
    'cancelled_own_unassigned_job':'20261119-113104-71dd26',
    'new_recording_segments':0,'new_qualified_GIFs':0,'active_own_device_jobs':[],
    'mirrors_started_or_closed':0,'DW_or_LastZ_retried':False,
    'disk_free_GiB':{d:round(shutil.disk_usage(d+':\\').free/2**30,3) for d in ['C','D']},
    'current_blocker':'已验证LA访客所在OnePlus在他人job中；备用S21当前未装LA。尚无可确认正常入口的C装扮，不录主城特效/UAV冒充C。',
    'next':'按占用率复核已验证LA机释放；可继续离线查原资源/新交付。真正录到正常行进+默认宿主+完整特效周期再转GIF、挂原MP4、每10款统一验收。'}
a.output.parent.mkdir(parents=True,exist_ok=True)
a.output.write_text(json.dumps(row,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'output':str(a.output),'status':'native_capture_blocked','devices':row['device_status_counts'],
    'busy_ratio':row['busy_ratio'],'recordings':0,'GIFs':0,'S21_released':leases[probe['serial']]['state']=='released'},ensure_ascii=False))
