"""Add equal-crop color closeups before freezing the submitted review packet."""
import hashlib,io,json,zipfile
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;C=R/'美术资产/审查接触表/20261120';P=C/'LW角色发黑_三款_01a1f6a7_1127'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();m=read(P/'manifest.json')
sheet=Image.new('RGB',(1024,1775),'#f2f3f5');d=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',23);small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18)
d.text((12,8),'左旧 / 右V28｜同帧、同裁框近看｜原机位不变，原全图另留',font=font,fill='#171a20');crops=[]
for row,r in enumerate(m['records']):
 f=r['selected_same_frames'][1];i=f['index'];images=[]
 for key in ['old_native_png','new_native_png']:
  with zipfile.ZipFile(r[key]['path']) as z:
   name=next(n for n in z.namelist() if Path(n).name==f['filename']);images.append(Image.open(io.BytesIO(z.read(name))).convert('RGB'))
 boxes=[]
 for im in images:
  bg=im.getpixel((0,0));mask=Image.eval(Image.merge('RGB',tuple(Image.eval(im.getchannel(c),lambda x,b=bg[k]:abs(x-b)) for k,c in enumerate('RGB'))).convert('L'),lambda x:255 if x>10 else 0);box=mask.getbbox();assert box;boxes.append(box)
 box=(max(0,min(b[0] for b in boxes)-12),max(0,min(b[1] for b in boxes)-12),min(768,max(b[2] for b in boxes)+12),min(768,max(b[3] for b in boxes)+12));y=65+row*565
 d.text((12,y),r['id']+' '+r['name']+'｜f'+str(i)+' / '+str(round(f['time_seconds'],4))+'s',font=font,fill='#171a20')
 for col,im in enumerate(images):
  crop=im.crop(box);scale=min(500/crop.width,490/crop.height);crop=crop.resize((round(crop.width*scale),round(crop.height*scale)),Image.Resampling.LANCZOS);sheet.paste(crop,(col*512+(512-crop.width)//2,y+40+(490-crop.height)//2));d.text((col*512+12,y+530),'旧原帧' if col==0 else 'V28 原生受光',font=small,fill='#171a20')
 crops.append({'id':r['id'],'frame_index':i,'same_source_crop_old_new':list(box),'equal_review_zoom_only':True,'source_original_frame_dimensions':[768,768]})
out=C/'LW角色发黑_三款_同帧同裁框近看_01a1f6a7.png';assert not out.exists();sheet.save(out)
m.update(equal_crop_color_closeup=str(out),equal_crop_color_closeup_sha256=sha(out),equal_crop_rows=crops)
(P/'manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
with (P/'README.md').open('a',encoding='utf-8') as f:f.write('\n\n[同帧同裁框核色近看](../LW角色发黑_三款_同帧同裁框近看_01a1f6a7.png)：旧/新使用该帧同一原坐标裁框，等倍率放大供核色；这不改变原相机，完整原图仍在总表及逐款原图。\n')
print(json.dumps({'closeup':str(out),'packet_SHA':sha(P/'manifest.json')},ensure_ascii=False))
