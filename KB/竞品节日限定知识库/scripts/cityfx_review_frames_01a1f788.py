"""Inspect saved native PNGs without modifying their pixels; produce full-interval contact sheets."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/D主城特效_20261120/01a1f788';E=Path('E:/CompetitorRender/DCityFX_01a1f788_20261120')
ap=argparse.ArgumentParser();ap.add_argument('--job',required=True);ap.add_argument('--id',required=True);args=ap.parse_args();result=next((Path(j['result']) for j in json.loads((A/'native_jobs.json').read_text(encoding='utf-8'))['jobs'].values() if j['job']==args.job and j.get('result')),E/'native_results'/args.job);p=result/'out'/args.id/'cycle'
done=json.loads((p/'done.json').read_text());assert done['capture_complete']
frames=sorted((p/'frames').glob('frame_*.png'));assert len(frames)==done['frames']
rows=[];bg=np.array([85,97,111],dtype=np.uint8)
for i,f in enumerate(frames):
    arr=np.array(Image.open(f).convert('RGB'));mask=np.any(arr!=bg,axis=2);ys,xs=np.where(mask);edge=np.concatenate([mask[0],mask[-1],mask[1:-1,0],mask[1:-1,-1]])
    border=np.concatenate([arr[0],arr[-1],arr[1:-1,0],arr[1:-1,-1]])
    colors,count=np.unique(border,axis=0,return_counts=True)
    rows.append(dict(index=i,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),bbox=[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)] if len(xs) else None,foreground_pixels=int(mask.sum()),edge_pixels=int(edge.sum()),border_colors=[dict(rgb=c.tolist(),pixels=int(n)) for c,n in zip(colors,count)]))
chosen=sorted(set([0,len(frames)//4,len(frames)//2,3*len(frames)//4,len(frames)-1]+[max(range(len(rows)),key=lambda i:rows[i]['edge_pixels'])]))
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',17);sheet=Image.new('RGB',(384*3,420*2),(238,241,243));draw=ImageDraw.Draw(sheet)
for n,i in enumerate(chosen):
    x=n%3*384;y=n//3*420;im=Image.open(frames[i]).convert('RGB');im.thumbnail((384,384));sheet.paste(im,(x,y));draw.text((x+8,y+387),f'{args.id}  {i/done["fps"]:.3f}s · edge={rows[i]["edge_pixels"]}',font=font,fill=(20,35,45))
sheetpath=A/(args.id+'_'+args.job+'_原帧接触表.png');sheet.save(sheetpath)
report=dict(job=args.job,id=args.id,frames=len(frames),duration=done['captured_duration_seconds'],background=[85,97,111],frames_with_nonbackground_edge=sum(r['edge_pixels']>0 for r in rows),max_edge_pixels=max(r['edge_pixels'] for r in rows),rows=rows,contact_sheet=str(sheetpath),pixels_modified=False,qualified=False)
(A/(args.id+'_'+args.job+'_原帧审计.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='rows'},ensure_ascii=False))
