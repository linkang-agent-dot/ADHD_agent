import cv2,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).parent;P=R/'batch/101705/idle/v2/101705_idle_raw.mp4';O=R/'batch/101705/idle/v2';cap=cv2.VideoCapture(str(P));fps=cap.get(cv2.CAP_PROP_FPS);n=int(cap.get(cv2.CAP_PROP_FRAME_COUNT));font=ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf',15);grid=Image.new('RGB',(1200,1110),'#f3eee4');d=ImageDraw.Draw(grid);idx=[]
for j,k in enumerate(range(0,n,3)):
 cap.set(cv2.CAP_PROP_POS_FRAMES,k);ok,bgr=cap.read();assert ok;rgb=cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB);im=Image.fromarray(rgb).crop((350,95,500,255));x=(j%8)*150;y=(j//8)*185;grid.paste(im,(x,y+22));d.text((x+3,y+2),f'{k/fps:.3f}s',font=font,fill='#111');idx.append(k/fps)
cap.release();grid.save(O/'idle_v2_eyes_0.125s.png');(O/'eye_review_timing.json').write_text(json.dumps({'interval_seconds':3/fps,'frames':idx,'review_pending':True,'goal':'全片睁眼/眨眼<=0.3秒，明确区别旧版长闭眼'},ensure_ascii=False,indent=2),encoding='utf-8');print(str(O/'idle_v2_eyes_0.125s.png'))
