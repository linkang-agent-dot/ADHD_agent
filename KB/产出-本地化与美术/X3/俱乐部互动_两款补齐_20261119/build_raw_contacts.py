import json,cv2
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).parent;S=Path(r'C:\Users\linkang\.agents\skills\x3-media');P=json.loads((R/'batch_plan.json').read_text(encoding='utf-8'));q=R/'raw_review';q.mkdir(exist_ok=True);font=ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf',15);out=[]
for x in P['generation_tasks']:
 t=json.loads((S/'state/tasks'/(x['task_id']+'.json')).read_text(encoding='utf-8'))
 if t['status']!='success':continue
 outpng=q/(x['task_id']+'.jpg')
 if outpng.exists():continue
 raw=Path(t['result']['saved_to'][0]);cap=cv2.VideoCapture(str(raw));n=int(cap.get(cv2.CAP_PROP_FRAME_COUNT));fps=cap.get(cv2.CAP_PROP_FPS);im=Image.new('RGB',(900,438),'#f0eade');d=ImageDraw.Draw(im)
 for j,k in enumerate([0,n//2,n-1]):
  cap.set(cv2.CAP_PROP_POS_FRAMES,k);ok,bgr=cap.read();assert ok;rgb=cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB);pic=Image.fromarray(rgb);pic.thumbnail((300,400));im.paste(pic,(j*300,36));d.text((j*300+4,4),f'{x["skin"]} {x["action"]} {x["revision"]}',font=font,fill='#222');d.text((j*300+4,20),f'{k/fps:.3f}s',font=font,fill='#222')
 cap.release();im.save(outpng,quality=93);out.append({'task':x['task_id'],'sheet':str(outpng)})
print(json.dumps(out,ensure_ascii=False))
