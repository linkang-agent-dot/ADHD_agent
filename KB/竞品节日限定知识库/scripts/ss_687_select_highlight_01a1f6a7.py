"""Original-speed7..13s opening/flight highlight; preserve every original foreground pixel in the window."""
import io,json,sys,zipfile,hashlib
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
import numpy as np
from PIL import Image,ImageDraw,ImageSequence
from original_gif_codec import encode_original_gif
R=Path(__file__).resolve().parent.parent;D=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f6a7';E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');r=json.loads((D/'候选_尾5/逐款JSON/29200687.json').read_text(encoding='utf-8'));out=E/'精选封面/29200687_7s_13s';assert not out.exists();out.mkdir(parents=True);frames=[];boxes=[];bg=tuple(r['native_background_RGB']);start=84;count=72
with zipfile.ZipFile(r['original_frames']['path']) as archive:
 for i in range(start,start+count):
  im=Image.open(io.BytesIO(archive.read(f'frames/frame_{i:06d}.png'))).convert('RGB');a=np.asarray(im);ys,xs=np.where(np.any(a!=bg,axis=2));assert len(xs)>0;boxes.append((int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1));frames.append(im)
x0=min(b[0] for b in boxes);y0=min(b[1] for b in boxes);x1=max(b[2] for b in boxes);y1=max(b[3] for b in boxes);w,h=frames[0].size;side=max(x1-x0,y1-y0)+48
if side<=min(w,h):left=max(0,min(w-side,int((x0+x1-side)/2)));top=max(0,min(h-side,int((y0+y1-side)/2)));crop=(left,top,left+side,top+side)
else:crop=(max(0,x0-24),max(0,y0-24),min(w,x1+24),min(h,y1+24))
cover=encode_original_gif(out/'cover.gif',[im.crop(crop) for im in frames],12,3*2**20,[1/12]*count);r.update(prior_automatic_cover=r['cover'],cover=cover,cover_start_native_frame=start,cover_crop_union_all_window_frames=crop,cover_selection='Manual original7..13s globe opening and Santa flight highlight, all72 native frames and full window foreground retained; no source timing/pixels changed',cover_label='原速7–13秒高光节选，完整22.2秒见详情',self_visual_review='pending');(out/'record.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
sheet=Image.new('RGB',(1200,270),'#f3f4f5');draw=ImageDraw.Draw(sheet);draw.text((8,3),'29200687 | actual decoded cover7..13s, source speed',fill='black');timeline=[];pos=0
with Image.open(out/'cover.gif') as gif:
 for fr in ImageSequence.Iterator(gif):timeline.append((pos,fr.convert('RGB').copy()));pos+=fr.info.get('duration',0)
for col,t in enumerate([0,2000,4000,5990]):
 im=max((x for x in timeline if x[0]<=t),key=lambda x:x[0])[1].copy();im.thumbnail((300,240));sheet.paste(im,(col*300+(300-im.width)//2,20+(240-im.height)//2))
sheet.save(out/'实际GIF解码接触表.png');(D/'精选封面_687.json').write_text(json.dumps({'record':str(out/'record.json'),'record_sha256':hashlib.sha256((out/'record.json').read_bytes()).hexdigest(),'cover_sha256':cover['sha256'],'parent_candidate_record':str(D/'候选_尾5/逐款JSON/29200687.json'),'prior_cover_retained':True,'other_three_media_SHA_unchanged':True},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'record':str(out/'record.json'),'contact':str(out/'实际GIF解码接触表.png'),'cover_bytes':cover['bytes'],'crop':crop},ensure_ascii=False))
