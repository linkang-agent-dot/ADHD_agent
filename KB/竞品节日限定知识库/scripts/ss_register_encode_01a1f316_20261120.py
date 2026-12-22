import argparse,json
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
ap=argparse.ArgumentParser();ap.add_argument('--group',required=True);ap.add_argument('--job',required=True);ap.add_argument('--input',required=True);a=ap.parse_args();p=A/'批量原生作业.json';r=read(p);t=r['jobs'][a.group];assert read(E/'导出输入'/a.input/'source_job.json')['job']==t['native_job'];assert read(E/'导出作业'/a.job/'job_status.json')['state']=='passed' and read(E/'导出作业'/a.job/'source_verify.json')['matches']
if t.get('encode_job') and t['encode_job']!=a.job:t.setdefault('prior_encode_attempts',[]).append({'job':t['encode_job'],'input':t['encode_input']})
t.update(encode_job=a.job,encode_input=a.input);p.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'group':a.group,'job':a.job}))
