"""去掉图标外圈「烤进去的不透明光晕」，只留主体（2026-10-29 节日宝箱 t1~t4 用）。
用法: python cut.py <cfg.json> <原图.png> <输出.png> <分割叠加预览.png>
cfg: fg=主体内部多边形(前景种子) / bg=光晕里手点的背景种子 / hull=主体包络多边形(包络外一律切除)
原理: cv2.watershed 以「外部透明区+bg点」vs「fg多边形」分割 -> 包络内对切除区开运算(保护原抗锯齿边) -> 取最大连通域 -> 只在切口附近 0.6px 羽化; RGB 不改。
为什么不用 alpha 阈值: 这批光晕是 alpha=255 的不透明像素，verify_transparency 原图就能过，查不出光晕，必须肉眼看深/浅底预览。
"""
import sys, json, numpy as np, cv2
from PIL import Image, ImageDraw
cfg=json.load(open(sys.argv[1],encoding='utf-8'))
src,out,ov=sys.argv[2],sys.argv[3],sys.argv[4]
im=np.array(Image.open(src).convert('RGBA'))
H,W=im.shape[:2]; a=im[...,3]
rgb=(im[...,:3].astype(float)*(a[...,None]/255.)).astype(np.uint8)
m=np.zeros((H,W),np.int32)
m[a<20]=1
for x,y in cfg['bg']: cv2.circle(m,(x,y),cfg.get('r',3),1,-1)
for poly in cfg['fg']: cv2.fillPoly(m,[np.array(poly,np.int32)],2)
for x,y,rr in cfg.get('bgc',[]): cv2.circle(m,(x,y),rr,1,-1)
bgr=cv2.cvtColor(rgb,cv2.COLOR_RGB2BGR)
if cfg.get('blur'): bgr=cv2.GaussianBlur(bgr,(0,0),cfg['blur'])
ws=cv2.watershed(bgr,m.copy())
fg=(ws==2).astype(np.uint8)
bgop=((ws==1)&(a>=20)).astype(np.uint8)
adj=cv2.dilate(bgop,np.ones((3,3),np.uint8))>0
fg[(ws==-1)&~adj]=1
fg[(ws==-1)&adj]=0
# keep largest component, fill holes
n,lab,st,_=cv2.connectedComponentsWithStats(fg,8)
k=1+np.argmax(st[1:,cv2.CC_STAT_AREA]); fg=(lab==k).astype(np.uint8)
inv=1-fg; n,lab,st,_=cv2.connectedComponentsWithStats(inv,4)
for j in range(1,n):
    x,y,w,h,ar=st[j]
    if x>0 and y>0 and x+w<W and y+h<H: fg[lab==j]=1
if cfg.get('hull'):
    hm=np.zeros((H,W),np.uint8); cv2.fillPoly(hm,[np.array(cfg['hull'],np.int32)],1); fg=fg&hm
k3=np.ones((3,3),np.uint8)
rem=((a>0)&(fg==0)).astype(np.uint8)
hmask=np.ones((H,W),np.uint8)
if cfg.get('hull'):
    hmask=np.zeros((H,W),np.uint8); cv2.fillPoly(hmask,[np.array(cfg['hull'],np.int32)],1)
rem=cv2.dilate(cv2.erode(rem,k3,iterations=2),k3,iterations=2) | (rem&(1-hmask))   # drop thin outer-edge slivers inside hull
keep=((a>0)&(rem==0)).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(keep,8)
kk=1+np.argmax(st[1:,cv2.CC_STAT_AREA]); keep=(lab==kk).astype(np.uint8)
rem=((a>0)&(keep==0)).astype(np.uint8)
cutzone=cv2.dilate(rem,k3,iterations=2)>0
softk=cv2.GaussianBlur(keep.astype(np.float32),(0,0),cfg.get('feather',0.6))
factor=np.where(cutzone,np.minimum(softk*1.0,1.0)*keep+softk*(1-keep)*0,keep.astype(float))
factor=np.where(cutzone&(keep>0),softk,factor)
na=(a.astype(float)*factor).round().astype(np.uint8)
fg=keep
na[na<8]=0
res=im.copy(); res[...,3]=na
res[na==0,:3]=0
Image.fromarray(res).save(out)
# overlay
S=3; base=Image.new('RGBA',(W,H),(0,140,0,255)); base.alpha_composite(Image.fromarray(im))
big=np.array(base.resize((W*S,H*S),Image.NEAREST).convert('RGB'))
edge=cv2.dilate(fg,np.ones((3,3),np.uint8))-fg
eb=cv2.resize(edge,(W*S,H*S),interpolation=cv2.INTER_NEAREST)>0
big[eb]=[255,0,255]
mb=cv2.resize(m.astype(np.uint8),(W*S,H*S),interpolation=cv2.INTER_NEAREST)
pi=Image.fromarray(big); d=ImageDraw.Draw(pi)
if cfg.get('hull'): d.line([(x*S,y*S) for x,y in cfg['hull']+[cfg['hull'][0]]],fill=(0,255,255),width=1)
for x,y in cfg['bg']: d.ellipse([x*S-3,y*S-3,x*S+3,y*S+3],fill=(255,255,0))
for poly in cfg['fg']: d.line([(x*S,y*S) for x,y in poly+[poly[0]]],fill=(0,0,255),width=1)
for v in range(0,256,16):
    d.text((v*S+1,1),str(v),fill=(255,255,255)); d.text((1,v*S+1),str(v),fill=(255,255,255))
pi.save(ov)
