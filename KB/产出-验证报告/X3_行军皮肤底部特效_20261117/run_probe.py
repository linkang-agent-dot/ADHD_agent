"""Prepared only. Requires a new explicit owner handoff and an already-open real preview."""
from pathlib import Path
import json,sys,datetime
sys.stdout.reconfigure(encoding='utf-8');r=Path(__file__).parent
lease_path=r/'unity-lease.json';assert lease_path.is_file(),'No new registered lease; do not access shared Unity'
lease=json.loads(lease_path.read_text(encoding='utf-8'));assert lease.get('granted')is True and lease.get('session')=='01a1e214-594f-78f0-896f-df9e2101104b';assert Path(lease['handoff_evidence']).is_file()
owner=Path('C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/海妖拼图_20261030/共享Unity_20261102.json');state=json.loads(owner.read_text(encoding='utf-8-sig'));assert state['current_owner']=='codex-01a1e214','Not this window owner'
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools');from unity_bridge import Bridge
b=Bridge(port=6401,timeout=25)
try:
 result=b.send({'type':'execute_code','params':{'action':'execute','safety_checks':False,'code':(r/'skin-bottom-probe.cs.txt').read_text(encoding='utf-8')}});assert result.get('result',{}).get('success'),result
 out=r/('runtime-probe-'+datetime.datetime.now().strftime('%H%M%S')+'.json');out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(out)
finally:b.close()
