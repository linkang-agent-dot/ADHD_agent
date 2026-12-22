import subprocess as sp,base64,json
from pathlib import Path
w=r'C:\x3p-wt-4078-a2-runtime-1124'
def git(*a,data=None):return sp.run(['git','-C',w,*a],input=data,stdout=sp.PIPE,stderr=sp.PIPE).stdout
ref='origin/dev_festival:'
rows=[r.split('\t') for r in git('show',ref+'gdconfig/tsv/Hero__HeroSkin.tsv').decode().splitlines()]
imgs={}
for r in rows:
 if r[0] not in ['101710','101404','103005','103407','103901']:continue
 print(r[0],r[2],r[5],r[9])
 for i,p in [(5,'Character Portraits'),(9,'HeroCard')]:
  b=git('show',ref+'client/Assets/Res/UI/Spirits/Role/'+p+'/'+r[i][3:]+'.png')
  if b.startswith(b'version'): b=git('lfs','smudge',data=b)
  if b.startswith(b'\x89PNG'):imgs[r[0]+str(i)]='data:image/png;base64,'+base64.b64encode(b).decode()
  print(i,len(b))
Path('投放图素材.json').write_text(json.dumps(imgs))
