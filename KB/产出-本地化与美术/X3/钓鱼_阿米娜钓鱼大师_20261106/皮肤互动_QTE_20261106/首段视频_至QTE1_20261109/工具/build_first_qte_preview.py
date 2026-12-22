from pathlib import Path
import cv2, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
SCRATCH=Path(r'D:\KB_录屏过程稿\X3\钓鱼互动_QTE1_20261109')
SCRATCH.mkdir(parents=True,exist_ok=True)
OUT=ROOT/'先别松手_开场至QTE1_首帧分段预览_20s.mp4'
BASE=SCRATCH/'拼接底片_20s.mp4'
EVIDENCE=SCRATCH/'成片验帧';EVIDENCE.mkdir(exist_ok=True)
sources=[ROOT/'镜头'/'S01_递竿_F候选.mp4',ROOT/'镜头'/'S02_引手扶腰_F候选.mp4',ROOT/'镜头'/'S03R_QTE1等待_F候选.mp4']
assert all(p.is_file() for p in sources)
ff=['ffmpeg','-hide_banner','-loglevel','error','-y']
for p in sources:ff+=['-i',str(p)]
filters=';'.join([
    '[0:v]trim=start=0:end=3,setpts=1.25*(PTS-STARTPTS),fps=24,setsar=1,format=yuv420p[v0]',
    '[1:v]trim=start=0:end=4,setpts=1.25*(PTS-STARTPTS),fps=24,setsar=1,format=yuv420p[v1]',
    '[2:v]trim=start=0:end=8,setpts=1.25*(PTS-STARTPTS),fps=24,tpad=stop_mode=clone:stop_duration=1.25,setsar=1,format=yuv420p[v2]',
    '[v0][v1][v2]concat=n=3:v=1:a=0[v]'])
ff+=['-filter_complex',filters,'-map','[v]','-an','-c:v','libx264','-profile:v','high','-crf','18','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',str(BASE)]
subprocess.run(ff,capture_output=True,check=True)
cap=cv2.VideoCapture(str(BASE));assert cap.isOpened()
w,h,fps=720,1280,24
enc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','720x1280','-framerate','24','-i','pipe:0','-an','-c:v','libx264','-profile:v','high','-crf','18','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',str(OUT)],stdin=subprocess.PIPE,stderr=subprocess.PIPE)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',34)
small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',24)
subs=[(.3,3.5,'阿米娜','来，帮我握一下。'),(4.15,8.35,'阿米娜','另一只手，扶这里。'),(9.1,12.35,'你','你这样，我看不见浮漂。'),(12.85,15.7,'阿米娜','那我往前一点？')]
save_times=[0,2,3.7,4,6.5,8.7,9,12,15.8,16.5,18,19.9]
saved=set();tracking=[];frame_idx=0;previous_gray=None;features=None
anchor=np.array([236.,969.],dtype=np.float32)
def track(gray):
    global previous_gray,features,anchor
    if previous_gray is not None and features is not None and len(features)>3:
        nextp,status,_=cv2.calcOpticalFlowPyrLK(previous_gray,gray,features,None,winSize=(25,25),maxLevel=2)
        if nextp is not None:
            valid=status.flatten()==1;old=features[valid].reshape(-1,2);new=nextp[valid].reshape(-1,2)
            if len(new)>3:
                deltas=new-old;good=np.linalg.norm(deltas,axis=1)<14
                if good.sum()>3:anchor+=np.median(deltas[good],axis=0)
                features=nextp[valid].reshape(-1,1,2)
    if features is None or len(features)<10:
        mask=np.zeros_like(gray);x,y=map(int,anchor)
        cv2.rectangle(mask,(max(0,x-55),max(0,y-70)),(min(w-1,x+55),min(h-1,y+65)),255,-1)
        features=cv2.goodFeaturesToTrack(gray,maxCorners=45,qualityLevel=.025,minDistance=6,mask=mask)
    previous_gray=gray

