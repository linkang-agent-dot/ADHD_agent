import sys,glob,numpy as np
from PIL import Image
fs=sorted(glob.glob(sys.argv[1]+'/*.jpg'))
prev=None;out=[]
for i,f in enumerate(fs):
    a=np.asarray(Image.open(f).convert('L'),dtype=np.float32)
    t=i/10
    s=a.std()
    d=None
    if prev is not None: d=float(np.abs(a-prev).mean())
    out.append((t,s,d)); prev=a
low=[(t,s) for t,s,d in out if s<15]
print('low-std frames:',low[:40])
big=[(round(t,1),round(d,1)) for t,s,d in out if d is not None and d>25]
print('big diffs (>25):',big)
