"""Sequential bounded raw-archive recovery; stop on low space, no original file cleanup."""
import json,re,subprocess,time,os
from datetime import datetime
from pathlib import Path
E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));registry=E/'recovered_parts.json'
reg=read(registry) if registry.exists() else {'parts':{'29200422':{'job':'20261120-045310-4cd4c8','batch':'002','kind':'raw','input':str(E/'rescue_pack_parts')},'29200859':{'job':'20261120-045603-5dbfc0','batch':'001','kind':'xz','input':str(E/'rescue_pack_xz_r2')}}}
source={'001':['29200821','29200822','29200823','29200824','29200858'],'002':['29200875','29200879','29200689','29200420','29200421','29200209','29200210','29201159']}
# Smallest-first gets the first complete review cohort out before reserving more space.
order=['29200879','29201159','29200822','29200821','29200421','29200420','29200823','29200689','29200858','29200824','29200875','29200209','29200210']
def command(args,**kw):return subprocess.run(args,capture_output=True,encoding='utf-8',errors='replace',check=True,**kw)
def save():registry.write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8')
save();env=dict(os.environ);temp=E/'awm_temp';temp.mkdir(exist_ok=True);env.update(TEMP=str(temp),TMP=str(temp))
for sid in order:
 batch=next(k for k,v in source.items() if sid in v);entry=reg['parts'].get(sid)
 if not entry:
  result=command([AWM,'run','--dir',str(E/'rescue_pack_parts'),'--no-git','--worker','mac13','--workspace','ss-night20-01a1f6a7-pack'+sid,'--output','out/**','--timeout','5m','--detach','--','python3','pack.py','--batch',batch,'--id',sid],env=env);ids=re.findall(r'\b\d{8}-\d{6}-[0-9a-f]{6}\b',result.stdout+'\n'+result.stderr);assert ids
  entry=reg['parts'][sid]={'job':ids[-1],'batch':batch,'kind':'raw','input':str(E/'rescue_pack_parts'),'at':datetime.now().astimezone().isoformat()};save();print('PART_SUBMITTED',sid,entry['job'],flush=True)
 start=time.monotonic()
 while True:
  state=json.loads(command([AWM,'status',entry['job'],'--json']).stdout)
  if state['state'] not in ['queued','running']:break
  assert time.monotonic()-start<900,'Only own recovery queue may wait at most15m';time.sleep(5)
 entry['status']=state;save()
 if state['state']!='passed' or not state.get('hasOutputs'):
  print('RECOVERY_STOPPED',sid,json.dumps(state,ensure_ascii=False),flush=True);break
 print('PART_PASSED',sid,entry['job'],flush=True)
