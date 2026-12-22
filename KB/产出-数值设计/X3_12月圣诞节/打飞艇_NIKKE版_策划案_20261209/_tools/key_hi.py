# 绿幕抠像（高清版）：python key_hi.py in.png out.webp [W H] [bottom_feather_px]
import sys,numpy as np
from PIL import Image
a=sys.argv;W=int(a[3]) if len(a)>3 else 1080;H=int(a[4]) if len(a)>4 else 1920;fb=int(a[5]) if len(a)>5 else 0
im=Image.open(a[1]).convert('RGB').resize((W,H),Image.LANCZOS);x=np.asarray(im).astype(np.float32)
r,g,b=x[...,0],x[...,1],x[...,2];m=np.maximum(r,b)
al=np.clip(1-(g-m-18)/52,0,1)
g2=np.minimum(g,m+2);x[...,1]=g2
if fb:
    k=np.linspace(1,0,fb)[:,None];al[H-fb:]*=k
out=np.dstack([x,al[...,None]*255]).clip(0,255).astype(np.uint8)
Image.fromarray(out,'RGBA').save(a[2],quality=90,method=5)
