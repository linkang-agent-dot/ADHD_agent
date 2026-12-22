"""Collect one passed, matching immutable job without flooding the console with filenames."""
import argparse,json,subprocess
from pathlib import Path
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');ap=argparse.ArgumentParser();ap.add_argument('--job',required=True);ap.add_argument('--input',type=Path,required=True);ap.add_argument('--kind',choices=['source','native','encode'],required=True);a=ap.parse_args();dest=E/{'source':'下载作业','native':'原生作业','encode':'导出作业'}[a.kind]/a.job;dest.mkdir(parents=True,exist_ok=True);awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe')
for argv,name in [(['status',a.job,'--json'],'job_status.json'),(['verify',a.job,'--dir',str(a.input),'--no-git','--json'],'source_verify.json')]:
 r=json.loads(subprocess.check_output([awm,*argv],encoding='utf-8'));(dest/name).write_text(json.dumps(r,indent=2),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));assert read(dest/'job_status.json')['state']=='passed' and read(dest/'source_verify.json')['matches']
(dest/'job.log').write_text(subprocess.check_output([awm,'logs',a.job],encoding='utf-8'),encoding='utf-8')
result=subprocess.run([awm,'fetch',a.job,'--to',str(dest)],capture_output=True,encoding='utf-8',check=True);(dest/'fetch.log').write_text(result.stdout,encoding='utf-8')
print(json.dumps({'job':a.job,'kind':a.kind,'passed':True,'input_matches':True,'out':str(dest/'out')},ensure_ascii=False))
