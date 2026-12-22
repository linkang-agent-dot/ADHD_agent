import cv2,json,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).parent;O=R/'reference_actions';rows=[]
def bounds(a):
 a=(a>32).astype(np.uint8);n,lab,stats,ctr=cv2.connectedComponentsWithStats(a,8);keep=[i for i in range(1,n) if stats[i,cv2.CC_STAT_AREA]>=25];m=np.isin(lab,keep);ys,xs=np.where(m);return {'x0':int(xs.min()),'y0':int(ys.min()),'x1':int(xs.max()),'y1':int(ys.max()),'w':int(xs.max()-xs.min()+1),'h':int(ys.max()-ys.min()+1),'foot_y':int(ys.max())}
for p in sorted(O.glob('*.mp4')):
 cap=cv2.VideoCapture(str(p));n=int(cap.get(cv2.CAP_PROP_FRAME_COUNT));frames=[]
 for k in [0,n//2,n-1]:
  cap.set(cv2.CAP_PROP_POS_FRAMES,k);ok,bgr=cap.read();assert ok;rgb=cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB);w=rgb.shape[1]//2;left=rgb[:,:w];alpha=rgb[:,w:,0];m=bounds(alpha);m={k:round(v*1080/left.shape[0],3) for k,v in m.items()};frames.append({'index':k,'bounds_1080h':m})
 cap.release();row={'file':p.name,'hero':p.name[5:9],'skin':p.name.split('_')[1],'action':p.name.split('_',2)[2].removesuffix('_sbs.mp4'),'frames':frames};rows.append(row)
(R/'reference_framing_metrics.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
for sid in ['103602','101704']:
 z=[r for r in rows if r['skin']==sid];print(sid,'firstframe heights',[r['frames'][0]['bounds_1080h']['h'] for r in z],'feet',[r['frames'][0]['bounds_1080h']['foot_y'] for r in z])
for p in O.glob('*mask.png'):
 im=Image.open(p);print(p.name,im.size,im.mode)
