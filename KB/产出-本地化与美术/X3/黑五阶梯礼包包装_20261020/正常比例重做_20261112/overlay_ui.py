# 把关键帧按游戏实际方式（ScaleAndCrop：按高铺满 1920、水平居中裁）放进 returnskin 截图，叠上 UI
import sys
from PIL import Image, ImageFilter, ImageDraw
import numpy as np
SS=r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\功能总览_20261111\media\shots_1112\returnskin.png'
s=Image.open(SS).convert('RGB'); S=np.asarray(s).astype(int)
def place(img):
    img=img.convert('RGB'); W=round(img.width*1920/img.height); g=img.resize((W,1920),Image.LANCZOS)
    x0=(W-1080)//2; return g.crop((x0,0,x0+1080,1920))
old=[np.asarray(place(Image.open(f'old_{t}.png'))).astype(int) for t in range(5)]
d=np.min([np.abs(o-S).sum(2) for o in old],axis=0)
dm=Image.fromarray(((d>60)*255).astype('uint8'))
M=Image.new('L',(1080,1920),0)
# A 礼包柱+价格：差分掩码开运算去掉人物细线，只取 y>520
op=dm.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(13))
a=np.asarray(op).copy(); a[:520]=0; M=Image.fromarray(np.maximum(np.asarray(M),a))
m=np.asarray(M).copy()
R,G,B=S[...,0],S[...,1],S[...,2]; br=S.mean(2)
def box(x0,y0,x1,y1,cond):
    sub=np.zeros_like(m); sub[y0:y1,x0:x1]=cond[y0:y1,x0:x1]*255; return sub
title=(br>150)|((R>90)&(B>110)&(G<100))
m=np.maximum(m,box(95,290,990,415,title))
m=np.maximum(m,box(325,455,765,510,br>190))
m=np.maximum(m,box(95,500,232,548,br>170))
M=Image.fromarray(m.astype('uint8')).filter(ImageFilter.MaxFilter(5))
dr=ImageDraw.Draw(M)
dr.ellipse((102,425,218,541),fill=255)   # 互动预览
dr.ellipse((872,203,980,311),fill=255)   # 关闭
dr.rectangle((10,322,77,388),fill=255)   # 隐藏UI开关
M=M.filter(ImageFilter.GaussianBlur(1.2))
def compose(bg_path,out):
    bg=place(Image.open(bg_path)); r=Image.composite(s,bg,M); r.save(out); return r
if __name__=='__main__':
    compose(sys.argv[1],sys.argv[2])
