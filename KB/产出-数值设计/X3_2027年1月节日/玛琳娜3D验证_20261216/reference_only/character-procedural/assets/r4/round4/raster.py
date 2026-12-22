"""Deterministic CPU triangle rasterizer for the serialized asset. No display or renderer engine."""
from dataclasses import dataclass
import math
import numpy as np
from support import JIT_CACHE
from numba import njit
import cv2
from geometry import unit
from support import ANGLES, BG, rgb, frame, HEAD_Z_MM

cv2.setNumThreads(1)
HEAD_GROUPS=("skull","expression","hair","beret")

@dataclass
class Scene:
    vertices:np.ndarray   # mm
    normals:np.ndarray
    uv:np.ndarray
    faces:np.ndarray
    sem:np.ndarray
    material:np.ndarray
    head_count:int
    materials:list
    textures:tuple
    parts:list
    tangents:np.ndarray=None

@dataclass
class Camera:
    w:int
    h:int
    ppm:float
    yaw:float=0.
    cx:float=0.
    top:float=1702.
    perspective:float=0.
    pitch:float=0.
    head:bool=True
    y_scale:float=1.  # Only for reproducing source crops resized with non-square pixels.

    @classmethod
    def ref(cls,key,scale=1.):
        width,height,top,ppm=frame(key)
        ppm*=scale
        return cls(round(width*ppm),round(height*ppm),ppm,ANGLES[key.split("_")[1]],0,1680+top,
                   head=key.startswith("head"))

    def matrix(self):
        a,b=np.deg2rad([self.yaw,self.pitch])
        ca,sa,cb,sb=np.cos(a),np.sin(a),np.cos(b),np.sin(b)
        return np.array([[ca,0,-sa],[-sa*sb,cb,-ca*sb],[sa*cb,sb,ca*cb]],float)

    def project(self,v):
        cy=self.top-self.h/(2*self.ppm*self.y_scale)
        x,y,z=((v-[0,cy,HEAD_Z_MM if self.head else 0])@self.matrix().T).T
        r=self.ppm if not self.perspective else self.ppm*self.perspective/(self.perspective-z)
        return np.ascontiguousarray(np.stack(((x-self.cx)*r+self.w/2,self.h/2-y*r*self.y_scale,z),axis=1),dtype=np.float32)

@njit(cache=JIT_CACHE,nogil=True)
def zpass(v,f,w,h,back,dist,attributes):
    """Rasterize only front faces, or back faces of a uniformly expanded hull."""
    depth=np.full((h,w),-1.e8,np.float32)
    ids=np.full((h,w),-1,np.int32)
    bary=np.empty((h,w,2) if attributes else (1,1,2),np.float32)
    for j in range(len(f)):
        i0,i1,i2=f[j,0],f[j,1],f[j,2]
        if min(i0,i1,i2)<0 or max(i0,i1,i2)>=len(v):
            raise IndexError("Triangle index outside vertex buffer")
        x0,y0,z0=v[i0,0],v[i0,1],v[i0,2]
        x1,y1,z1=v[i1,0],v[i1,1],v[i1,2]
        x2,y2,z2=v[i2,0],v[i2,1],v[i2,2]
        ux,uy=x1-x0,y1-y0
        vx,vy=x2-x0,y2-y0
        area=ux*vy-uy*vx
        if (not back and area>=-1.e-7) or (back and area<=1.e-7):
            continue
        xlo=max(0,math.ceil(min(x0,x1,x2)))
        xhi=min(w-1,math.floor(max(x0,x1,x2)))
        ylo=max(0,math.ceil(min(y0,y1,y2)))
        yhi=min(h-1,math.floor(max(y0,y1,y2)))
        inv=1./area
        for y in range(ylo,yhi+1):
            for x in range(xlo,xhi+1):
                b=((x-x0)*vy-(y-y0)*vx)*inv
                if b<-.000001:
                    continue
                c=((y-y0)*ux-(x-x0)*uy)*inv
                a=1.-b-c
                if c<-.000001 or a<-.000001:
                    continue
                if dist>0:
                    a/=dist-z0
                    b/=dist-z1
                    c/=dist-z2
                    norm=1./(a+b+c)
                    a*=norm
                    b*=norm
                    c*=norm
                z=a*z0+b*z1+c*z2
                if z>depth[y,x]:
                    depth[y,x]=z
                    ids[y,x]=j
                    if attributes:
                        bary[y,x,0]=b
                        bary[y,x,1]=c
    return ids,depth,bary

