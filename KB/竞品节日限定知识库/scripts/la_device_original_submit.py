import argparse,hashlib,json,shutil,subprocess,uuid
from datetime import datetime
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--launch',action='store_true');ap.add_argument('--tap',nargs=2,type=int);ap.add_argument('--swipe',nargs=5,type=int);ap.add_argument('--wait',type=int,default=3);args=ap.parse_args()
cache=Path(r'D:\gamelab_cache\la_device_presentation_20261117\original_continue');cache.mkdir(exist_ok=True)
tag='launch' if args.launch else 'tap_'+'_'.join(map(str,args.tap)) if args.tap else 'swipe_'+'_'.join(map(str,args.swipe)) if args.swipe else 'inspect'
script=Path(__file__).with_name('la_device_original_step.py');sha=hashlib.sha256(script.read_bytes()).hexdigest()[:10]
source=cache/'sources'/(tag+'_'+str(args.wait)+'_'+sha);source.mkdir(parents=True,exist_ok=True);shutil.copyfile(script,source/'step.py')
lease=json.loads(Path(r'C:\ADHD_agent\KB\方法论\活动程序开发\X3云Unity接入_20261117\awm_device_lease.json').read_text(encoding='utf-8-sig'))['devices']['5a6cd7d3'];assert lease['state']=='in_use' and 'la_device_presentation' in lease['current_owner']
assert datetime.fromisoformat(lease['expected_return'])>datetime.now().astimezone(),'Device reservation expired; inspect ownership and renew before submitting any device job'
awm=r'C:\Users\linkang\AppData\Local\awm\bin\awm.exe';devices=json.loads(subprocess.check_output([awm,'devices','--json'],text=True,encoding='utf-8'));device=next(d for d in devices if d['serial']=='5a6cd7d3');assert device['status'] in ('ready','asleep') and not device.get('job')
output_tag='la_step_'+uuid.uuid4().hex[:12]
argv=[awm,'run','--json','--no-git','--dir',str(source),'--workspace','gamelab-la-original-resume-20261117','--device','serial:5a6cd7d3','--device-keep-apps','--detach','--timeout','3m','--output','out/'+output_tag+'/**','--','python3','step.py','--wait',str(args.wait),'--output-tag',output_tag]
if args.launch:argv+=['--launch']
if args.tap:argv+=['--tap',*map(str,args.tap)]
if args.swipe:argv+=['--swipe',*map(str,args.swipe)]
r=subprocess.run(argv,capture_output=True,text=True,encoding='utf-8');print(r.stdout);print(r.stderr)
for line in r.stdout.splitlines():
    event=json.loads(line)
    if event.get('event')=='start':
        record={**event,'source':str(source),'args':vars(args),'output_tag':output_tag}
        (cache/(event['job']+'_submission.json')).write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps({'event':'local_artifact_contract','job':event['job'],'output_tag':output_tag}))
raise SystemExit(r.returncode)
