"""Join locally sampled vertical meridians to concentric, progressively sparser pole rings."""
import numpy as np
from geometry import strip_faces

def band(upper,lower):
    ua,u=upper
    la,l=lower
    # Pick the diagonal with the smaller angular error at each quad. The
    # right-angle directions for width, midline and underside are retained.
    end=2.*np.pi
    ax=np.append(ua,end)
    bx=np.append(la,end)
    top=np.append(u,u[0])
    base=np.append(l,l[0])
    i=j=0
    result=[]
    while i<len(u) or j<len(l):
        if j==len(l) or (i<len(u) and abs(ax[i+1]-bx[j])<abs(ax[i]-bx[j+1])):
            result.append((top[i],top[i+1],base[j]))
            i+=1
        else:
            result.append((top[i],base[j+1],base[j]))
            j+=1
    return result

def layout(angles,levels):
    n=len(angles)-1
    a=np.r_[angles,2*np.pi-np.array(angles[-2:0:-1])]
    ii=np.r_[0:n+1,n-1:0:-1]
    hs=[np.asarray(levels(i),float) for i in ii]
    size=list(map(len,hs))
    edge=np.cumsum([0]+size)
    h=[np.concatenate(hs)]
    az=[np.repeat(a,size)]
    idx=[np.repeat(ii,size)]
    inside=strip_faces(tuple(map(tuple,hs)))
    faces=inside[(inside<edge[-1]).all(1)].tolist()
    base=edge[-1]
    # center y, ring resolutions. Crown is occluded, the chin is fully modeled.
    cap=[(52.,8),(83.,16),(110.,24)]
    chin=[(243.,24),(247.8,20),(251.8,16),(254.,12),(255.4,12),(256.3,8)]
    rings=[]
    for y,k in cap+chin:
        phi=np.arange(k)*(2.*np.pi/k)
        h.append(np.full(k,y))
        az.append(phi)
        # Interpolate the h=110 orbital pattern in angle at non-meridians.
        idx.append(np.r_[0,np.full(k//2-1,1),n,np.full(k//2-1,1)])
        rings.append((phi,np.arange(base,base+k)))
        base+=k
    up=[*rings[:len(cap)],(a,edge[:-1])]
    down=[(a,edge[1:]-1),*rings[len(cap):]]
    for stack in (up,down):
        for A,B in zip(stack,stack[1:]):
            faces+=band(A,B)
    for pole,start,inc in [(base,up[0][1],-1),(base+1,down[-1][1],1)]:
        faces.extend((i,j,pole) for i,j in zip(start,np.roll(start,-inc)))
    assert len(faces)==2*base
    return np.concatenate(h),np.concatenate(az),np.concatenate(idx),np.asarray(faces,np.int32)

