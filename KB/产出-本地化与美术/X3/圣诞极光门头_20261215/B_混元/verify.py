import bpy,sys
from pathlib import Path
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(Path(sys.argv[-1]).resolve()/'Furniture_Door_Skin16B.fbx'))
dg=bpy.context.evaluated_depsgraph_get()
scene=bpy.context.scene
o=next(i for i in scene.objects if i.type=='MESH')
me=o.data
me.calc_loop_triangles()
blocked=0
for f in me.loop_triangles:
    p=[o.matrix_world@me.vertices[i].co for i in f.vertices]
    for axis,d,c in [(0,1,.75),(0,-1,.75),(2,1,2.10),(2,-1,-.050001)]:
        r=[]
        for j,t in enumerate(p):
            s=p[j-1]
            a=d*s[axis]-c;b=d*t[axis]-c
            if (a>0)!=(b>0):r.append(s.lerp(t,a/(a-b)))
            if b<=0:r.append(t)
        p=r
    if p:blocked+=1
print('intersecting triangles',blocked)
assert not blocked
for x in [-.75,-.7,-.5,-.3,0,.3,.5,.7,.75]:
    print(x,''.join('#' if scene.ray_cast(dg,Vector((x,5,z/10)),Vector((0,-1,0)))[0] else '.' for z in range(1,26)))
print('inner lining checks')
for side in [-1,0,1]:
    for j in range(21):
        y=-1.15+j*.105
        for z in [.1,.6,1.45,2.1]:
            hit,p,n,*_=scene.ray_cast(dg,Vector((0,y,z)),Vector((side,0,0 if side else 1)))
            assert hit and (abs(abs(p.x)-.792)<.002 if side else abs(p.z-2.39)<.002)
            assert (n.x*side if side else n.z)<-.8
print('PASS')
