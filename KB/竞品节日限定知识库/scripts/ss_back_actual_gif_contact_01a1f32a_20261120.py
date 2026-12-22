"""Compact actual decoded-cover contact from any collected own encoder jobs."""
import argparse,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ap=argparse.ArgumentParser();ap.add_argument('--jobs',nargs='+',required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');assert a.out.resolve().is_relative_to(E.resolve()) and not a.out.exists();rows=[]
for job in a.jobs:
 folder=E/'导出作业'/job/'out';d=json.loads((folder/'manifest.json').read_text(encoding='utf-8'));rows.extend((folder,r) for r in d['records'])
assert rows;sheet=Image.new('RGB',(1000,len(rows)*235),'#eeeeee');draw=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
for i,(folder,r) in enumerate(rows):
 draw.text((5,i*235+3),r['id']+' '+r['name']+' 实际GIF四时点',font=font,fill='black')
 with Image.open(folder/r['cover']['path']) as gif:
  for col,n in enumerate([0,gif.n_frames//3,2*gif.n_frames//3,gif.n_frames-1]):
   gif.seek(n);im=gif.convert('RGB');im.thumbnail((235,205));sheet.paste(im,(col*250+(250-im.width)//2,i*235+27))
a.out.parent.mkdir(parents=True,exist_ok=True);sheet.save(a.out);print(a.out)
