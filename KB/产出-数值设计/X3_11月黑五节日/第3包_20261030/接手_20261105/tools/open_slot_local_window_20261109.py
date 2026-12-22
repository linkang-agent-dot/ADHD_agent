"""Open only the new slot host/BP/cumulative shells on the owned local 3080."""
from pathlib import Path
import json,sys,psutil,datetime
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';M=Path('C:/x3-project')
found=[]
for p in psutil.process_iter(['name','exe','cmdline']):
 try:
  x=p.info
  if x['name'].startswith('GameServer') and x['exe'] and Path(x['exe']).is_relative_to(M/'server'):
   cmd=x['cmdline'];assert '-sid' in cmd and cmd[cmd.index('-sid')+1]=='3080';found.append(p.pid)
 except (psutil.NoSuchProcess,psutil.AccessDenied):pass
assert len(found)==1,found
owner=R.parents[1]/'海妖拼图_20261030/共享Unity_20261102.json'
assert json.loads(owner.read_text(encoding='utf-8-sig'))['current_owner']=='01a1a97c-b721-7f83-8299-f789594ce6f4'
start=int(datetime.datetime.now(datetime.timezone.utc).replace(hour=0,minute=0,second=0,microsecond=0).timestamp());end=start+7*86400
commands=[f'!gm DeployServerActivity {cfg} {start} {end}' for cfg in [103791,103794,103795]]
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools');from x3_gm import send_cmds
out=send_cmds(commands,wait=10,port=26080)
(D/'本地活动开窗_GM回执.txt').write_text(out,encoding='utf-8')
(D/'本地活动开窗.json').write_text(json.dumps({'cfg_ids':[103791,103794,103795],'start':start,'end':end,'sid':3080,'game_pid':found[0],'server_clock_changed':False,'requires_client_instance_readback':True,'commands':commands},ensure_ascii=False,indent=2),encoding='utf-8')
print(out[-2500:])
