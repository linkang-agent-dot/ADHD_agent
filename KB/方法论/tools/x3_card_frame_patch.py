# -*- coding: utf-8 -*-
"""纪念卡金框局部修补：把定稿卡上的标准饰件（如底部中心宝石托）抠出来合成到另一张卡上。
用法: python x3_card_frame_patch.py --ref 定稿卡.png --dst 待修卡.png --out 输出.png --box x0,x1,ytop [--half-width 130] [--lum 70]
  box: 饰件所在区域（x0,x1 横向范围；ytop 为距图顶的行，区域延伸到图底）。默认按 1360x2048 底部中心宝石托。
原理: 参考区域里亮度>lum 或偏红(宝石)的像素 -> 闭运算 -> 取最大连通域 -> 填洞(补回宝石暗部) -> 限中心宽度+底边条 -> 羽化后 alpha 合成。
☠ 别用「多张定稿卡逐像素一致=金框」的差分法：各卡金框是分别生成的，不逐像素一致(2026-10-10 实测只命中 4%)。
☠ 参考卡该区域背景要暗(黑裙等)，阈值才分得开；合成后务必裁底部条目检。会同时输出 680x1024 版。
"""
import argparse
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
a=argparse.ArgumentParser()
a.add_argument('--ref',required=True); a.add_argument('--dst',required=True); a.add_argument('--out',required=True)
a.add_argument('--box',default='540,820,1748'); a.add_argument('--half-width',type=int,default=130); a.add_argument('--lum',type=float,default=70)
A=a.parse_args()
x0,x1,y0=map(int,A.box.split(','))
ref=np.asarray(Image.open(A.ref).convert('RGB')).astype(np.float32)
dst=np.asarray(Image.open(A.dst).convert('RGB')).astype(np.float32)
assert ref.shape==dst.shape, (ref.shape,dst.shape)
p=ref[y0:,x0:x1]; lum=p.mean(axis=2); r,g=p[...,0],p[...,1]
m=ndimage.binary_closing((lum>A.lum)|((r>100)&(r>g*1.4)),iterations=3)
lab,n=ndimage.label(m); m=lab==(1+int(np.argmax(ndimage.sum(m,lab,range(1,n+1)))))
m=ndimage.binary_fill_holes(m)
yy,xx=np.mgrid[0:m.shape[0],0:m.shape[1]]
m=ndimage.binary_dilation(m&((np.abs(xx-(x1-x0)/2)<A.half_width)|(yy>m.shape[0]-60)),iterations=2)
mk=np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32)/255
out=dst.copy(); out[y0:,x0:x1]=dst[y0:,x0:x1]*(1-mk[...,None])+p*mk[...,None]
o=Image.fromarray(out.clip(0,255).astype(np.uint8)); o.save(A.out)
if o.size==(1360,2048): o.resize((680,1024),Image.LANCZOS).save(A.out.replace('1360x2048','680x1024'))
print('ok',A.out)
