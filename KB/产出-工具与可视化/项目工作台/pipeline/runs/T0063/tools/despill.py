import sys
import numpy as np
from PIL import Image
src,dst=sys.argv[1],sys.argv[2]
a=np.array(Image.open(src).convert('RGBA')).astype(np.int16)
r,g,b,al=a[...,0],a[...,1],a[...,2],a[...,3]
m=np.maximum(r,b)
spill=(g>m)&(al>0)
a[...,1]=np.where(spill,m,g)
a[...,3]=np.where(al<12,0,al)  # 清掉极淡的残影
Image.fromarray(a.astype(np.uint8)).save(dst)
print(dst,'despilled px',int(spill.sum()))
