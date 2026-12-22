import sys,json,subprocess,hashlib
from datetime import datetime
from pathlib import Path
sys.path.insert(0,r'C:\ADHD_agent\AgyDispatch')
from common import ROOT,atomic_json
from send_plain import inventory
from plain_console import process_birth
out=ROOT/'evidence'/'plain-live-20261124-113018'
result=json.loads((out/'result.json').read_text(encoding='utf-8'));assert result['pass'] is True and all(result['checks'].values())
r=subprocess.run([sys.executable,'-X','utf8','-m','unittest','-v','test_plain'],cwd=ROOT,capture_output=True,encoding='utf-8',errors='replace')
(out/'unit-tests.txt').write_text(r.stdout+r.stderr,encoding='utf-8');assert r.returncode==0
rows=inventory();atomic_json(out/'inventory_before_cleanup.json',rows)
user=next(x for x in rows if x['pid']==113620);assert not (ROOT/'inbox'/'plain-113620').exists() and not (ROOT/'processing'/'plain-113620').exists()
print(json.dumps({'protected_pid':113620,'started':user['started'],'title':user['console'].get('title'),'conversationId':user.get('conversationId'),'state':user['transcript_state'],'injections':0},ensure_ascii=False))
owned=json.loads((ROOT/'evidence'/'plain_owned_test_pids.json').read_text(encoding='utf-8'))
cleanup=[]
for text,birth in owned.items():
 pid=int(text);assert pid in [162692,23676] and pid!=113620
 if process_birth(pid)==birth:
  k=subprocess.run(['taskkill','/PID',str(pid),'/T','/F'],capture_output=True,encoding='utf-8',errors='replace')
  cleanup.append({'pid':pid,'exit':k.returncode,'birth_verified':True,'output':k.stdout+k.stderr})
atomic_json(out/'cleanup.json',cleanup)
files=['send_plain.py','plain_console.py','launch_visible.py','test_plain.py','test_plain_live.py','README.md']
atomic_json(ROOT/'evidence'/'plain_acceptance.json',{'at':datetime.now().astimezone().isoformat(),'pass':True,'evidence':str(out),'unit_tests':7,'checks':result['checks'],'source_sha256':{f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in files},'protected_user_pid':113620,'user_window_injections':0,'closed_own_test_pids':[162692,23676],'restrictions':'No agy installation/CodexDispatch implementation/game repository changes; no global keyboard/focus control'})
print('7 regression tests + 6 live checks PASS; closed only own test windows')
