"""Collect own new jobs to physical D with fresh status/input verification."""
import argparse,json,subprocess,os
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--job',required=True);ap.add_argument('--input',type=Path,required=True);ap.add_argument('--kind',choices=['source','native','encode'],required=True);a=ap.parse_args();D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120');assert a.input.resolve().is_relative_to(D.resolve());awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe')
def call(args):return subprocess.check_output([awm,*args],encoding='utf-8',env=dict(os.environ,TEMP='D:/gamelab_cache/_awm/_temp',TMP='D:/gamelab_cache/_awm/_temp'))
st=json.loads(call(['status',a.job,'--json']));vf=json.loads(call(['verify',a.job,'--dir',str(a.input),'--no-git','--json']));assert st['state']=='passed' and vf['matches'];out=D/{'source':'下载作业','native':'原生作业','encode':'导出作业'}[a.kind]/a.job;out.mkdir(parents=True,exist_ok=True)
for name,data in [('job_status.json',st),('source_verify.json',vf)]: (out/name).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
(out/'job.log').write_text(call(['logs',a.job]),encoding='utf-8');p=subprocess.run([awm,'fetch',a.job,'--to',str(out)],capture_output=True,encoding='utf-8',errors='replace');(out/'fetch_stdout.log').write_text(p.stdout,encoding='utf-8');(out/'fetch_stderr.log').write_text(p.stderr,encoding='utf-8');assert p.returncode==0,p.stderr;print(json.dumps(dict(job=a.job,out=str(out/'out')),ensure_ascii=False))
