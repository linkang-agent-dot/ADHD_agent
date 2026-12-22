import json,subprocess
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parent.parent; A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316'; E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
f=A/'批量原生作业.json'; reg=read(f); jobs=reg['jobs']; awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe')
if jobs['003']['native_job']!='20261120-010240-8340e5':
 jobs['003'].setdefault('prior_attempts',[]).append({'job':jobs['003']['native_job'],'reason':'owned APK installation prompt timeout; no source capture'})
 jobs['003']['native_job']='20261120-010240-8340e5'
for g,j,i in [('002','20261120-010724-4a1c26','ss_bulk_encode_002_0910'),('003','20261120-011650-47e78e','ss_bulk_encode_003_0915_py39'),('004','20261120-010727-d30231','ss_bulk_encode_004_0910'),('005','20261120-010730-fd929c','ss_bulk_encode_005_0910')]: jobs[g].update(encode_job=j,encode_input=i)
f.write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8')
for g in ['003','006','007','008','009']:
 j=jobs[g]['native_job']; s=read(Path('NUL')) if False else json.loads(subprocess.check_output([awm,'status',j,'--json'],encoding='utf-8'));print(g,j,s['state'],s.get('exitCode'))
 if jobs[g].get('encode_job'):
  s=json.loads(subprocess.check_output([awm,'status',jobs[g]['encode_job'],'--json'],encoding='utf-8'));print('encode',g,s['state'])
dest=E/'审图分段_0928';dest.mkdir(exist_ok=True)
for g in ['002','004','005']:
 O=E/'导出作业'/jobs[g]['encode_job']/'out'; m=read(O/'manifest.json');print(g,'candidates',[r['id'] for r in m['records']],'blocked',m['blocked'])
 for stem in ['native_contact','cover_decoded_contact']:
  with Image.open(O/(stem+'.png')) as im:
   n=len(m['records']); rh=im.height/n
   for start in range(0,n,3):
    p=dest/(g+'_'+stem+'_'+str(start)+'.png');im.crop((0,round(start*rh),im.width,round(min(n,start+3)*rh))).save(p)
   print(g,stem,im.size)
