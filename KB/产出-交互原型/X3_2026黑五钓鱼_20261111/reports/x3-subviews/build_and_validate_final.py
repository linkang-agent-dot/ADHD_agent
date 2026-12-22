from pathlib import Path
import subprocess,sys,hashlib,json
R=Path(__file__).parent;P=R.parents[1]
commands=[('build',[sys.executable,'-X','utf8',str(P/'revision-v2/build_v2.py'),'--only-delivery']),('validation',[sys.executable,'-X','utf8',str(R/'run_final_validation.py')]),('comparisons',[sys.executable,'-X','utf8',str(R/'make_comparisons.py')]),('record',[sys.executable,'-X','utf8',str(R/'record_clean.py')]),('video-review',[sys.executable,'-X','utf8',str(R/'review_final_video.py')])];runs=[]
for name,cmd in commands:
 p=subprocess.run(cmd,capture_output=True,text=True,encoding='utf-8');log=R/(name+'-final.log');log.write_text(p.stdout+'\n'+p.stderr,encoding='utf-8');runs.append({'step':name,'exit_code':p.returncode,'log':str(log)});print(name,p.returncode,p.stdout[-450:],p.stderr[-1800:],flush=True)
 if p.returncode:raise SystemExit(p.returncode)
(R/'final-run.json').write_text(json.dumps({'runs':runs,'html_sha256':hashlib.sha256((P/'index.html').read_bytes()).hexdigest()},ensure_ascii=False,indent=2),encoding='utf-8')
