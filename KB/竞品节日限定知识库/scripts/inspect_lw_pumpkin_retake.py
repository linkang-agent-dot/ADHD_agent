"""Measure actual rendered content and show fixed crop across the whole retake."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
B=Path(r'D:\gamelab_cache\_awm\20261119\lwcity_v7_outputs\out\10010\cycle')
frames=[Image.open(p).convert('RGB') for p in sorted((B/'frames').glob('*.png'))];boxes=[];edge=0
for im in frames:
    a=np.asarray(im);mask=np.any(a!=a[0,0],axis=2);ys,xs=np.where(mask);boxes.append((int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)));edge=max(edge,int(mask[0].sum()+mask[-1].sum()+mask[:,0].sum()+mask[:,-1].sum()))
box=(max(0,min(b[0] for b in boxes)-24),max(0,min(b[1] for b in boxes)-24),min(frames[0].width,max(b[2] for b in boxes)+24),min(frames[0].height,max(b[3] for b in boxes)+24))
contact=Image.new('RGB',(768,768),'white')
for n,i in enumerate([0,20,40,60,80,119]):
    im=frames[i].crop(box);im.thumbnail((384,256));contact.paste(im,((n%2)*384+(384-im.width)//2,(n//2)*256))
out=B.parent/'actual_content_contact.png';contact.save(out)
print(json.dumps({'frame_count':len(frames),'union_box':box,'edge_pixels':edge,'contact':str(out)}))
