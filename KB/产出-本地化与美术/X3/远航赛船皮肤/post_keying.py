import sys, numpy as np
from PIL import Image
from scipy import ndimage
TARGET={1:(63,80,337,356),2:(51,68,349,356),3:(31,6,369,356)}
def key(path,bg='m'):
    a=np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
    R,G,B=a[...,0],a[...,1],a[...,2]
    if bg=='g':
        m=G-np.maximum(R,B); m=m-0.5*np.abs(R-B)
    else:
        m=np.minimum(R,B)-G            # magenta-ness
        hb=np.abs(R-B)                  # magenta has R~B
        m=m-0.5*hb
    lo,hi=60.,190.
    al=np.clip((hi-m)/(hi-lo),0,1)
    # keep only components connected to solid foreground (drop specks)
    solid=al>0.5
    lab,n=ndimage.label(solid)
    if n:
        sizes=ndimage.sum(solid,lab,range(1,n+1))
        keep=np.isin(lab,1+np.where(sizes>=max(400,sizes.max()*0.002))[0])
        keep=ndimage.binary_dilation(keep,iterations=3)
        al=al*keep
    K=np.array([0,255,0] if bg=='g' else [255,0,255],np.float32)
    A=al[...,None]
    F=np.where(A>0.02,(a-(1-A)*K)/np.maximum(A,0.02),a)
    F=np.clip(F,0,255)
    # residual despill: magenta tint on edges -> cap min(R,B) to G + small
    band=ndimage.binary_dilation(al<0.99,iterations=6)&(al>0)
    R2,G2,B2=F[...,0],F[...,1],F[...,2]
    if bg=='g':
        over=np.clip(G2-np.maximum(R2,B2),0,None); F[...,1]=np.where(band,G2-over,G2)
    else:
        over=np.clip(np.minimum(R2,B2)-G2,0,None)   # magenta cast
        F[...,2]=np.where(band,B2-over,B2)
        F[...,0]=np.where(band,R2-over,R2)
    out=np.dstack([np.clip(F,0,255),al*255]).astype(np.uint8)
    return Image.fromarray(out,'RGBA')
def fit(im,stage):
    x0,y0,x1,y1=TARGET[stage]; tw,th=x1-x0,y1-y0
    al=np.asarray(im)[...,3]; ys,xs=np.where(al>8)
    crop=im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
    s=min(tw/crop.width, th/crop.height)
    w,h=round(crop.width*s),round(crop.height*s)
    crop=crop.resize((w,h),Image.LANCZOS)
    can=Image.new('RGBA',(400,400),(0,0,0,0))
    can.alpha_composite(crop,(200-w//2, 356-h))
    return can,s
if __name__=='__main__':
    src,stage,dst=sys.argv[1],int(sys.argv[2]),sys.argv[3]
    k=key(src,sys.argv[4] if len(sys.argv)>4 else 'm'); f,s=fit(k,stage); f.save(dst)
    al=np.asarray(f)[...,3]; print(dst, 'bbox', Image.fromarray(al).point(lambda v:255 if v>8 else 0).getbbox(), 'scale',round(s,3))
