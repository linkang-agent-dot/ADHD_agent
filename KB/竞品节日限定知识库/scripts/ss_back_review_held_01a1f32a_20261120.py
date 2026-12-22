"""Actual decoded GIF contact for held candidates, no media mutation."""
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageSequence
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');sets=[('29201516','20261120-012536-892674'),('29200992','20261120-012536-892674'),('29201265','20261120-022756-648c26')];out=Image.new('RGB',(1000,len(sets)*260),'#f3f4f5');draw=ImageDraw.Draw(out);records=[]
for row,(sid,job) in enumerate(sets):
 p=E/'导出作业'/job/'out';assert (p/'manifest.json').is_file();m=json.loads((p/'manifest.json').read_text(encoding='utf-8'));r=next(r for r in m['records'] if r['id']==sid);file=p/r['cover']['path'];assert file.is_file();draw.text((4,row*260+3),sid+' | actual GIF four times',fill='black')
 with Image.open(file) as gif:
  frames=[f.convert('RGB').copy() for f in ImageSequence.Iterator(gif)]
  for col,i in enumerate([0,len(frames)//3,2*len(frames)//3,len(frames)-1]):
   im=frames[i].copy();im.thumbnail((240,230));out.paste(im,(col*250+(250-im.width)//2,row*260+25))
 records.append({'id':sid,'name':r['name'],'job':job,'GIF':str(file),'bytes':r['cover']['bytes']})
p=E/'自验接触表/候补1516_0992_1265_1144.png';p.parent.mkdir(exist_ok=True);out.save(p);print(json.dumps({'contact':str(p),'records':records},ensure_ascii=False))
