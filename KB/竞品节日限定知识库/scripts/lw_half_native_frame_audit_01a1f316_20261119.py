"""Read-only native-frame acceptance metrics before isolated exports; never qualify media."""
import argparse,json
from pathlib import Path
import numpy as np
from PIL import Image

ap=argparse.ArgumentParser();ap.add_argument('--native',type=Path,required=True);args=ap.parse_args()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
receipt=read(args.native/'receipt.json')
for row in receipt['runs']:
 sid=row['id'];out={'id':sid,'captured':row.get('captured',False)}
 if out['captured']:
  folder=args.native/sid/'cycle';edge=magenta=0;minfg=10**12;first=None;motion=0;bg_bad=0
  for line in (folder/'frames.jsonl').read_text(encoding='utf-8').splitlines():
   t=json.loads(line)
   with Image.open(folder/'frames'/t['file']) as im:a=np.asarray(im.convert('RGB'))
   mask=np.any(a!=[85,97,111],axis=2);minfg=min(minfg,int(mask.sum()))
   edge=max(edge,int(mask[0].sum()+mask[-1].sum()+mask[:,0].sum()+mask[:,-1].sum()))
   magenta=max(magenta,int(np.all(a==[255,0,255],axis=2).sum()));bg_bad+=int(tuple(a[0,0])!=(85,97,111))
   if first is None:first=a.copy()
   else:motion=max(motion,int(np.any(a!=first,axis=2).sum()))
  out.update(edge_pixels=edge,magenta_pixels=magenta,min_foreground=minfg,motion=motion,background_bad_frames=bg_bad,frame_gate_pass=edge==magenta==bg_bad==0 and minfg>1000 and motion>0)
 else:out['error']=row.get('error')
 print(json.dumps(out,ensure_ascii=False),flush=True)
