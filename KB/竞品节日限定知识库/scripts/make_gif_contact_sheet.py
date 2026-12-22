"""First/middle GIF contact sheets with original IDs and script-aware fonts."""
import argparse,json
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFont
ap=argparse.ArgumentParser();ap.add_argument('--attachment',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
actions=json.loads(a.attachment.read_text(encoding='utf-8'))['actions'];unique={r.get('root',r['key']):r for r in actions}
fonts=Path('C:/Windows/Fonts');normal=ImageFont.truetype(str(fonts/'msyh.ttc'),15)
def label_font(name):
 if any('\uac00'<=c<='\ud7af' for c in name):return ImageFont.truetype(str(fonts/'malgun.ttf'),15)
 if any('\u0600'<=c<='\u06ff' for c in name):return ImageFont.truetype(str(fonts/'NotoSansArabic-Regular.ttf'),15)
 if any('\u0e00'<=c<='\u0e7f' for c in name):return ImageFont.truetype(str(fonts/'LeelawUI.ttf'),15)
 return normal
sheet=Image.new('RGB',(1440,280*((len(unique)+3)//4)),(239,242,235));draw=ImageDraw.Draw(sheet);index=[]
for n,row in enumerate(unique.values()):
 x=n%4*360;y=n//4*280
 with Image.open(row['cover']['path']) as im:
  for j,frame in enumerate([0,im.n_frames//2]):
   im.seek(frame);pic=ImageOps.contain(im.convert('RGBA'),(170,210));sheet.paste(pic,(x+j*180+(170-pic.width)//2,y+10),pic)
 name=row['name'];label=row['key'].rsplit('-',1)[-1]+' '+name[:18];draw.text((x+5,y+225),label,font=label_font(name),fill=(20,40,35))
 if row.get('quality_warning'):draw.text((x+5,y+251),row['quality_warning'],font=normal,fill=(145,75,15))
 index.append({'key':row['key'],'name':name,'quality_warning':row.get('quality_warning','')})
a.out.parent.mkdir(parents=True,exist_ok=True);sheet.save(a.out);a.out.with_suffix('.json').write_text(json.dumps({'attachment':str(a.attachment),'records':index},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'PNG':str(a.out),'appearances':len(unique),'original_names_preserved':True},ensure_ascii=False))