def ids_only(vertices,faces,sem,cam,head_count,details=False):
    nv=head_count if cam.head else len(faces)
    ids,depth,_=zpass(cam.project(vertices),faces[:nv],cam.w,cam.h,False,cam.perspective,False)
    if details:
        return ids,depth
    lut=np.append(sem,np.uint8(0))
    return lut[ids]

def semantic(sc,cam):
    return ids_only(sc.vertices,sc.faces,sc.sem,cam,sc.head_count)

def tangents_for(v,n,uv,f):
    p0,p1,p2=v[f].transpose(1,0,2)
    a,b,c=uv[f].transpose(1,0,2)
    u,w=b-a,c-a
    det=u[:,0]*w[:,1]-w[:,0]*u[:,1]
    t=(p1-p0)*w[:,1:2]-(p2-p0)*u[:,1:2]
    bt=(p2-p0)*u[:,0:1]-(p1-p0)*w[:,0:1]
    t=unit(t)*np.sign(det[:,None])
    bt=unit(bt)*np.sign(det[:,None])
    acc=np.zeros_like(n)
    bit=np.zeros_like(n)
    for i in range(3):
        np.add.at(acc,f[:,i],t)
        np.add.at(bit,f[:,i],bt)
    acc-=n*np.sum(n*acc,axis=1,keepdims=True)
    fail=np.linalg.norm(acc,axis=1)<1e-5
    normal=n[fail]
    axis=np.eye(3)[np.argmin(abs(normal),axis=1)]
    acc[fail]=np.cross(axis,normal)
    t=unit(acc)
    sign=np.where(np.einsum("ij,ij->i",np.cross(n,t),bit)<0,-1.,1.)
    return np.column_stack((t,sign))

def from_model(model,pal,tex=None):
    """Pre-export modeling preview only. Verification and all final plates use read_scene()."""
    from surfaces import materials, atlas_uv, atlas
    mats=materials(pal)
    vs=[]; ns=[]; fs=[]; ss=[]; uvs=[]; ids=[]; parts=[]
    base=0
    total=0
    head=0
    for p in model.parts:
        vs.append(p.v)
        ns.append(p.vertex_normals())
        fs.append(p.f+base)
        ss.extend([p.semantic]*len(p.f))
        ids.extend([list(mats).index(p.mat)]*len(p.f))
        uvs.append(atlas_uv(p.uv,mats[p.mat]["rect"]))
        parts.append((p.name,p.group,total,len(p.f),base,len(p.v)))
        base+=len(p.v)
        total+=len(p.f)
        if p.group in HEAD_GROUPS:
            head=total
    return Scene(np.vstack(vs),np.vstack(ns),np.vstack(uvs),np.vstack(fs),np.array(ss,np.uint8),
                 np.array(ids,np.int32),head,list(mats.values()),tex or atlas(mats),parts)


def _screen_lines(proj,tri,bary):
    # Pixel distance to each triangle edge, depth-tested, including the actual diagonals.
    i,j,k=proj[tri,:2].transpose(1,0,2)
    ab,ac,bc=j-i,k-i,k-j
    area=np.abs(ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0])
    denom=np.maximum(np.stack([np.linalg.norm(q,axis=1) for q in (bc,ac,ab)],axis=1),1.e-8)
    return np.min(bary/denom,axis=1)*area

