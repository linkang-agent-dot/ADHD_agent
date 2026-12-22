from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
import numpy as np, os
R='C:/ADHD_agent/KB/产出-交互原型/X3_家园人物融合测试_20261021'
GEN=R+'/01_生成原件'; OUT=R+'/02_合成图'; os.makedirs(OUT,exist_ok=True)
BASE=Image.open(R+'/_src/sceneA_base.png').convert('RGBA')
HS,HSIT=270,212; SIT=(462,692); ST=(790,700)
FONT=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',28); FB=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',34)
def load(fn):
  im=Image.open(fn).convert('RGBA'); a=np.array(im)[:,:,3]; ys,xs=np.where(a>40)
  return im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
def grade(im):
  rgb=im.convert('RGB'); a=im.getchannel('A')
  rgb=ImageEnhance.Color(rgb).enhance(0.82); rgb=ImageEnhance.Contrast(rgb).enhance(0.88)
  warm=Image.new('RGB',rgb.size,(255,214,170)); rgb=Image.blend(rgb,Image.composite(warm,rgb,Image.new('L',rgb.size,255)),0.0)
  arr=np.array(rgb).astype(float); arr*=np.array([1.0,0.95,0.86]); arr=np.clip(arr*0.97,0,255).astype('uint8')
  rgb=Image.fromarray(arr).filter(ImageFilter.GaussianBlur(0.7)); out=rgb.convert('RGBA'); out.putalpha(a); return out
def shadow(cv,cx,cy,w,h,al,dx):
  sh=Image.new('RGBA',cv.size,(0,0,0,0)); ImageDraw.Draw(sh).ellipse((cx-w/2+dx,cy-h/2,cx+w/2+dx,cy+h/2),fill=(40,20,10,al))
  cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(max(2,h/3))))
def place(cv,fn,H,anchor,pose,g=False):
  im=load(fn); k=H/im.height; im=im.resize((max(1,int(im.width*k)),int(H)),Image.LANCZOS)
  if g: im=grade(im)
  a=np.array(im)[:,:,3]; xs=np.where(a[int(im.height*0.94):]>40)[1]; fx=xs.mean() if len(xs) else im.width/2
  ax,ay=anchor
  if pose=='stand': shadow(cv,ax,ay,im.width*0.7,im.width*0.22,130,6)
  else: shadow(cv,ax,ay,im.width*0.55,im.width*0.15,110,4)
  cv.alpha_composite(im,(int(ax-fx),int(ay-im.height)))
def scene(items,g=False):
  cv=BASE.copy()
  for fn,H,anc,pose in items: place(cv,fn,H,anc,pose,g)
  return cv.convert('RGB')
CROP={'sit':(312,430,612,760),'stand':(640,410,940,740)}
cells={}
combos=[(c,p) for c in ['ely_a','ely_b','kr_a'] for p in ['45h','6h']]
for c,p in combos:
  for pose,anc,H in [('stand',ST,HS),('sit',SIT,HSIT)]:
    im=scene([(f'{GEN}/{c}_{p}_{pose}.png',H,anc,pose)]); im.save(f'{OUT}/{c}_{p}_{pose}.png')
    cells[(c,p,pose)]=im.crop(CROP[pose]).resize((600,660),Image.LANCZOS)
  # pair: both in one scene (overview)
  scene([(f'{GEN}/{c}_{p}_stand.png',HS,ST,'stand'),(f'{GEN}/{c}_{p}_sit.png',HSIT,SIT,'sit')]).save(f'{OUT}/全景_{c}_{p}_站+坐.png')
# controls / extras
m=scene([(R+'/_src/ely_master.png',HS,ST,'stand')]); m.save(f'{OUT}/ely_b_原主稿直接放入_stand.png'); cells[('ely_b','master','stand')]=m.crop(CROP['stand']).resize((600,660),Image.LANCZOS)
for c,p in [('kr_a','45h'),('ely_a','6h')]:
  g=scene([(f'{GEN}/{c}_{p}_stand.png',HS,ST,'stand'),(f'{GEN}/{c}_{p}_sit.png',HSIT,SIT,'sit')],g=True); g.save(f'{OUT}/全景_{c}_{p}_站+坐_后期调色.png')
  for pose in ['stand','sit']: cells[(c,p,pose,'g')]=g.crop(CROP[pose]).resize((600,660),Image.LANCZOS)
import pickle; pickle.dump({k:(v.tobytes(),v.size) for k,v in cells.items()},open(OUT+'/../_src/_cells.pkl','wb'))
print('ok',len(cells))
