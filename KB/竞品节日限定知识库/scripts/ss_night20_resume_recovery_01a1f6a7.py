"""Resume only unrecovered complete original roots after observed external space recovery."""
import json,os,re,subprocess,time
from pathlib import Path
E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');p=E/'recovered_parts.json';read=lambda x:json.loads(x.read_text(encoding='utf-8-sig'));reg=read(p)
def run(a,**kw):return subprocess.run(a,capture_output=True,encoding='utf-8',errors='replace',check=True,**kw)
def save():p.write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8')
env=dict(os.environ,TEMP=str(E/'awm_temp'),TMP=str(E/'awm_temp'))
for sid,batch in [('29200689','002'),('29200858','001'),('29200824','001'),('29200875','002'),('29200209','002'),('29200210','002')]:
 prior=reg['parts'].get(sid)
 if prior:
  s=json.loads(run([AWM,'status',prior['job'],'--json']).stdout)
  if s['state']=='passed' and s.get('hasOutputs'):continue
  assert s['state'] not in ['running','queued']
 workers=json.loads(run([AWM,'workers','--json']).stdout);free=next(w['freeDisk'] for w in workers if w['name']=='mac13');assert free>1*2**30,('Stop recovery below1GiB; do not fill shared worker',free)
 r=run([AWM,'run','--dir',str(E/'rescue_pack_parts'),'--no-git','--worker','mac13','--workspace','ss-night20-01a1f6a7-pack-r2-'+sid,'--output','out/**','--timeout','5m','--detach','--','python3','pack.py','--batch',batch,'--id',sid],env=env);ids=re.findall(r'\b\d{8}-\d{6}-[0-9a-f]{6}\b',r.stdout+'\n'+r.stderr);assert ids
 entry=reg['parts'][sid]={'job':ids[-1],'batch':batch,'kind':'raw','input':str(E/'rescue_pack_parts'),'prior_attempts':([prior] if prior else [])};save();print('RECOVERY_RETRY',sid,entry['job'],flush=True);start=time.monotonic()
 while True:
  s=json.loads(run([AWM,'status',entry['job'],'--json']).stdout)
  if s['state'] not in ['running','queued']:break
  assert time.monotonic()-start<900;time.sleep(5)
 entry['status']=s;save();assert s['state']=='passed' and s.get('hasOutputs'),s;print('RECOVERED',sid,entry['job'],flush=True)
