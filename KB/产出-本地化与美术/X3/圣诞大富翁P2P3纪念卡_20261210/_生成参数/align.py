import sys,subprocess,numpy as np
from PIL import Image
src,key=sys.argv[1],sys.argv[2]
raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-vframes','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
info=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',src],capture_output=True,text=True).stdout.strip().split(',')
W,H=int(info[0]),int(info[1]); f0=Image.fromarray(np.frombuffer(raw,np.uint8).reshape(H,W,3))
k=np.asarray(Image.open(key).convert('RGB').resize((384,512))).astype(float)
best=None
for s in np.arange(0.96,1.045,0.005):
  for dx in range(-12,13,2):
    for dy in range(-12,13,2):
      # map: keyframe pixel (x,y) in 768x1024 -> source (cx + x*sc, cy + y*sc)
      sc=W/768*s; w=768*sc; h=1024*sc; x0=(W-w)/2+dx; y0=(H-h)/2+dy
      g=np.asarray(f0.crop((x0,y0,x0+w,y0+h)).resize((384,512))).astype(float)
      d=np.abs(g[40:-40,60:-60]-k[40:-40,60:-60]).mean()
      if best is None or d<best[0]: best=(d,s,dx,dy)
print(best)
