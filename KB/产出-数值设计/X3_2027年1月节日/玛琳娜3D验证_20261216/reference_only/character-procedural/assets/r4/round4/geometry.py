"""Indexed, closed building blocks. Author units are millimetres, glTF output is in metres."""
from dataclasses import dataclass
from functools import lru_cache
import numpy as np
from scipy.interpolate import PchipInterpolator

def unit(a):
    a=np.asarray(a,dtype=float)
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-12)

def ease(x,lo,hi):
    t=np.clip((x-lo)/(hi-lo),0,1)
    return t*t*(3-2*t)

def gauss(x,mu,sigma):
    return np.exp(-.5*((x-mu)/sigma)**2)

def front_depth(part,x,y):
    """Orthographic support points on the actual triangulated surface, in author units."""
    p,q,r=part.v[part.f].transpose(1,0,2)
    a,b=q-p,r-p
    det=a[:,0]*b[:,1]-b[:,0]*a[:,1]
    keep=det>1.e-7
    p,a,b,det=p[keep],a[keep],b[keep],det[keep]
    dx,dy=x[:,None]-p[:,0],y[:,None]-p[:,1]
    u=(dx*b[:,1]-dy*b[:,0])/det
    v=(dy*a[:,0]-dx*a[:,1])/det
    valid=(u>=-1.e-6)&(v>=-1.e-6)&(u+v<=1.000001)
    return np.max(np.where(valid,p[:,2]+a[:,2]*u+b[:,2]*v,-np.inf),axis=1)

def spline(knots,n=None):
    a=np.array(knots,dtype=float)
    if n is None or n==len(a):
        return a
    return PchipInterpolator(np.arange(len(a)),a,axis=0)(np.linspace(0,len(a)-1,n))

def normals(v,f):
    a,b,c=v[f].transpose(1,0,2)
    face=unit(np.cross(b-a,c-a))
    acc=np.zeros_like(v,dtype=float)
    # Angle weighted smoothing is invariant to which diagonal triangulates a quad.
    for k in range(3):
        p,q,r=v[f[:,[k,(k+1)%3,(k+2)%3]]].transpose(1,0,2)
        ang=np.arccos(np.clip(np.sum(unit(q-p)*unit(r-p),axis=1),-1,1))
        np.add.at(acc,f[:,k],face*ang[:,None])
    return unit(acc)

@lru_cache(None)
def tube_faces(rows,cols):
    i=np.arange(cols*rows).reshape(rows,cols)
    j=np.roll(i,-1,axis=1)
    sides=np.stack((i[:-1],j[:-1],i[1:],j[:-1],j[1:],i[1:]),axis=2).reshape(-1,3)
    a=np.stack((j[0],i[0],i[0]*0+rows*cols),axis=1)
    b=np.stack((i[-1],j[-1],i[-1]*0+rows*cols+1),axis=1)
    return np.concatenate([sides,a,b]).astype(np.int32)

@lru_cache(None)
def sheet_faces(h,w):
    idx=np.arange(h*w).reshape(h,w)
    a,b,c,d=idx[:-1,:-1],idx[:-1,1:],idx[1:,:-1],idx[1:,1:]
    face=np.stack((a,b,c,b,d,c),axis=2).reshape(-1,3)
    border=np.r_[
        idx[0,:-1],idx[:-1,-1],idx[-1,:0:-1],idx[:0:-1,0]]
    nxt=np.roll(border,-1)
    edge=np.stack((nxt,border,border+h*w,nxt,border+h*w,nxt+h*w),axis=1).reshape(-1,3)
    return np.vstack((face,face[:,::-1]+w*h,edge)).astype(np.int32)

@lru_cache(None)
def patch_faces(h,w):
    """Domed visible patch, its rim and one recessed pole on the blind side."""
    n=(h-1)*(w-1)*2
    surface=sheet_faces(h,w)[:n]
    indices=np.arange(h*w).reshape(h,w)
    rim=np.r_[indices[0,:-1],indices[:-1,-1],indices[-1,:0:-1],indices[:0:-1,0]]
    return np.vstack((surface,np.column_stack((np.roll(rim,-1),rim,rim*0+h*w)))).astype(np.int32)

@lru_cache(maxsize=64)
def strip_faces(columns):
    """Triangulate meridians with local refinement instead of propagating lip loops around the skull."""
    base=np.cumsum([0]+[len(c) for c in columns])
    faces=[]
    for k,a in enumerate(columns):
        l=(k+1)%len(columns)
        b=columns[l]
        i=j=0
        while i+1<len(a) or j+1<len(b):
            u,v=base[k]+i,base[l]+j
            if j+1==len(b) or (i+1<len(a) and a[i]+a[i+1]<b[j]+b[j+1]):
                faces.append((u,v,u+1))
                i+=1
            else:
                faces.append((u,v,v+1))
                j+=1
        faces.extend(((base[l],base[k],base[-1]),(base[k+1]-1,base[l+1]-1,base[-1]+1)))
    return np.array(faces,dtype=np.int32)

