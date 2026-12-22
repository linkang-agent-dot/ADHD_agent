"""Readable original-cover three-timepoint sheets for character IDs outside the global dark screen. No render or automatic verdict."""
import sys,json,math
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
from PIL import Image,ImageDraw,ImageFont,ImageSequence
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120/其他182原封面抽看');E.mkdir(exist_ok=True)
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));rows=[r for r in read(A/'LW角色发黑_修复清单_20261120.json')['records'] if r['attached_character_shaders'] and not r['repair_candidate']];assert len(rows)==182
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16);index=[]
for start in range(0,len(rows),20):
 group=rows[start:start+20];sheet=Image.new('RGB',(1920,math.ceil(len(group)/4)*240),'#25282e');draw=ImageDraw.Draw(sheet)
 for j,row in enumerate(group):
  x=(j%4)*480;y=(j//4)*240;draw.text((x+4,y+2),row['id']+' '+row['name'][:30],font=font,fill='white')
  with Image.open(row['old_cover']['path']) as gif:
   frames=[];time=0
   for frame in ImageSequence.Iterator(gif):frames.append((time,frame.convert('RGB').copy()));time+=frame.info.get('duration',83)
   for k,t in enumerate([time/6,time/2,time*5/6]):
    f=next(f for at,f in reversed(frames) if at<=t).copy();f.thumbnail((156,205));sheet.paste(f,(x+k*160+(160-f.width)//2,y+28+(205-f.height)//2))
  index.append({'id':row['id'],'sheet':start//20+1,'cell':j,'old_cover':row['old_cover'],'character_shaders':row['attached_character_shaders'],'visual_review':'pending; not excluded or newly confirmed affected'})
 p=E/('原封面抽看_%02d.png'%(start//20+1));sheet.save(p);print(str(p),flush=True)
(E/'index.json').write_text(json.dumps({'records':index,'count':len(index),'scope':'All182 original character-shader covers excluded by global brightness screen; three cover-timepoint thumbnails only, not full-period verdict.'},ensure_ascii=False,indent=2),encoding='utf-8')
