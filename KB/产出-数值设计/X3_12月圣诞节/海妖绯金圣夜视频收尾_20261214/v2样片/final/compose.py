import subprocess,numpy as np,sys
from PIL import Image
S=1080; FB=S*S*3
def reader(f):
    p=subprocess.Popen(['ffmpeg','-v','error','-i',f,'-vf','scale=1080:1080:flags=lanczos','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
    while True:
        b=p.stdout.read(FB)
        if len(b)<FB: break
        yield np.frombuffer(b,np.uint8).astype(np.float32).reshape(S,S,3)
ss=lambda x: x*x*(3-2*x)
n=sys.argv[1]; T=sys.argv[2]; out=sys.argv[3]; K=9; M=8
first=np.asarray(Image.open('f/%s_first.png'%n).convert('RGB'),np.float32)
w=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1080','-r','24','-i','-','-an','-c:v','libx264','-profile:v','high','-level','4.0','-pix_fmt','yuv420p','-b:v','2150k','-maxrate','3000k','-bufsize','4300k','-movflags','+faststart',out],stdin=subprocess.PIPE)
put=lambda fr: w.stdin.write(np.clip(fr+0.5,0,255).astype(np.uint8).tobytes())
src=list(reader('src_%s.mp4'%n))
for fr in src[:len(src)-K]: put(fr)
tail=src[len(src)-K:]; del src
tr=list(reader(T))[1:]; m=len(tr)   # drop gen frame0 (== src last)
for i in range(K):
    a=ss((i+1)/(K+1)); put(tail[i]*(1-a)+tr[i]*a)
for i in range(K,m):
    j=i-(m-M)
    if j>=0: a=ss((j+1)/M); put(tr[i]*(1-a)+first*a)
    else: put(tr[i])
w.stdin.close(); w.wait()
