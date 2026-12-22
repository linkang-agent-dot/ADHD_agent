"""Release only this session's local reservation for its cancelled never-assigned job."""
import argparse,json,subprocess,sys
from pathlib import Path
from datetime import datetime
S=Path(__file__).resolve().parent;D=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');OWNER='主城Codex01a1f32a / SS后半原资源'
ap=argparse.ArgumentParser();ap.add_argument('--job',required=True);ap.add_argument('--serial',required=True);a=ap.parse_args();read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));query=lambda args:json.loads(subprocess.check_output([AWM,*args],encoding='utf-8'))
own=[v for k,v in read(D/'作业.json')['jobs'].items() if k.startswith('own_') and v['native_job']==a.job];assert own
j=query(['status',a.job,'--json']);assert j['state']=='cancelled' and not j.get('started') and not j.get('assigned') and not j.get('device') and j['deviceRequest']['labels']==['serial:'+a.serial]
vf=query(['verify',a.job,'--dir',own[0]['native_input'],'--no-git','--json']);assert vf['matches']
book=read(Path('C:/ADHD_agent/KB/方法论/活动程序开发/X3云Unity接入_20261117/awm_device_lease.json'));local=book['devices'][a.serial]
if local['current_owner']!=OWNER:print(json.dumps({'local_reservation_untouched':True,'observed_owner':local['current_owner'],'own_job_never_assigned':True},ensure_ascii=False));raise SystemExit()
device=next(d for d in query(['devices','--json']) if d['serial']==a.serial);assert device.get('job')!=a.job
p=D/'设备回执'/(a.job+'_'+datetime.now().strftime('%H%M%S')+'_未分配取消.json');assert not p.exists();p.write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'job':j,'verify':vf,'serial':a.serial,'scope':'Only own local reservation; job never assigned/started and installed no own tool. Do not uninstall or claim package absent while another job may be using it. Backend other jobs untouched.','uninstall':None,'own_job_installed_tool':False,'other_backend_job_untouched':device.get('job'),'local_owner_before':OWNER},ensure_ascii=False,indent=2),encoding='utf-8')
helper=S/'la_device_original_lease.py';s=helper.read_text(encoding='utf-8');old="assert ended['state'] in ['passed','failed','cancelled','error','lost'] and ended['device']['serial']==serial";assert s.count(old)==1
new="""assert ended['state'] in ['passed','failed','cancelled','error','lost']
    if ended.get('device'):assert ended['device']['serial']==serial
    else:assert ended['state']=='cancelled' and not ended.get('started') and not ended.get('assigned') and ended['deviceRequest']['labels']==['serial:'+serial]"""
s=s.replace(old,new);sys.argv=[str(helper),'--release','--serial',a.serial,'--owner',OWNER,'--request','Own never-assigned queue cancelled; release only our local reservation, other backend job untouched','--receipt',str(p),'--ended-job',a.job];exec(compile(s,str(helper),'exec'))
