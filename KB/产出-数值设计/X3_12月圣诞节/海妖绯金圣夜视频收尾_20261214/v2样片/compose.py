import subprocess,numpy as np,sys
from PIL import Image
S=1080; FB=S*S*3
def reader(f):
    p=subprocess.Popen(['ffmpeg','-v','error','-i',f,'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
    while True:
        b=p.stdout.read(FB)
        if len(b)<FB: break
        yield np.frombuffer(b,np.uint8).astype(np.float32).reshape(S,S,3)
def writer(out):
    return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1080','-r','24','-i','-','-an','-c:v','libx264','-profile:v','high','-level','4.0','-pix_fmt','yuv420p','-b:v','2150k','-maxrate','3000k','-bufsize','4300k','-movflags','+faststart',out],stdin=subprocess.PIPE)
ss=lambda x: x*x*(3-2*x)
first=np.asarray(Image.open('f/first.png').convert('RGB'),np.float32)
def put(w,fr): w.stdin.write(np.clip(fr+0.5,0,255).astype(np.uint8).tobytes())
mode=sys.argv[1]; trans=list(reader(sys.argv[2])) if False else None
T=sys.argv[2]; out=sys.argv[3]; K=9; M=8; H=6
w=writer(out)
if mode=='A':
    src=list(reader('src.mp4'))
    for fr in src[:len(src)-K]: put(w,fr)
    tail=src[len(src)-K:]; del src
    tr=list(reader(T)); n=len(tr)
    for i in range(K):
        a=ss((i+1)/(K+1)); put(w,tail[i]*(1-a)+tr[i]*a)
    for i in range(K,n):
        j=i-(n-M)
        if j>=0: a=ss((j+1)/M); put(w,tr[i]*(1-a)+first*a)
        else: put(w,tr[i])
else:
    tr=list(reader(T)); n=len(tr)
    for i in range(n):
        fr=tr[i]
        if i<H: a=ss(1-(i)/H); fr=fr*(1-a)+first*a
        j=i-(n-M)
        if j>=0: a=ss((j+1)/M); fr=fr*(1-a)+first*a
        put(w,fr)
w.stdin.close(); w.wait()
