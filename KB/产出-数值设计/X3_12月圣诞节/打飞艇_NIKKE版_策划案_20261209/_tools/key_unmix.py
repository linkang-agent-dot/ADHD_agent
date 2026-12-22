# 绿幕「解混合」抠像：按每个像素里绿色超出量反推透明度，再把背景绿从颜色里减掉，半透明发丝能保住
# python key_unmix.py in out.webp [W H] [bottom_feather]
import sys,numpy as np
from PIL import Image
a=sys.argv;W=int(a[3]) if len(a)>3 else None;H=int(a[4]) if len(a)>4 else None;fb=int(a[5]) if len(a)>5 else 0
im=Image.open(a[1]).convert('RGB')
if W:im=im.resize((W,H),Image.LANCZOS)
x=np.asarray(im).astype(np.float32)/255;h,w,_=x.shape
# 背景绿：取四角 + 上缘 的中位数
pts=np.concatenate([x[:20,:].reshape(-1,3),x[:,:12].reshape(-1,3),x[:,-12:].reshape(-1,3)])
E_all=pts[:,1]-np.maximum(pts[:,0],pts[:,2]);G=np.median(pts[E_all>0.5],axis=0)
Eb=G[1]-max(G[0],G[2])
E=x[...,1]-np.maximum(x[...,0],x[...,2])
al=1-np.clip((E-0.03)/(Eb*0.92-0.03),0,1)          # 线性反推；两端留一点死区去噪
al=np.where(al<0.04,0,al)
F=(x-(1-al[...,None])*G)/np.maximum(al[...,None],1e-3)  # 解混合：减掉背景绿
F=np.clip(F,0,1)
F[...,1]=np.minimum(F[...,1],np.maximum(F[...,0],F[...,2])+0.02)   # 残余绿溢出压掉
if fb:al[h-fb:]*=np.linspace(1,0,fb)[:,None]
out=np.dstack([F,al[...,None]])*255
Image.fromarray(out.clip(0,255).astype(np.uint8),'RGBA').save(a[2],quality=92,method=5)
