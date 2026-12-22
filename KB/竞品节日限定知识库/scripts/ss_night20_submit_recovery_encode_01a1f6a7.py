"""Decode only frozen recovered native artifacts on Windows; no Mac storage consumption."""
import json,os,re,shutil,subprocess
from pathlib import Path
E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');D=E/'导出输入/ss_recovered_native9';AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));record=E/'recovery_encode_job.json';assert not record.exists()
shutil.copyfile(E/'rescue_sender/observed_job.log',D/'cleanup_probe.log')
for key in ['001','002']:shutil.copyfile(E/'设备回执'/f'{key}_远端磁盘后独立核包.json',D/f'cleanup_{key}.json')
parts=read(D/'part_index.json');argv=[AWM,'run','--dir',str(D),'--no-git','--worker','pc-2010092','--workspace','ss-night20-01a1f6a7-recovered9-encode','--output','out/**','--timeout','30m','--detach']
for part in parts:argv+=['--input',part['job']+':parts/'+part['id']]
argv+=['--','python','bootstrap.py'];env=dict(os.environ,TEMP=str(E/'awm_temp'),TMP=str(E/'awm_temp'));p=subprocess.run(argv,capture_output=True,encoding='utf-8',errors='replace',env=env);(E/'recovery_encode_submit.log').write_text(p.stdout+'\n'+p.stderr,encoding='utf-8');assert p.returncode==0,p.stdout+p.stderr
ids=re.findall(r'\b\d{8}-\d{6}-[0-9a-f]{6}\b',p.stdout+'\n'+p.stderr);assert ids;data={'job':ids[-1],'input':str(D),'ids':[p['id'] for p in parts],'ready':False};record.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(data,ensure_ascii=False))
