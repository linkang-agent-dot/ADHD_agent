"""Small current SS coordination/device inventory; no mutations."""
import json,subprocess
from pathlib import Path
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe');A=Path('C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119');E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');ours={r['id'] for r in read(A/'SS_后半_01a1f32a/范围与进度.json')['records']}
devices=json.loads(subprocess.check_output([awm,'devices','--json'],encoding='utf-8'));leases=read(Path('C:/ADHD_agent/KB/方法论/活动程序开发/X3云Unity接入_20261117/awm_device_lease.json'))['devices']
print(json.dumps({'idle_registered_devices':[{'serial':d['serial'],'model':d['model'],'status':d['status'],'lease':leases[d['serial']]['state'],'owner':leases[d['serial']].get('current_owner')} for d in devices if d['serial'] in leases and not d.get('job') and d['status'] in ('ready','asleep')]},ensure_ascii=False))
for k,v in read(A/'SS_01a1f316/批量原生作业.json')['jobs'].items():
 if int(k)<6:continue
 status=json.loads(subprocess.check_output([awm,'status',v['native_job'],'--json'],encoding='utf-8'));ids=[r['id'] for r in read(E/'原生输入'/v['native_input']/'batch.json')['runs']];print(json.dumps({'batch':k,'state':status['state'],'job':v['native_job'],'ids':ids,'own_ids':[sid for sid in ids if sid in ours],'encode':v.get('encode_job')},ensure_ascii=False))
