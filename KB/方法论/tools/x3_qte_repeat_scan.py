"""QTE 成片重复段扫描：间隔≥1.5s、连续≥1s 画面 MAD<2 的片段＝重复（用户 11-10「有东西重复了」）。另报 0.25s 窗口最大亮度变化（<2 合格）。
用法：python x3_qte_repeat_scan.py <mp4>
"""
import sys,subprocess,numpy as np
p=sys.argv[1];w=90
info=subprocess.run(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=width,height","-of","csv=p=0",p],capture_output=True,text=True).stdout.strip().split(",")
W,H=map(int,info);h=int(H*w/W)//2*2
raw=subprocess.run(["ffmpeg","-v","error","-i",p,"-an","-vf",f"fps=8,scale={w}:{h},format=gray","-f","rawvideo","-"],capture_output=True).stdout
F=np.frombuffer(raw,np.uint8)[:len(raw)//(w*h)*w*h].reshape(-1,h,w).astype(np.float32)
y=F.mean(axis=(1,2))
n=len(F);hits=[]
for lag in range(int(1.5*8),n):
    d=np.abs(F[lag:]-F[:n-lag]).mean(axis=(1,2))
    run=0
    for i,x in enumerate(d):
        run=run+1 if x<2.0 else 0
        if run==8: hits.append((i-7)/8,)
        if run==8: hits[-1]=((i-7)/8,(i-7+lag)/8,lag/8)
print("repeat runs >=1s (MAD<2, >=1.5s apart):",len(hits))
for a,b,l in hits[:10]: print(f"  {a:.1f}s ~ {b:.1f}s (lag {l:.1f}s)")
k=8//4*2
dd=np.abs(y[2:]-y[:-2]); print(f"YAVG max 0.25s change {dd.max():.2f} @ {dd.argmax()/8:.2f}s")
