import json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316'
src=R/'原生暂存/16146_r1/out/16146/cycle';paths=sorted((src/'frames').glob('*.png'));boxes=[];counts=[];edge=0
for p in paths:
 with Image.open(p) as im:a=np.asarray(im.convert('RGB'))
 mask=np.any(a!=[85,97,111],axis=2);ys,xs=np.where(mask);boxes.append((int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)));counts.append(len(xs));edge=max(edge,int(mask[0].sum()+mask[-1].sum()+mask[:,0].sum()+mask[:,-1].sum()))
box=(max(0,min(b[0] for b in boxes)-16),max(0,min(b[1] for b in boxes)-16),min(768,max(b[2] for b in boxes)+16),min(768,max(b[3] for b in boxes)+16))
font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',16);sheet=Image.new('RGB',(4*256,3*282),(85,97,111));draw=ImageDraw.Draw(sheet)
for i in range(12):
 n=round(i*(len(paths)-1)/11);im=Image.open(paths[n]).convert('RGB').crop(box);im.thumbnail((256,256));x=i%4*256;y=i//4*282;sheet.paste(im,(x+(256-im.width)//2,y));draw.text((x+4,y+258),f'16146 / {n/12:.2f}s',font=font,fill='white')
sheet.save(R/'16146_原Timeline18秒_12帧初验.png');result={'frames':len(paths),'union_crop':box,'source_size':[768,768],'all_frame_edge_pixels':edge,'max_foreground_pixels':max(counts),'min_foreground_pixels':min(counts),'max_content_size':[max(b[2]-b[0] for b in boxes),max(b[3]-b[1] for b in boxes)]}
(R/'16146_原生全周期初验.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result))
