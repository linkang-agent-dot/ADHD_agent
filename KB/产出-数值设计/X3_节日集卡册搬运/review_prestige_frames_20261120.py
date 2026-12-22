import json
import sys
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
root=Path(r'D:\X3PrestigeRuntime_20261120')
if len(sys.argv)>1:root=root/sys.argv[1]
frames=sorted((root/'continuous-frames').glob('f_*.jpg'));assert len(frames)>2
start=int(frames[0].stem[2:]);end=int(frames[-1].stem[2:]);entries=[]
out=root/'review-frames';out.mkdir(exist_ok=True)
selection=[('festival-resources',4),('handbook-round3',48),('normal-round3',70)] if len(sys.argv)>1 else [('festival-incomplete',3),('handbook-first',65),('festival-confirm',168),('festival-round2',200),('handbook-round2',235),('festival-round3-complete',355),('festival-off',550),('normal-round3',579)]
for name,seconds in selection:
    frame=min(frames,key=lambda p:abs(int(p.stem[2:])-start-seconds*1000))
    dest=out/(name+'.png');Image.open(frame).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(dest)
    entries.append({'name':name,'t':(int(frame.stem[2:])-start)/1000,'source':str(frame),'path':str(dest)})
canvas=Image.new('RGB',(540*4,1000*2),'#333333');draw=ImageDraw.Draw(canvas)
for index,entry in enumerate(entries):
    pic=Image.open(entry['path']);pic.thumbnail((540,960));x=(index%4)*540;y=(index//4)*1000
    canvas.paste(pic,(x,y+30));draw.text((x+8,y+8),entry['name']+' @'+str(entry['t']),fill='white')
canvas.save(out/'contact-sheet.jpg',quality=90)
receipt={'source_frame_count':len(frames),'source_span_seconds':(end-start)/1000,'observed_capture_fps':round(len(frames)/((end-start)/1000),2),'output_cfr_fps':30,'frames':entries}
(root/'frame-review.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in receipt.items() if k!='frames'}))
