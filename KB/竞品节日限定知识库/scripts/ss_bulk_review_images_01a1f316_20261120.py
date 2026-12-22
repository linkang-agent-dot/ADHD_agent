"""Split actual native/GIF contacts into readable rows, omitting uncaptured blank slots."""
import argparse,json
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
ap=argparse.ArgumentParser();ap.add_argument('--group',required=True);a=ap.parse_args();task=read(A/'批量原生作业.json')['jobs'][a.group];O=E/'导出作业'/task['encode_job']/'out';m=read(O/'manifest.json');runs=read(E/'导出输入'/task['encode_input']/'batch.json')['runs'];slots={r['id']:i for i,r in enumerate(runs)};D=E/'审图分段'/a.group;D.mkdir(parents=True,exist_ok=True)
for stem,h in [('native_contact',225),('cover_decoded_contact',270)]:
 with Image.open(O/(stem+'.png')) as im:
  assert im.height==len(runs)*h
  rows=[im.crop((0,slots[r['id']]*h,im.width,(slots[r['id']]+1)*h)) for r in m['records']]
  for n in range(0,len(rows),3):
   sub=rows[n:n+3];out=Image.new('RGB',(im.width,h*len(sub)),'white')
   for i,row in enumerate(sub):out.paste(row,(0,i*h))
   out.save(D/(stem+'_'+str(n)+'.png'))
print(json.dumps({'group':a.group,'ids':[r['id'] for r in m['records']],'blocked':[{'id':r['id'],'error':r.get('error','')[:200]} for r in m['blocked']],'dir':str(D)},ensure_ascii=False))
