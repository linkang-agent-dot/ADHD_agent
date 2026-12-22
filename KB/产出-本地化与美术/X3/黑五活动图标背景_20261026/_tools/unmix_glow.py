# 品红幕上的光晕件：按已知幕色反解 alpha（假设前景是金色系 F_b≈c·F_g），实体区保持不透明
import sys, numpy as np
from PIL import Image
from scipy import ndimage
def unmix(path, c=0.3):
    a=np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
    M=np.array([a[:8,:8].reshape(-1,3).mean(0)])[0]          # 实测幕色
    R,G,B=a[...,0],a[...,1],a[...,2]
    d=np.sqrt(((a-M)**2).sum(-1))
    al=np.clip((c*G - c*M[1] + M[2] - B)/(M[2]-c*M[1]),0,1)
    solid=d>170
    solid=ndimage.binary_opening(solid,iterations=2)
    al[solid]=1.0
    al[d<25]=0
    F=np.where(al[...,None]>0.02,(a-(1-al[...,None])*M)/np.maximum(al[...,None],1e-3),0)
    out=np.dstack([np.clip(F,0,255),al*255]).astype(np.uint8)
    return Image.fromarray(out,'RGBA')
if __name__=='__main__':
    im=unmix(sys.argv[1]); bb=im.getchannel('A').point(lambda v:255 if v>16 else 0).getbbox(); im=im.crop(bb)
    W,H=int(sys.argv[3]),int(sys.argv[4]); sc=min(W/im.width,H/im.height); nw,nh=round(im.width*sc),round(im.height*sc)
    q=im.convert('RGBa').resize((nw,nh),Image.LANCZOS).convert('RGBA'); cv=Image.new('RGBA',(W,H),(0,0,0,0)); cv.paste(q,((W-nw)//2,H-nh),q); cv.save(sys.argv[2],optimize=True); print(sys.argv[2],nw,nh)
