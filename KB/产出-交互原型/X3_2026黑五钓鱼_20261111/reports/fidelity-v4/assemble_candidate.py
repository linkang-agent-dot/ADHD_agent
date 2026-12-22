"""Local integration candidate. Reuses c6 whole-frame alignment, never edits originals."""
from pathlib import Path
import cv2,numpy as np,json,subprocess,sys
sys.stdout.reconfigure(encoding='utf-8')
SRC=Path('D:/KB_录屏过程稿/产出-本地化与美术/X3/钓鱼_阿米娜钓鱼大师_20261106/落地进游戏_20261110/主界面场景_20261110/08_视频重做_20261111')
OUT=Path('D:/KB_录屏过程稿/产出-交互原型/X3_2026黑五钓鱼_20261111/v4/media');OUT.mkdir(parents=True,exist_ok=True)
def read(p):
 c=cv2.VideoCapture(str(p));frames=[]
 while True:
  ok,f=c.read()
  if not ok:break
  frames.append(f)
 c.release();assert frames,p
 return frames
alignment={}
def load(name,target):
 frames=read(SRC/'raw'/name);dst=cv2.imdecode(np.fromfile(SRC/'inputs'/(target+'_target_1080x1920.jpg'),dtype=np.uint8),cv2.IMREAD_COLOR)
 o=cv2.SIFT_create(4000);k1,d1=o.detectAndCompute(cv2.cvtColor(frames[0],cv2.COLOR_BGR2GRAY),None);k2,d2=o.detectAndCompute(cv2.cvtColor(dst,cv2.COLOR_BGR2GRAY),None)
 g=[x for x,y in cv2.BFMatcher().knnMatch(d1,d2,k=2) if x.distance<.7*y.distance]
 m,_=cv2.estimateAffinePartial2D(np.float32([k1[x.queryIdx].pt for x in g]),np.float32([k2[x.trainIdx].pt for x in g]),method=cv2.RANSAC,ransacReprojThreshold=3)
 assert m is not None
 alignment[name]=m.tolist();print(name,m.tolist(),flush=True)
 return [cv2.resize(cv2.warpAffine(f,m,(1080,1920),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE),(720,1280),interpolation=cv2.INTER_AREA) for f in frames]
def enc(frames,name):
 p=OUT/name
 proc=subprocess.Popen(['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','24','-i','-','-an','-c:v','libx264','-crf','19','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',str(p)],stdin=subprocess.PIPE)
 for f in frames:proc.stdin.write(f.tobytes())
 proc.stdin.close();assert proc.wait()==0
 return str(p)
a=load('h1_c_raw.mp4','idle');r=load('reel_e_raw.mp4','reel')
# Artist's selected h1 action range 40..79, retaining all native 24 fps frames.
hook=a[40:80]
# Four-frame post-production bridge; it is explicitly a candidate, not a generated step animation.
hook += [cv2.addWeighted(a[79],1-t,r[0],t,0) for t in [.2,.4,.6,.8]]+[r[0]]
paths={'hook':enc(hook,'HookBridge_Candidate_E.mp4'),'reel':enc(r,'ReelLoop_Candidate_E.mp4')}
def mad(a,b):return float(np.abs(a.astype(float)-b.astype(float)).mean())
report={'sources':['h1_c_raw.mp4','reel_e_raw.mp4'],'alignment':alignment,'paths':paths,'hook_frames':len(hook),'reel_frames':len(r),'loop_seam_mad':mad(r[-1],r[0]),'hook_reel_seam_mad':mad(hook[-1],r[0]),'status':'integration candidate, four-frame dissolve, not user-final art'}
(OUT/'assembly.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
sheet=np.hstack([cv2.resize(f,(270,480)) for f in [hook[0],hook[20],hook[39],hook[42],r[0],r[len(r)//2],r[-1]]]);cv2.imencode('.jpg',sheet)[1].tofile(str(OUT/'candidate-frames.jpg'))
print(json.dumps(report,ensure_ascii=False),flush=True)
