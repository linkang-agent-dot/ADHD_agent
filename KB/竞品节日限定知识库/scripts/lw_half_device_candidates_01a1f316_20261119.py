import json,argparse
from pathlib import Path
D=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119\half_01a1f316')
def read(p):
 raw=p.read_bytes();return json.loads(raw.decode('utf-16' if raw.startswith((b'\xff\xfe',b'\xfe\xff')) else 'utf-8-sig'))
ap=argparse.ArgumentParser();ap.add_argument('--stamp',default='2228');args=ap.parse_args();assert args.stamp.isdigit()
devices=read(D/('devices_'+args.stamp+'.json'));workers=read(D/('workers_'+args.stamp+'.json'));leases=read(Path(r'C:\ADHD_agent\KB\方法论\活动程序开发\X3云Unity接入_20261117\awm_device_lease.json'))['devices']
for w in workers:
 if w['name']=='mac13':print('WORKER',json.dumps({k:w.get(k) for k in ['name','state','capacity','running','deviceRunning','queued']}))
for d in devices:
 if d['platform']=='android' and d['status'] in ['ready','asleep'] and not d.get('job') and not d.get('locked') and leases.get(d['serial'],{}).get('state')=='released':
  print('DEVICE',json.dumps({k:d.get(k) for k in ['worker','serial','model','release','sdk','status','locked','abi']},ensure_ascii=False))
