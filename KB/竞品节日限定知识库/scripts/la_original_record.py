"""Bounded AWM display recording of a freshly reviewed original LA preview."""
import argparse,json,re,subprocess,time
from datetime import datetime
from pathlib import Path
ap=argparse.ArgumentParser(__doc__);ap.add_argument('--skin',choices=['1001','1002','1003','1005','1013','1014','1015','1016','1017','1018','1019','1020','1021','2004','2005','2006','2007','2008','2009']+[str(i) for i in range(3010,3021)]+['4002','4003','4004']+[str(i) for i in range(5005,5011)]+[str(i) for i in range(5024,5030)],required=True);ap.add_argument('--screen',type=Path,required=True);ap.add_argument('--seconds',type=int,default=20);ap.add_argument('--take',default='');a=ap.parse_args()
assert re.fullmatch('[a-z0-9_-]{0,24}',a.take)
prefix=a.skin+('_'+a.take if a.take else '')
assert 12<=a.seconds<=25 and a.screen.is_file() and time.time()-a.screen.stat().st_mtime<120
lease=json.loads(Path(r'C:\ADHD_agent\KB\方法论\活动程序开发\X3云Unity接入_20261117\awm_device_lease.json').read_text(encoding='utf-8-sig'))['devices']['5a6cd7d3']
assert lease['state']=='in_use' and lease['current_owner']=='夜班Codex01a1ef08 / la_device_presentation 原LA续取证'
assert datetime.fromisoformat(lease['expected_return'])>datetime.now().astimezone()
awm=r'C:\Users\linkang\AppData\Local\awm\bin\awm.exe'
def call(*args):return subprocess.check_output([awm,*args],text=True,encoding='utf-8',timeout=60).strip()
device=next(d for d in json.loads(call('devices','--json')) if d['serial']=='5a6cd7d3');assert device['status']=='ready' and not device.get('job')
base=Path(r'D:\gamelab_cache\la_device_presentation_20261117\original_continue');raw=base/(prefix+'_original_20261119.mp4');web=base/(prefix+'_original_20261119_web.mp4')
assert not raw.exists() and not web.exists()
recording=call('device','record','start','5a6cd7d3');assert re.fullmatch('[a-f0-9]{24}',recording),recording
print(json.dumps({'recording_started':recording,'seconds':a.seconds}),flush=True)
try:time.sleep(a.seconds)
finally:call('device','record','stop','5a6cd7d3')
call('device','record','get','5a6cd7d3',recording,'--to',str(raw))
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-i',str(raw),'-an','-c:v','libx264','-threads','2','-preset','fast','-crf','25','-pix_fmt','yuv420p','-movflags','+faststart',str(web)],check=True)
for second in [2,12]:
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-ss',str(second),'-i',str(web),'-frames:v','1',str(base/(prefix+'_review_'+str(second)+'s.png'))],check=True)
contact=base/(prefix+'_review_contact.png')
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-i',str(web),'-vf','fps=1/2,scale=172:-1,tile=5x2:padding=4:margin=4','-frames:v','1',str(contact)],check=True)
evidence={'recording_id':recording,'skin':a.skin,'take':a.take,'raw':str(raw),'web':str(web),'pre_record_screen':str(a.screen),'review_contact':str(contact),'no_game_input_during_recording':True,'review_required':True}
(base/(prefix+'_recording.json')).write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(evidence,ensure_ascii=False))
