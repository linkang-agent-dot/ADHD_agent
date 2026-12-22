import json,cv2,numpy as np
from pathlib import Path
cv2.setNumThreads(1)
R=Path(__file__).parent;rows=json.loads((R/'production_manifest.json').read_text(encoding='utf-8'));out=[]
for x in rows:
 cap=cv2.VideoCapture(x['path']);ref=None;win=cv2.createHanningWindow((200,105),cv2.CV_32F);track=[]
 while True:
  ok,bgr=cap.read()
  if not ok:break
  g=cv2.cvtColor(bgr[:,:810],cv2.COLOR_BGR2GRAY)[915:1020,305:505].astype(np.float32)
  if ref is None:ref=g.copy()
  (dx,dy),resp=cv2.phaseCorrelate(ref.copy(),g.copy(),win);track.append([round(float(dx),4),round(float(dy),4),round(float(resp),4)])
 cap.release();dy=[z[1] for z in track];dx=[z[0] for z in track];base=x['first_frame']['foot_y'];out.append({'skin':x['skin'],'action':x['action'],'video_sha256':x['sha256'],'metric':'actual rendered shoe-pattern phase registration relative to first frame; alpha-extreme stored separately','foot_roi':[305,915,200,105],'dx_range':[min(dx),max(dx)],'dy_range':[min(dy),max(dy)],'registered_foot_y_range':[round(base+min(dy),3),round(base+max(dy),3)],'max_abs_shift':max(max(abs(z) for z in dx),max(abs(z) for z in dy)),'min_response':min(z[2] for z in track),'frames':track});print(x['skin'],x['action'],'physical shift',round(out[-1]['max_abs_shift'],3),flush=True)
(R/'registered_foot_audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