@dataclass
class Part:
    name:str
    group:str
    mat:str
    semantic:int
    rig:object
    v:np.ndarray
    f:np.ndarray
    uv:np.ndarray
    custom:object=None

    def vertex_normals(self):
        n=normals(self.v,self.f)
        if self.custom is not None:
            target,mix=self.custom
            n=unit(n*(1-mix)+unit(target)*mix)
        return n

class Model:
    def __init__(self):
        self.parts=[]
        self.names=set()
        self.set_group("skull","head",1)

    def set_group(self,group,rig,semantic):
        self.group,self.rig,self.semantic=group,rig,semantic

    def add(self,name,mat,v,f,uv,rig=None,sem=None,custom=None):
        assert name not in self.names, name
        self.names.add(name)
        v=np.array(v,dtype=float).reshape(-1,3)
        f=np.asarray(f,dtype=np.int32).reshape(-1,3)
        u=np.array(uv,dtype=float).reshape(-1,2)
        assert len(v)==len(u) and np.isfinite(v).all() and np.isfinite(u).all(),name
        a,b,c=(v-v.mean(axis=0))[f].transpose(1,0,2)
        vol=np.sum(np.cross(a,b)*c)/6
        if vol<0:
            f=f[:,::-1].copy()
        part=Part(name,self.group,mat,self.semantic if sem is None else sem,
                  self.rig if rig is None else rig,v,f,np.clip(u,0,1),custom)
        self.parts.append(part)
        return part

    def tube(self,name,mat,rings,uv=None,**kw):
        """Continuous quad loops plus two watertight cap fans. UVs fold at the back."""
        rings=np.array(rings,dtype=float)
        rows,n,_=rings.shape
        v=np.vstack([rings.reshape(-1,3),rings[[0,-1]].mean(axis=1)])
        if uv is None:
            uv=np.stack(np.meshgrid(.5+.48*np.sin(np.arange(n)*2*np.pi/n),np.linspace(0,1,rows)),axis=2)
        uv=np.array(uv,dtype=float).reshape(rows,n,2)
        uv=np.vstack([uv.reshape(-1,2),uv[[0,-1]].mean(axis=1)])
        return self.add(name,mat,v,tube_faces(rows,n),uv,**kw)

    def loft(self,name,mat,sections,n=12,*,axis="y",phase=0,shape=1,warp=None,**kw):
        """Each section specifies axis, transverse center, depth center and two radii."""
        d,c,z,rx,rz=np.array(sections,dtype=float).T[:,:,None]
        a=2*np.pi*(np.arange(n)+phase)/n
        def power(t):
            return np.sign(t)*np.abs(t)**shape
        u=c+rx*power(np.sin(a))
        y=d+u*0
        depth=z+rz*power(np.cos(a))
        rings=np.stack(dict(y=(u,y,depth),x=(y,u,depth),z=(u,depth,y))[axis],axis=2)
        if warp:
            rings=warp(rings,a)
        uv=np.stack([.5+.49*np.sin(a)+y*0,1-(y-y[0])/(y[-1]-y[0])],axis=2)
        return self.tube(name,mat,rings,uv,**kw)

    def sheet(self,name,mat,grid,offset,uv=None,**kw):
        """A patch with a hidden backing, also used for piping and inset features."""
        grid=np.array(grid,dtype=float)
        rows,cols,_=grid.shape
        v=np.concatenate((grid,grid+np.asarray(offset,dtype=float)),axis=0)
        if uv is None:
            uv=np.stack(np.meshgrid(np.linspace(0,1,cols),np.linspace(0,1,rows)),axis=2)
        return self.add(name,mat,v,sheet_faces(rows,cols),np.concatenate((uv,uv)),**kw)

    def lens(self,name,mat,grid,pole,uv=None,**kw):
        """A closed convex cap with no thick wall exposed in a grazing view."""
        h,w,_=grid.shape
        if uv is None:
            uv=np.stack(np.meshgrid(np.linspace(0,1,w),np.linspace(0,1,h)),axis=2)
        return self.add(name,mat,np.vstack((grid.reshape(-1,3),pole)),patch_faces(h,w),
                        np.vstack((uv.reshape(-1,2),[.5,.5])),**kw)

    def meridians(self,name,mat,chains,coordinates,poles,**kw):
        levels=tuple(tuple(1680.-p[:,1]) for p in chains)
        if any(np.any(np.diff(h)<=0) for h in levels):
            raise ValueError("Non-monotone vertical samples on "+name)
        v=np.vstack([*chains,poles])
        return self.add(name,mat,v,strip_faces(levels),coordinates(v),**kw)

    def sweep(self,name,mat,knots,guide=(0,0,1),n=4,steps=None,blade=False,uv_range=(0.,1.),roll=0,**kw):
        """Parallel guide spline. Half widths and half thicknesses follow the centerline."""
        path=spline(knots,steps)
        mid=path[:,:3]
        t=unit(np.gradient(mid,axis=0))
        guide=np.asarray(guide,dtype=float)
        if guide.ndim==2:
            guide=spline(guide,len(mid))
        cross=unit(np.cross(t,guide))
        if np.min(np.linalg.norm(cross,axis=1))<.9:
            raise ValueError(f"guide tangent in {name}")
        front=unit(np.cross(cross,t))
        if roll:
            cross,front=cross*np.cos(roll)+front*np.sin(roll),front*np.cos(roll)-cross*np.sin(roll)
        if blade and n==5:
            xx,zz=np.array([-1,-.42,.39,1,0.]),np.array([-.06,.84,.96,-.06,-.64])
        elif blade and n==4:
            xx,zz=np.array([-1,.04,1.,0]),np.array([0,1,0,-.65])
        elif blade and n==3:
            xx,zz=np.array([-1,.06,1]),np.array([-.36,.95,-.36])
        else:
            a=np.arange(n)*2*np.pi/n
            xx,zz=np.sin(a),np.cos(a)
        rings=mid[:,None,:]+(cross*path[:,3:4])[:,None,:]*xx[None,:,None]+(
            front*path[:,4:5])[:,None,:]*zz[None,:,None]
        uv=np.stack(np.meshgrid(.5+.49*xx,np.linspace(*uv_range,len(path))),axis=2)
        obj=self.tube(name,mat,rings,uv,**kw)
        if blade:
            # Preserve sharp edges while softening highlights across the crown of a lock.
            hints=unit((front[:,None,:]*zz[None,:,None])+(.42*cross[:,None,:]*xx[None,:,None]))
            obj.custom=(np.vstack([hints.reshape(-1,3),-t[0],t[-1]]),.42)
        return obj

    def pipe(self,name,mat,points,r=2,guide=(0,0,1),n=4,**kw):
        rr=np.broadcast_to(np.asarray(r),(len(points),))
        return self.sweep(name,mat,np.column_stack((points,rr,rr)),guide,n,**kw)

    def block(self,name,mat,center,size,bevel=.12,angle=0,n=8,**kw):
        x,y,z=center
        a,b,c=np.array(size,dtype=float)/2
        d=b*bevel
        rings=[(-b,.82),(-b+d,1),(b-d,1),(b,.82)] if bevel else [(-b,1),(b,1)]
        obj=self.loft(name,mat,[(y+dy,x,z,a*s,c*s) for dy,s in rings],n,phase=.5,shape=.22,**kw)
        if angle:
            ax=obj.v[:,0]-x
            az=obj.v[:,2]-z
            obj.v[:,0]=x+ax*np.cos(angle)+az*np.sin(angle)
            obj.v[:,2]=z-ax*np.sin(angle)+az*np.cos(angle)
        return obj