while True:
    ok,bgr=cap.read()
    if not ok:break
    t=frame_idx/fps
    im=Image.fromarray(cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB)).convert('RGBA')
    overlay=Image.new('RGBA',(w,h));draw=ImageDraw.Draw(overlay)
    if t>=8.75:
        gray=cv2.cvtColor(bgr,cv2.COLOR_BGR2GRAY);track(gray)
    for start,end,name,line in subs:
        if start<=t<end:
            draw.rounded_rectangle((40,1134,680,1233),radius=18,fill=(12,16,24,145))
            box=draw.textbbox((0,0),name,font=small);draw.text(((w-(box[2]-box[0]))/2,1143),name,font=small,fill=(247,218,167,255),stroke_width=1,stroke_fill=(20,16,10,220))
            box=draw.textbbox((0,0),line,font=font);draw.text(((w-(box[2]-box[0]))/2,1179),line,font=font,fill=(255,250,239,255),stroke_width=2,stroke_fill=(10,10,15,240))
    if 16<=t<20:
        x,y=map(float,anchor);phase=(t-16)%2.2
        pulse=.5+.5*math.sin((t-16)*2*math.pi/1.6)
        r=31+3*pulse
        draw.ellipse((x-r-3,y-r-3,x+r+3,y+r+3),outline=(0,0,0,90),width=6)
        draw.ellipse((x-r,y-r,x+r,y+r),outline=(255,244,210,130+int(pulse*80)),width=2)
        draw.ellipse((x-23,y-23,x+23,y+23),outline=(255,255,249,220),width=2)
        draw.ellipse((x-3,y-3,x+3,y+3),fill=(255,255,245,230))
        # A small vector fingertip demonstrates press-and-stay; no word or simulated success.
        if phase<1.65:
            offset=8*(1-min(1,phase/.35));a=int(210*min(1,phase/.15))
            px,py=x+12,y+10+offset
            points=[(px,py),(px-5,py-13),(px-5,py-25),(px,py-29),(px+5,py-25),(px+5,py-10),(px+12,py-11),(px+23,py-4),(px+25,py+10),(px+19,py+23),(px+3,py+23),(px-6,py+12),(px-13,py+3),(px-12,py-3),(px-8,py-4)]
            draw.polygon(points,fill=(255,250,233,a),outline=(35,29,24,min(150,a)))
        tracking.append({'t':round(t,3),'x':round(x,2),'y':round(y,2)})
    im=Image.alpha_composite(im,overlay).convert('RGB')
    for st in save_times:
        if st not in saved and t>=st:
            im.save(EVIDENCE/f'preview_{st:05.2f}s.png');saved.add(st)
    enc.stdin.write(im.tobytes());frame_idx+=1
cap.release();enc.stdin.close();stderr=enc.stderr.read();code=enc.wait()
if code:raise RuntimeError(stderr.decode('utf-8',errors='replace'))
probe=json.loads(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_type,codec_name,profile,width,height,pix_fmt,r_frame_rate','-of','json',str(OUT)],capture_output=True,check=True).stdout)
decode=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-i',str(OUT),'-f','null','-'],capture_output=True)
assert decode.returncode==0 and len(probe['streams'])==1
assert probe['streams'][0]['width']==720 and probe['streams'][0]['height']==1280
assert abs(float(probe['format']['duration'])-20)<.1
record={'file':str(OUT),'duration':float(probe['format']['duration']),'frames':frame_idx,'probe':probe,'full_decode_exit':decode.returncode,'method':'three native F shots, trimmed clean ranges, 0.8x playback, 1.25s final waiting freeze; graphic-only QTE cue composed afterwards','sources':[str(p) for p in sources],'source_ranges':[[0,3],[0,4],[0,8]],'playback_speed':.8,'qte_interval':[16,20],'qte_mode':'visual waiting demonstration, not playable, no completion simulated','cue_tracking':tracking,'evidence_dir':str(EVIDENCE),'audio':'none; Chinese dialogue subtitles only','not_claimed':['80秒完整脚本已制作','实机QTE已实现','用户已定稿']}
(ROOT/'剪辑与核验.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:record[k] for k in ['file','duration','frames','full_decode_exit','qte_mode','evidence_dir']},ensure_ascii=False))