def sample_maps(maps,uv):
    """Sample pixel centers with the exporter's clamped linear magnification filter."""
    # OpenCV remap limits both dimensions to signed shorts. Group the sparse UVs in rows.
    n=len(uv)
    coords=np.empty((((n+255)//256)*256,2),np.float32)
    coords[:n]=uv*[maps[0].shape[1],maps[0].shape[0]]-.5
    coords[n:]=0.
    xy=coords.reshape(-1,256,2)
    for im in maps:
        sampled=cv2.remap(im,xy,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        yield sampled.reshape(-1,3)[:n].astype(np.float32)

def render(sc,cam,mode="toon",outline=True,background=BG,wire=0.,return_aux=False):
    """Two-tone MToon approximation. Real per-part inverted hulls, not painted screen contours."""
    nfaces=sc.head_count if cam.head else len(sc.faces)
    f=sc.faces[:nfaces]
    proj=cam.project(sc.vertices)
    ids,dep,uvb=zpass(proj,f,cam.w,cam.h,False,cam.perspective,True)
    pix=np.empty((cam.h,cam.w,3),np.uint8)
    pix[:]=rgb(background)
    m=sc.materials
    attr=lambda name: np.asarray([a[name] for a in m],dtype=np.float32)
    rgb_lut=lambda name: np.array([rgb(a[name]) for a in m],dtype=np.float32)
    clay=rgb_lut("clay")
    ink=rgb_lut("outline")
    shadow=attr("shade")
    rims=attr("rim")
    flat=attr("flat")
    if sc.tangents is None:
        sc.tangents=tangents_for(sc.vertices,sc.normals,sc.uv,sc.faces)
    attrs=np.concatenate([sc.normals,sc.uv,sc.tangents],axis=1).astype(np.float32)
    M=cam.matrix().astype(np.float32)
    yy,xx=np.nonzero(ids>=0)
    for start in range(0,len(yy),90000):
        y,x=yy[start:start+90000],xx[start:start+90000]
        face=ids[y,x]
        tri=f[face]
        b=uvb[y,x]
        coord=np.column_stack((1.-b.sum(axis=1),b))
        vert=np.einsum("ij,ijk->ik",coord,attrs[tri])
        norm=unit(vert[:,:3])
        mid=sc.material[face]
        if mode=="toon":
            tex,orm,ts=sample_maps(sc.textures,vert[:,3:5])
            ao,rough,metal=orm.T/255
            ts=ts/127.5-1
            tangent=unit(vert[:,5:8])
            bitangent=np.cross(norm,tangent)*vert[:,8:9]
            norm=unit(norm*ts[:,2:]+.62*(ts[:,:1]*tangent+ts[:,1:2]*bitangent))
        nx,ny,nz=(norm@M.T).T
        ndl=-.439*nx+.691*ny+.575*nz
        rim=(1-np.maximum(0,nz))**2
        if mode=="toon":
            # MToon shade factors are linear RGB multipliers after texture sampling.
            ramp=np.clip((ndl+.165)*9.,0.,1.)[:,None]
            ambient=.986+.042*ndl
            shade=(1-ramp)*(1-np.sqrt(shadow[mid]))*(1-flat[mid,None])
            key=np.clip(-.21*nx+.385*ny+.896*nz,0,1)**(8+70*(1-rough))
            spec=key*(1-rough)**2*(.49+.63*metal)
            # Keep the half-tone highlight on leather facets narrow and readable.
            glossy=(rough<.36)&(metal>.1)&(metal<.2)
            spec[glossy]=.28*spec[glossy]+.88*np.clip((spec[glossy]-.065)*1.1,0,.26)
            col=tex*(ambient*ao)[:,None]*(1-shade)+255*(
                rims[mid]*rim*(.6+.4*np.maximum(ny,0))+spec)[:,None]*(1-flat[mid,None])
        else:
            strength=.83+.123*ndl+.06*ny+.075*nz
            col=clay[mid]*np.maximum(.49,strength[:,None])+rim[:,None]*15
            if mode=="wire":
                col=(col*.48+[112,116,121])
        if wire:
            dist=_screen_lines(proj,tri,coord)
            opacity=np.clip(wire+.46-dist,0.,1.)[:,None]
            col=col*(1-opacity)+np.array([36,58,73])*opacity
        pix[y,x]=np.clip(col,0,255).astype(np.uint8)
    if outline:
        widths=attr("width_mm")
        widths*=1 if mode=="toon" else .36
        vm=np.zeros(len(sc.vertices),np.int32)
        vm[f.reshape(-1)]=np.repeat(sc.material[:nfaces],3)
        inflated=sc.vertices+sc.normals*widths[vm,None]
        back,bd,_=zpass(cam.project(inflated),f,cam.w,cam.h,True,cam.perspective,False)
        select=(back>=0)&(bd>dep+.055)
        mids=sc.material[back[select]]
        cols=ink[mids] if mode=="toon" else clay[mids]*.52
        pix[select]=np.where(widths[mids,None]>0,cols,pix[select])
    if return_aux:
        return pix,ids,dep
    return pix
