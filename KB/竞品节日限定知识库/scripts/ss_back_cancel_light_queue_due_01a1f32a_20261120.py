"""Apply15min own queue ceiling using aware UTC; never cancel another job."""
import json,subprocess,sys
from datetime import datetime,timezone
from pathlib import Path
a=str(Path.home()/'AppData/Local/awm/bin/awm.exe');jid='20261120-113305-4c46e3';st=json.loads(subprocess.check_output([a,'status',jid,'--json'],encoding='utf-8'));seconds=(datetime.now(timezone.utc)-datetime.fromisoformat(st['submitted'].replace('Z','+00:00'))).total_seconds()
if st['state']!='queued' or seconds<900:print(json.dumps(dict(state=st['state'],queued_elapsed_s=seconds,cancelled=False)));raise SystemExit()
assert not st.get('assigned') and not st.get('started') and not st.get('device');subprocess.run([a,'cancel',jid],check=True);st=json.loads(subprocess.check_output([a,'status',jid,'--json'],encoding='utf-8'));assert st['state']=='cancelled'
if not st.get('assigned') and not st.get('started') and not st.get('device'):
 subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('ss_back_release_unassigned_01a1f32a_20261120.py')),'--job',jid,'--serial','8URDU20430012610'],check=True)
else:print(json.dumps(dict(cancelled=True,assignment_race=True,status=st,action='Need actual device cleanup proof before release; do not claim never-assigned.')))
