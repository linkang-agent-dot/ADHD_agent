import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,radians
D=Path(r'D:\X3\tmp\xmas26_door_B')
O=Path(__file__).resolve().parent/'成品'
def path(k,ext='.fbx'):return str(O/('Furniture_'+k+'_Skin16B'+ext))
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def export(o,k):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active=o
    o.name=o.data.name='Furniture_'+k+'_Skin16B'
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    bpy.ops.export_scene.fbx(filepath=path(k),use_selection=True,object_types={'MESH'},mesh_smooth_type='FACE',apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Z',axis_up='Y',use_mesh_modifiers=True,bake_anim=False,path_mode='STRIP')
def surface(o,k):
    mat=bpy.data.materials.new('Furniture_'+k+'_Skin16B')
    mat.use_nodes=True
    o.data.materials.clear()
    o.data.materials.append(mat)
    n=mat.node_tree.nodes
    link=mat.node_tree.links.new
    t=n.new('ShaderNodeTexImage')
    t.image=bpy.data.images.load(path(k,'.png'),check_existing=True)
    link(t.outputs[0],n.get('Principled BSDF').inputs[0])
    return mat,t
def preview(o,k):
    mat,t=surface(o,k)
    n=mat.node_tree.nodes
    link=mat.node_tree.links.new
    em=n.new('ShaderNodeEmission')
    link(t.outputs[0],em.inputs[0])
    mx=n.new('ShaderNodeMixShader')
    link(n.new('ShaderNodeNewGeometry').outputs['Backfacing'],mx.inputs[0])
    link(em.outputs[0],mx.inputs[1])
    link(n.new('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[2])
    link(mx.outputs[0],n.get('Material Output').inputs[0])
def shot(filename,a,p,scale,w,h,z):
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=5
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.world=bpy.data.worlds.new('Dusk')
    sc.world.color=(.016,.031,.068)
    sc.view_settings.view_transform='Standard'
    r=sc.render
    r.resolution_x=w;r.resolution_y=h;r.resolution_percentage=100
    cd=bpy.data.cameras.new('Review')
    cd.type='ORTHO';cd.ortho_scale=scale
    cam=bpy.data.objects.new('Review',cd)
    sc.collection.objects.link(cam)
    sc.camera=cam
    a,p=radians(a),radians(p)
    v=Vector((sin(a)*cos(p),cos(a)*cos(p),sin(p)))
    cam.location=Vector((0,0,z))+40*v
    cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
    r.filepath=str(filename)
    bpy.ops.render.render(write_still=True)
def read(k):
    bpy.ops.import_scene.fbx(filepath=path(k))
    o=next(i for i in bpy.context.selected_objects if i.type=='MESH')
    pts=[o.matrix_world@v.co for v in o.data.vertices]
    o.data.calc_loop_triangles()
    print('AUDIT',k,len(o.data.loop_triangles),[(round(min(t),5),round(max(t),5)) for t in zip(*pts)],len(o.data.materials),len(o.data.uv_layers),flush=True)
    preview(o,k if k=='Door' else 'Wall_Column')
    return o
def review():
    clear()
    door=read('Door')
    shot(O/'render_0_0.png',0,0,6.72,1536,1200,2.27)
    shot(O/'render_28_28.png',28,28,7.35,1536,1336,2.06)
    for k,loc in [('Wall',[-12.21,-6.11,6.09,12.19]),('Column',[-15.25,-9.15,-3.05,3.05,9.15,15.25])]:
        o=read(k)
        for i,x in enumerate(loc):
            part=o if not i else o.copy()
            if i:bpy.context.collection.objects.link(part)
            part.location.x=x
    shot(O/'render_tavern.png',0,28,32.6,3840,760,1.84)
    shot(D/'join.png',16,28,14,1800,820,1.93)
if __name__=='__main__':review()