def skin_for(part,joints):
    """Piecewise cubic blend across anatomical pivots, stable even in overlapping clothes."""
    indices={j["name"]:i for i,j in enumerate(joints)}
    n=len(part.v)
    ids=np.zeros((n,4),np.uint16)
    weights=np.zeros((n,4),float)
    x,y,z=part.v.T
    label=part.rig
    side="left" if part.v[:,0].mean()>0 else "right"
    if label=="axial":
        route=[("hips",0),("spine",1070),("chest",1170),("upperChest",1270),("neck",1375),("head",1446)]
        a=y
    elif label=="jacket":
        route=[("hips",0),("spine",1070),("chest",1170),("upperChest",1270)]
        a=y
    elif label=="arm":
        route=[("upperChest",0),(side+"Shoulder",65),(side+"UpperArm",128),
               (side+"LowerArm",365),(side+"Hand",580)]
        a=np.abs(x)
    elif label=="shoe":
        route=[(side+"Foot",0),(side+"Toes",146)]
        a=z
    elif label=="leg":
        route=[(side+"Foot",0),(side+"LowerLeg",126),(side+"UpperLeg",567),("hips",940)]
        a=y
    elif isinstance(label,tuple):
        # Finger chains inherit the palm at their proximal loop.
        route=[(label[0],0)]+[(b,abs(joints[indices[b]]["position_m"][0])*1000) for b in label[1:]]
        a=np.abs(x)
    else:
        ids[:,0]=indices[label]
        weights[:,0]=1
        return ids,weights
    w=np.ones((n,1))
    for b,at in route[1:]:
        radius=9 if isinstance(label,tuple) else (26 if label=="shoe" else 37 if label=="arm" else 53)
        w=np.column_stack((w,ease(a,at-radius,at+radius)))
    w[:,:-1]-=w[:,1:]
    order=np.argsort(-w,axis=1)[:,:4]
    ids[:,:order.shape[1]]=np.array([indices[b] for b,_ in route])[order]
    weights[:,:order.shape[1]]=np.take_along_axis(w,order,axis=1)
    weights/=weights.sum(axis=1,keepdims=True)
    ids[weights==0]=0
    return ids,weights
