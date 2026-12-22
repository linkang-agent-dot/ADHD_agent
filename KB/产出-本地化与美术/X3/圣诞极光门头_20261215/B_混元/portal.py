import bpy,sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from scene import *
import numpy as np
clear()
bpy.ops.import_scene.fbx(filepath=str(O.parent/'_v1_实心门'/'成品'/'Furniture_Door_Skin16B.fbx'))
o=next(i for i in bpy.context.selected_objects if i.type=='MESH')
bpy.context.view_layer.objects.active=o
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
me=o.data
def ramp(x):return min(1,max(0,x))
def move(p):
    x,y,z=p
    a=abs(x)
    # Translate both gift/tree clusters clear of the new passage, taper into bays
    offset=np.interp(a,[0,.36,1.04,1.5,2.88,3.1],[0,.61,.61,.42,0,0])
    x+=math.copysign(offset*ramp((y-.60)/.26)*ramp((1.83-z)/.74),x)
    if y>.92 and a<1.06 and z<1.04:
        y+=.035*ramp((1.24-y)/.08)
    # lift wheel & arch, retain crown
    rise=np.interp(z,[0,.94,1.5,2.19,2.96,3.68,4.53],[0,0,.80,.73,.58,0,0])
    z+=rise*ramp((1.85-a)/1.12)*ramp((y-.46)/.34)*ramp((z-1.26)/.43)
    return np.array([x,y,z])
points=[move(v.co) for v in me.vertices]
vs=[];fs=[];tex=[];lookup={}
def add(poly):
    ids=[]
    for v in poly:
        key=tuple(round(float(a),6) for a in v[:3])
        if key not in lookup:
            lookup[key]=len(vs);vs.append(key)
        ids.append(lookup[key])
    for i in range(1,len(ids)-1):
        face=(ids[0],ids[i],ids[i+1])
        if len(set(face))==3:
            fs.append(face);tex.append([poly[j][3:] for j in (0,i,i+1)])
def cut(poly):
    for axis,sign,lim in [(2,1,2.48),(0,1,.883),(0,-1,.883)]:
        if min(v[axis]*sign for v in poly)>=lim:
            add(poly);return
    for axis,sign,lim in [(2,1,2.48),(0,1,.883),(0,-1,.883)]:
        outside=[];inside=[]
        for k,v in enumerate(poly):
            u=poly[k-1]
            a=u[axis]*sign-lim;b=v[axis]*sign-lim
            if (a>0)!=(b>0):
                t=u+(v-u)*a/(a-b)
                outside.append(t);inside.append(t)
            (outside if b>0 else inside).append(v)
        if len(outside)>2:add(outside)
        poly=inside
        if len(poly)<3:return
for f in me.polygons:
    tri=[]
    for i in f.loop_indices:
        u,v=me.uv_layers.active.data[i].uv
        tri.append(np.array([*points[me.loops[i].vertex_index],u*928/1024,v]))
    cut(tri)
print('CUT',len(fs))
# left to right, front +Y
N=10
def outline(rx,h,dh,y,box=False):
    path=[(-rx,y,0)]
    for i in range(N+1):
        a=i*pi/N
        x=-rx*cos(a);z=h+dh*sin(a)
        if box:
            if i in (1,N-1):x=math.copysign(rx,x)
            if 0<i<N:z=h+dh
        path.append((x,y,z))
    return path+[(rx,y,0)]
def strip(A,B,idx,reverse=False):
    for i in range(len(A)-1):
        u,v,w,h=934,idx*256+6,84,244
        if idx==1 and 0<i<len(A)-2:v+=40;h=124
        if idx==2 and 0<i<len(A)-2:v+=80;h=70
        coords=[(u,v+h),(u+w,v+h),(u+w,v),(u,v)]
        quad=[(*p,x/1024,1-y/1024) for p,(x,y) in zip((A[i],B[i],B[i+1],A[i+1]),coords)]
        add(quad[::-1] if reverse else quad)
def lip(y):return outline(.792,2.126,.264,y)
for y in [-1.204,-.084]:strip(lip(y),lip(y+1.12),1,False)
for side,y,inner in [(1,1.036,.43),(-1,-1.204,-.8)]:
    rings=[lip(y),outline(.834,2.126,.306,y+.036*side),outline(.975,2.126,.425,y+.036*side),outline(1.018,2.126,.46,y),outline(1.03,2.126,.486,y-.022*side,True),outline(1.03,2.126,.486,inner,True)]
    for j,k in enumerate([0,2,0,3,1]):
        strip(rings[j],rings[j+1],k,side<0)
print('TOTAL',len(fs))
new=bpy.data.meshes.new('Portal')
new.from_pydata(vs,[],fs)
uv=new.uv_layers.new()
for f,coords in zip(new.polygons,tex):
    for i,co in zip(f.loop_indices,coords):uv.data[i].uv=co
o.data=new
surface(o,'Door')
export(o,'Door')
clear()
read('Door')
shot(O/'render_0_0.png',0,0,6.72,1536,1200,2.27)
shot(O/'render_28_28.png',28,28,7.35,1536,1336,2.06)

