from pathlib import Path
import subprocess,sys,hashlib,json
R=Path(__file__).parent;P=R.parents[1];sha=hashlib.sha256((P/'index.html').read_bytes()).hexdigest();runs=[]
for name in ['verify_x3.py','verify_boundaries.py','check_piggy.py','verify_review_fixes.py','verify_standalone.py']:
 p=subprocess.run([sys.executable,'-X','utf8',str(R/name)],capture_output=True,text=True,encoding='utf-8');log=R/(name+'.log');log.write_text(p.stdout+'\n'+p.stderr,encoding='utf-8');runs.append({'script':name,'exit':p.returncode,'log':str(log)});print(name,p.returncode,p.stdout[-350:],p.stderr[-1800:],flush=True)
 if p.returncode:raise SystemExit(p.returncode)
assert hashlib.sha256((P/'index.html').read_bytes()).hexdigest()==sha
(R/'final-validation.json').write_text(json.dumps({'html_sha256':sha,'runs':runs,'frozen_source':True},ensure_ascii=False,indent=2),encoding='utf-8')
