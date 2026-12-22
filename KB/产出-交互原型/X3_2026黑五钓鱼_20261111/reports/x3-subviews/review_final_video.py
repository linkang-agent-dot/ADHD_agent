from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import cv2,json,subprocess,hashlib
R=Path(__file__).parent;d=json.loads((R/'results.json').read_text(encoding='utf-8'));video=Path(d['video']);slots=[]
for f in d['flows']:
 for e in f['basket_events']:
  if e['event']in ['flight','land']:slots.append((f"cast{f['cast']}-{e['event']}",e['video_seconds']+.16))
 for e in f['harvest_events']:
  if e['event']=='shown':slots.append((f"cast{f['cast']}-result",e['video_seconds']+.5))
slots += [(s['view'],s['video_seconds']+.65)for s in d['subviews']]
cap=cv2.VideoCapture(str(video));fps=cap.get(cv2.CAP_PROP_FPS);count=cap.get(cv2.CAP_PROP_FRAME_COUNT);rows=(len(slots)+4)//5;out=Image.new('RGB',(1500,rows*585),'#172027');font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',20);draw=ImageDraw.Draw(out);frames=[]
for i,(label,t)in enumerate(slots):
 cap.set(cv2.CAP_PROP_POS_MSEC,t*1000);ok,frame=cap.read();assert ok,(label,t);im=Image.fromarray(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB));im.thumbnail((300,533));x=i%5*300;y=i//5*585;out.paste(im,(x,y+40));draw.text((x+5,y+5),label+' '+str(round(t,2))+'s',fill='white',font=font);frames.append({'label':label,'seconds':t})
cap.release();out.save(R/'final-video-contact.jpg',quality=91);proc=subprocess.run(['ffmpeg','-v','error','-i',str(video),'-f','null','-'],capture_output=True,text=True);assert proc.returncode==0,proc.stderr
(R/'video-review-data.json').write_text(json.dumps({'video':str(video),'sha256':hashlib.sha256(video.read_bytes()).hexdigest(),'fps':fps,'duration':count/fps,'frames':frames,'full_decode_exit':proc.returncode,'contact':str(R/'final-video-contact.jpg'),'visual_review':'pending root image inspection'},ensure_ascii=False,indent=2),encoding='utf-8');print('VIDEO',count/fps,'seconds;',fps,'fps; full decode0;',len(slots),'sample frames')
