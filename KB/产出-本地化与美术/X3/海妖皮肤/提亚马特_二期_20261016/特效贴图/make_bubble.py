# 生成气泡特效贴图 T_Fx_Bubble.png（128，黑底亮边环+左上高光，RGB=A，配叠加 shader 用粒子 startColor 染色）
import numpy as np
from PIL import Image
N=128; y,x=np.mgrid[0:N,0:N]; cx=cy=(N-1)/2; r=np.hypot(x-cx,y-cy)/(N/2*0.92)
v=np.exp(-((r-0.88)/0.07)**2)+np.clip(1-r,0,1)**2*0.18+np.exp(-(((x-cx+N*0.18)**2+(y-cy+N*0.2)**2)/(2*(N*0.06)**2)))*0.95
v=np.clip(v,0,1); v[r>1.05]=0; a=(v*255).astype(np.uint8)
Image.fromarray(np.dstack([a,a,a,a]),'RGBA').save("T_Fx_Bubble.png")
