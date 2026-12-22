"""Render first/middle review contacts with the original names' script-appropriate fonts."""
import argparse,json
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFont
from gallery_external_media import sha
ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);a=ap.parse_args();e=a.evidence_dir
packet=json.loads((e/'attachment.json').read_text(encoding='utf-8-sig'));out=e/'contacts';out.mkdir(exist_ok=True)
def font_for(name):
 file='malgun.ttf' if any('\uac00'<=c<='\ud7af' for c in name) else 'NotoSansArabic-Regular.ttf' if any('\u0600'<=c<='\u06ff' for c in name) else 'LeelawUI.ttf' if any('\u0e00'<=c<='\u0e7f' for c in name) else 'msyh.ttc'
 p=Path('C:/Windows/Fonts')/file;assert p.is_file(),p;return p,ImageFont.truetype(str(p),15)
receipts=[]
for role in sorted({r['role'] for r in packet['actions']}):
 rows=[r for r in packet['actions'] if r['role']==role];sheet=Image.new('RGB',(1440,280*((len(rows)+3)//4)),(239,242,235));draw=ImageDraw.Draw(sheet);labels=[]
 for n,r in enumerate(rows):
  assert sha(r['cover']['path'])==r['cover']['sha256'];x=n%4*360;y=n//4*280
  with Image.open(r['cover']['path']) as im:
   frames=[0,im.n_frames//2]
   for j,f in enumerate(frames):
    im.seek(f);pic=ImageOps.contain(im.convert('RGBA'),(170,210));sheet.paste(pic,(x+j*180+(170-pic.width)//2,y+10),pic)
  fp,font=font_for(r['name']);draw.text((x+5,y+226),r['key'].rsplit('-',1)[-1]+' '+r['name'][:18],font=font,fill=(20,40,35))
  if r['quality_warning']:draw.text((x+5,y+251),r['quality_warning'],font=font_for('中文')[1],fill=(145,75,15))
  labels.append({'key':r['key'],'name':r['name'],'cover_sha256':r['cover']['sha256'],'frames':frames,'font':str(fp),'font_sha256':sha(fp)})
 p=out/(role+'_首中帧.png');sheet.save(p);receipts.append({'role':role,'path':str(p),'sha256':sha(p),'labels':labels})
(out/'manifest.json').write_text(json.dumps({'result':'PASS','source_attachment_sha256':sha(e/'attachment.json'),'source_media_modified':False,'contacts':receipts},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':'PASS','contacts':[r['path'] for r in receipts],'source_media_modified':False},ensure_ascii=False))
