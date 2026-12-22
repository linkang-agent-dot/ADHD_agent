"""Blender 无头渲染门头三件套（门/柱/墙），模拟 Unity 图标机位（俯 28°、正交、透明底）。
单独用: blender -b --python render_door.py -- <fbx目录> <门贴图> <墙柱贴图> <输出png> [yaw=28] [res=1024]
被别的脚本 import 时用 setup_and_render()（场景里已有模型）。
"""
import bpy, sys, math, os
from mathutils import Vector, Euler


def make_mat(name, path, alpha):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = 0.9
    b.inputs['Specular IOR Level'].default_value = 0.1
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    # 手绘贴图光影已画在图里：加一层自发光托底，避免被灯光压暗
    nt.links.new(t.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = float(os.environ.get('DOOR_EMIS', 0.55))
    if alpha:
        nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
        m.blend_method = 'CLIP'
    nt.links.new(b.outputs['BSDF'], o.inputs['Surface'])
    return m


def setup_and_render(tex_door, tex_wall, out, yaw=28, res=1024, keep_names=()):
    md = make_mat('door', tex_door, True); mw = make_mat('wall', tex_wall, False)
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    for o in meshes:
        if any(o.name.startswith(k) for k in keep_names):
            continue  # 新搭的部件保留自己的材质
        o.data.materials.clear(); o.data.materials.append(md if 'door' in o.name.lower() else mw)
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    c = (lo + hi) / 2; size = (hi - lo).length
    cam_d = bpy.data.cameras.new('cam'); cam_d.type = 'ORTHO'; cam_d.ortho_scale = size * 1.1
    cam = bpy.data.objects.new('cam', cam_d); bpy.context.scene.collection.objects.link(cam)
    pitch, yw = math.radians(28), math.radians(yaw)
    d = Vector((-math.sin(yw) * math.cos(pitch), -math.cos(yw) * math.cos(pitch), -math.sin(pitch)))
    cam.location = c - d * size * 3
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam_d.clip_end = size * 10
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = float(os.environ.get('DOOR_SUN', 2.2))
    so = bpy.data.objects.new('sun', sun); so.rotation_euler = Euler((math.radians(45), 0, math.radians(30)))
    bpy.context.scene.collection.objects.link(so)
    w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = float(os.environ.get('DOOR_AMB', 0.6))
    s = bpy.context.scene; s.world = w; s.camera = cam
    s.render.engine = 'BLENDER_EEVEE_NEXT'; s.render.film_transparent = True
    s.render.resolution_x = s.render.resolution_y = res
    s.view_settings.view_transform = 'Standard'
    s.render.filepath = out; bpy.ops.render.render(write_still=True)
    print("RENDERED", out)


if __name__ == '__main__' and '--' in sys.argv and os.path.basename(__file__) in ' '.join(sys.argv):
    a = sys.argv[sys.argv.index('--') + 1:]
    if len(a) >= 4 and a[3].lower().endswith('.png'):
        fbxdir, tex_door, tex_wall, out = a[:4]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        for f in sorted(os.listdir(fbxdir)):
            if f.lower().endswith('.fbx'):
                bpy.ops.import_scene.fbx(filepath=os.path.join(fbxdir, f))
        setup_and_render(tex_door, tex_wall, out, float(a[4]) if len(a) > 4 else 28, int(a[5]) if len(a) > 5 else 1024)
