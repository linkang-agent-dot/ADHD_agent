import cv2,json,numpy as np
from pathlib import Path
R=Path(__file__).parent;rows=json.loads((R/'production_manifest.json').read_text(encoding='utf-8'));out=[]
for row in rows:
 if row['skin']+'_'+row['action'] not in ['101705_greet','103603_touch_hand_high','103603_touch_body_low']:continue
 cap=cv2.VideoCapture(row['native_path']);M=np.array(row['fixed_affine'],np.float32);track=[];ref=None;win=cv2.createHanningWindow((200,105),cv2.CV_32F)
 while True:
  ok,bgr=cap.read()
  if not ok:break
  L=cv2.resize(bgr[:,:bgr.shape[1]//2],(810,1080),interpolation=cv2.INTER_LANCZOS4);L=cv2.warpAffine(L,M,(810,1080),flags=cv2.INTER_LANCZOS4);g=cv2.cvtColor(L,cv2.COLOR_BGR2GRAY)[915:1020,305:505].astype(np.float32)
  if ref is None:ref=g.copy()
  (dx,dy),response=cv2.phaseCorrelate(ref.copy(),g.copy(),win);track.append([round(dx,4),round(dy,4),round(response,4)])
 cap.release();x={'skin':row['skin'],'action':row['action'],'rgb_foot_tracking':track,'dy_range':[min(t[1] for t in track),max(t[1] for t in track)],'last':track[-1],'old_median_corrections_first_last':[row.get('vertical_correction_pixels',[0])[0],row.get('vertical_correction_pixels',[0])[-1]]};out.append(x);print(x['skin'],x['action'],'dy',x['dy_range'],'last',x['last'],'medianends',x['old_median_corrections_first_last'])
(R/'foot_rgb_registration_diagnostic.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
