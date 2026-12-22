import bpy
from mathutils import Vector
o=bpy.data.objects['Ship']
for z in [.1,.25,.5,.8,1,1.3,1.6,1.8,2,2.2,2.5,2.7,2.9,3.1]:
 print(z,[[round(o.ray_cast(Vector((x,sign*5,z)),Vector((0,-sign,0)))[1].y,2) for x in [0,.25,.5,.65,.75,.85,1,1.15,1.3,1.5]] for sign in (1,-1)])

