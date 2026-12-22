from PIL import Image; import numpy as np, glob, os
import sys; M=sys.argv[1]  # 用法: python verify.py <worktree>\client\Assets\Res\UI\Spirits\Club\images\mask
bad=0
for d in sorted(glob.glob("batch/*")):
    name=os.path.basename(d)
    n=np.array(Image.open(os.path.join(M,name+"_mask.png")).convert("RGB")); o=np.array(Image.open(os.path.join(d,"old.png")).convert("RGB"))
    cols=set(map(tuple,n.reshape(-1,3))); same=((n.sum(2)>0)==(o.sum(2)>0)).all()
    ok=cols<={(0,0,0),(255,0,0),(0,255,0),(0,0,255)} and same
    bad+=not ok; print(name,n.shape,len(cols),"silhouette_same",same)
print("BAD",bad)
