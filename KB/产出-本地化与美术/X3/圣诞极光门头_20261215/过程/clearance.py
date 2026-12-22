import bpy
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(root/'成品/Furniture_Door_Skin16.fbx'))
sc=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
def hit(x,y,z,d):
 return sc.ray_cast(dg,Vector((x,y,z)),Vector(d))
def blocked(x,z):return hit(x,5,z,(0,-1,0))[0]
nhits=[(i,j) for i in range(-75,76) for j in range(0,2100,10) if blocked(i*.01,j*.001)]
nhits.extend((i,2100) for i in range(-75,76) if blocked(i*.01,2.1))
print('CLEAR test rays:',151*211,'hits:',len(nhits),nhits[:4])
assert not nhits
for x in (0,0.3,0.5,0.7): print(f'x={x:4}', ''.join('#' if blocked(x,i/10) else '.' for i in range(22)))
o=bpy.context.scene.objects['Furniture_Door_Skin16']
z=[o.matrix_world@v.co for v in o.data.vertices]
# Strict continuous triangle bounds check in addition to ray samples.
issues=[]
for face in o.data.polygons:
 p=[z[i] for i in face.vertices]
 if max(v.z for v in p)<0 or min(v.z for v in p)>2.1 or max(v.x for v in p)<-.75 or min(v.x for v in p)>.75:continue
 issues.append(face.index)
print('TRIANGLES whose bounding boxes touch required clear volume:',len(issues),issues[:8])
for x in [-.75,-.70,0,.70,.75]:
 print('LINTEL',x, next(j/1000 for j in range(2100,2601) if blocked(x,j/1000)))
for y in [-.325,-.10,.10,.33,.53]:
 for d in (-1,1):
    for h in (.18,.5,1,1.7,2.04):
        ok,p,n,*_=hit(0,y,h,(d,0,0))
        assert ok and .79<abs(p.x)<.83 and n.x*d<-.9,(y,d,h,p,n)
 for x in [-.72,-.5,0,.5,.72]:
    ok,p,n,*_=hit(x,y,1,(0,0,1))
    assert ok and 2.1<p.z<2.4 and n.z<-.65,(y,x,p,n)
print('LINING 50 side + 25 soffit normals OK')
assert not issues

