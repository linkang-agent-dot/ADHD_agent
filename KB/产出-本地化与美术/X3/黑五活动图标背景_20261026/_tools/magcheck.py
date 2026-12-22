import sys, numpy as np
from PIL import Image
for f in sys.argv[1:]:
    a=np.asarray(Image.open(f).convert('RGBA')).astype(int)
    R,G,B,A=a[...,0],a[...,1],a[...,2],a[...,3]
    m=(A>40)&(R>150)&(B>130)&(G<110)&(abs(R-B)<90)
    ys,xs=np.nonzero(m)
    print(f, 'magenta_px', int(m.sum()), (xs.min(),ys.min(),xs.max(),ys.max()) if m.sum() else '')
