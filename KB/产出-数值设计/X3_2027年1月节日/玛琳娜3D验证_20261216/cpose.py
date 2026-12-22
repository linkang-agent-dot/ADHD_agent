import bpy as b,os,sys
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True);b.ops.import_scene.gltf(filepath=os.path.abspath('C_Meshy/C_0_result_0.glb'))
o=next(i for i in b.context.scene.objects if i.type=='ARMATURE');o.animation_data_clear();b.context.view_layer.update()
for bn in o.pose.bones:
 bn.matrix_basis.identity()
b.context.view_layer.update()
for bn in o.pose.bones:
 if bn.name.startswith('Left'):continue
 print(bn.name,' '.join('%.3f'%i for i in (o.matrix_world@bn.head)),' '.join('%.3f'%i for i in (o.matrix_world@bn.tail)))
