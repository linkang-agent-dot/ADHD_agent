import sys,time,json,subprocess
from pathlib import Path
sys.path.insert(0,'C:/x3-project/.agents/skills/DebugUtils/scripts')
from client import http_post
case=Path(__file__).parent
stable=0;rows=[]
for i in range(50):
 d={}
 for member in ['isCompiling','isUpdating','isPlaying']:
  try:r=http_post('http://127.0.0.1:21891/invoke',{'type':'UnityEditor.EditorApplication','member':member,'kind':'get'},timeout=5)
  except (OSError,ValueError):r={'ok':False}
  d[member]=r.get('result') if r.get('ok') else 'unavailable'
 rows.append(d)
 if d['isCompiling'] is False and d['isUpdating'] is False:stable+=1
 else:stable=0
 if stable>=3:break
 time.sleep(3)
else:raise RuntimeError('Native compile/update not ready')
(case/'build-v6/editor-state.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
log=Path('C:/Users/linkang/AppData/Local/Unity/Editor/Editor.log').read_bytes()
(case/'build-v6/editor-tail.log').write_bytes(log[-180000:])
print('Native ready',d,flush=True)
if d['isPlaying'] is False:
 r=subprocess.run([sys.executable,'-X','utf8','E:/X3FishingReopen_20261113_100206/qa_boot.py','resume'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 (case/'build-v6/qa-resume.log').write_bytes(r.stdout)
 print(r.stdout.decode('utf-8',errors='replace')[-2000:],flush=True);assert r.returncode==0
