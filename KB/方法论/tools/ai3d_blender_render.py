"""AI 生成 3D 人物的 Blender 无头渲染：转台4视角 / X3 家园同机位(俯48°偏航-45°FOV30,左上暖主光) / 动画逐帧(自动抵消根位移)，透明底；--toon 1 试描边+降饱和。用法见文件头。"""
# Blender 4.2 headless renderer for AI 3D character trials.
# usage: blender -b --python render.py -- --model X --out DIR --mode turntable|home|anim [--frames 1,10,20] [--yaw 0]
#        [--toon 1] [--height 1.54] [--res 768] [--prefix name] [--action substr] [--gif 1] [--step 2]
import bpy, sys, math, os, argparse
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser()
ap.add_argument('--model', required=True)
ap.add_argument('--out', required=True)
ap.add_argument('--mode', default='turntable')
ap.add_argument('--frames', default='')
ap.add_argument('--yaw', type=float, default=0.0)      # extra yaw (deg) on top of auto-facing
ap.add_argument('--face', type=float, default=0.0)     # model's native facing correction (deg)
ap.add_argument('--toon', type=int, default=0)
ap.add_argument('--height', type=float, default=1.54)
ap.add_argument('--res', type=int, default=768)
ap.add_argument('--prefix', default='r')
ap.add_argument('--action', default='')
ap.add_argument('--step', type=int, default=2)
ap.add_argument('--maxframes', type=int, default=48)
ap.add_argument('--inplace', type=int, default=1)
ap.add_argument('--pitch', type=float, default=48.0)
ap.add_argument('--dist', type=float, default=2.3)
ap.add_argument('--focus', default='')        # bone-name substring to frame tightly, e.g. RightHand
ap.add_argument('--fdist', type=float, default=0.45)  # camera distance (m) for --focus close-ups
ap.add_argument('--focuspt', default='')
ap.add_argument('--advance', default='')       # walk preview: 'auto' (speed from planted foot) or m/s; character moves forward, camera follows
ap.add_argument('--chair', type=int, default=0)  # 1 = add a simple seat + armrest proxy under the sitting pose (frame f0), so a resting arm does not read as floating
ap.add_argument('--floor', type=int, default=0) # 1 = checker floor so movement / foot planting is readable      # 'x,y,z' (post-normalisation, metres) when the model has no bones
a = ap.parse_args(argv)
os.makedirs(a.out, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
m = a.model
if m.lower().endswith('.fbx'):
    bpy.ops.import_scene.fbx(filepath=m, automatic_bone_orientation=True)
else:
    bpy.ops.import_scene.gltf(filepath=m)

meshes = [o for o in sc.objects if o.type == 'MESH']
arms = [o for o in sc.objects if o.type == 'ARMATURE']
# Tripo glb carries a stray 'Icosphere' (bone custom shape) -> keep only skinned meshes when any exist
skinned = [o for o in meshes if any(md.type == 'ARMATURE' for md in o.modifiers) or (o.parent and o.parent.type == 'ARMATURE')]
if skinned:
    for o in meshes:
        if o not in skinned: o.hide_render = True; o.hide_viewport = True
    meshes = skinned
# pick action
acts = list(bpy.data.actions)
print('ACTIONS', [(x.name, tuple(x.frame_range)) for x in acts])
act = None
if acts:
    cand = [x for x in acts if a.action.lower() in x.name.lower()] if a.action else acts
    act = max(cand or acts, key=lambda x: x.frame_range[1] - x.frame_range[0])
    for ar in arms:
        if ar.animation_data is None: ar.animation_data_create()
        ar.animation_data.action = act
    f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
    sc.frame_start, sc.frame_end = f0, f1
else:
    f0 = f1 = 1

# root empty for normalisation
root = bpy.data.objects.new('ROOT', None); sc.collection.objects.link(root)
for o in sc.objects:
    if o is not root and o.parent is None:
        o.parent = root

def world_bbox(frame):
    sc.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    for o in meshes:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        mw = ev.matrix_world
        for v in me.vertices:
            p = mw @ v.co
            lo = Vector(map(min, lo, p)); hi = Vector(map(max, hi, p))
        ev.to_mesh_clear()
    return lo, hi

lo, hi = world_bbox(f0)
h = hi.z - lo.z
s = a.height / h
root.scale = (s, s, s)
bpy.context.view_layer.update()
lo, hi = world_bbox(f0)
c = (lo + hi) / 2
root.location = (-c.x, -c.y, -lo.z)
bpy.context.view_layer.update()
print('NORMALISED height', a.height, 'scale', s)

# pivot for yaw: parent root to a yaw empty at origin
yawe = bpy.data.objects.new('YAW', None); sc.collection.objects.link(yawe)
root.parent = yawe

# ---- materials: toon tweak (desaturate slightly + outline)
if a.toon:
    for mat in bpy.data.materials:
        if not mat.use_nodes: continue
        nt = mat.node_tree
        bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not bsdf: continue
        bsdf.inputs['Roughness'].default_value = 0.85
        if 'Metallic' in bsdf.inputs:
            for l in list(bsdf.inputs['Metallic'].links): nt.links.remove(l)
            bsdf.inputs['Metallic'].default_value = 0.0
        if 'Specular IOR Level' in bsdf.inputs: bsdf.inputs['Specular IOR Level'].default_value = 0.2
        bc = bsdf.inputs['Base Color']
        if bc.links:
            src = bc.links[0].from_socket
            hsv = nt.nodes.new('ShaderNodeHueSaturation')
            hsv.inputs['Saturation'].default_value = 0.88
            hsv.inputs['Value'].default_value = 1.05
            nt.links.new(src, hsv.inputs['Color']); nt.links.new(hsv.outputs['Color'], bc)
    # inverted-hull outline
    om = bpy.data.materials.new('Outline'); om.use_nodes = True
    om.use_backface_culling = True
    ont = om.node_tree; ont.nodes.clear()
    em = ont.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.05, 0.035, 0.03, 1)
    out = ont.nodes.new('ShaderNodeOutputMaterial'); ont.links.new(em.outputs[0], out.inputs[0])
    for o in meshes:
        o.data.materials.append(om)
        mod = o.modifiers.new('Outline', 'SOLIDIFY')
        mod.thickness = -0.006 / max(s, 1e-6)
        mod.use_flip_normals = True; mod.use_rim = False
        mod.material_offset = len(o.data.materials) - 1
        mod.offset = 1.0

# ---- render settings
sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = a.res
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
sc.view_settings.view_transform = 'Standard'
try:
    sc.eevee.taa_render_samples = 32
    sc.eevee.use_shadows = True
except Exception: pass
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.62, 0.66, 0.78, 1); bg.inputs[1].default_value = 0.75

cam_d = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam_d.sensor_fit = 'VERTICAL'

def look(obj, target, frm):
    obj.location = frm
    obj.rotation_euler = (Vector(target) - Vector(frm)).to_track_quat('-Z', 'Y').to_euler()

def sun(direction, energy, color):
    ld = bpy.data.lights.new('Sun', 'SUN'); ld.energy = energy; ld.color = color; ld.angle = math.radians(8)
    lo_ = bpy.data.objects.new('Sun', ld); sc.collection.objects.link(lo_)
    lo_.rotation_euler = Vector(direction).to_track_quat('-Z', 'Y').to_euler()
    return lo_

H = a.height
tgt = Vector((0, 0, H * 0.5))
fs = [int(x) for x in a.frames.split(',') if x] if a.frames else [f0]

if a.mode == 'turntable':
    cam_d.type = 'ORTHO'; cam_d.ortho_scale = H * 1.12
    look(cam, tgt, (0, -10, H * 0.5))
    sun((0.5, 0.8, -0.6), 3.0, (1.0, 0.95, 0.88))
    sun((-0.6, 0.3, -0.3), 0.8, (0.8, 0.85, 1.0))
    for i, ang in enumerate([0, 90, 180, 270]):
        yawe.rotation_euler = (0, 0, math.radians(a.face + ang))
        sc.frame_set(fs[0])
        sc.render.filepath = os.path.join(a.out, f'{a.prefix}_turn_{i}.png')
        bpy.ops.render.render(write_still=True)
else:
    # X3 home camera: Unity euler (48, -45, 0), vertical FOV 30
    pitch, yawu = math.radians(a.pitch), math.radians(-45)
    du = Vector((math.sin(yawu) * math.cos(pitch), -math.sin(pitch), math.cos(yawu) * math.cos(pitch)))
    d = Vector((du.x, du.z, du.y))   # unity(x,y,z) -> blender(x,z,y)
    cam_d.angle = math.radians(30)
    dist = H * a.dist
    look(cam, tgt, tgt - d * dist)
    f = Vector((d.x, d.y, 0)).normalized(); right = Vector((f.y, -f.x, 0))
    sun(right * 0.65 + Vector((0, 0, -0.75)) + f * 0.35, 4.0, (1.0, 0.86, 0.68))   # key: from screen upper-left, warm
    sun(-right * 0.4 + Vector((0, 0, -0.5)) - f * 0.6, 0.6, (0.75, 0.82, 1.0))      # soft fill
    # face the camera (model native front assumed -Y) + extra yaw
    base = math.degrees(math.atan2(-f.x, f.y))  # rotate -Y onto -f
    yawe.rotation_euler = (0, 0, math.radians(base + a.face + a.yaw))
    if a.mode == 'anim':
        fs = list(range(f0, min(f1, f0 + a.maxframes * a.step) + 1, a.step))
    hip = None
    if arms:
        pbs = arms[0].pose.bones
        hip = next((b for b in pbs if 'hip' in b.name.lower() or 'pelvis' in b.name.lower()), pbs[0] if len(pbs) else None)
    def hip_w():
        return arms[0].matrix_world @ hip.head
    ref = None
    cam0 = cam.location.copy()
    if a.floor:
        bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
        fl = bpy.context.active_object
        fm = bpy.data.materials.new('Floor'); fm.use_nodes = True; nt = fm.node_tree
        ck = nt.nodes.new('ShaderNodeTexChecker'); ck.inputs['Scale'].default_value = 40 / 0.25 / 2
        ck.inputs['Color1'].default_value = (0.42, 0.29, 0.18, 1); ck.inputs['Color2'].default_value = (0.5, 0.36, 0.23, 1)
        tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['UV'], ck.inputs['Vector'])
        nt.links.new(ck.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
        nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.8
        fl.data.materials.append(fm)
        sc.render.film_transparent = False
    if a.chair and arms:
        pbs = arms[0].pose.bones; mw = arms[0].matrix_world
        def bn(k): return next(b for b in pbs if b.name.lower().endswith(k))
        sc.frame_set(f0); bpy.context.view_layer.update()
        hipw = mw @ hip.head
        knees = [mw @ bn('leftleg').head, mw @ bn('rightleg').head]
        seat = min(hipw.z, min(k.z for k in knees)) - 0.07 * H
        cm = bpy.data.materials.new('Chair'); cm.use_nodes = True
        cm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.55, 0.16, 0.22, 1)
        def box(cx, cy, z0, z1, sx, sy):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, cy, (z0 + z1) / 2))
            o = bpy.context.active_object; o.scale = (sx, sy, max(0.01, z1 - z0)); o.data.materials.append(cm); return o
        box(hipw.x, hipw.y, 0, seat, 0.42, 0.42)
        for side in ('lefthand', 'righthand'):
            hw = mw @ bn(side).head
            if (Vector((hw.x, hw.y)) - Vector((hipw.x, hipw.y))).length > 0.17 * H and seat + 0.05 < hw.z < seat + 0.3 * H:
                box(hw.x, hw.y, 0, hw.z - 0.03, 0.09, 0.3)
        print('CHAIR seat', round(seat, 3))
    speed = 0.0; fwd = Vector((0, 0, 0))
    if a.advance and arms:
        pbs = arms[0].pose.bones; mw = arms[0].matrix_world
        lf = next(b for b in pbs if 'leftfoot' in b.name.lower()); rf = next(b for b in pbs if 'rightfoot' in b.name.lower())
        lt = next((b for b in pbs if 'lefttoe' in b.name.lower()), None)
        sc.frame_set(f0); bpy.context.view_layer.update()
        tv = (mw @ (lt.head if lt else lf.tail)) - (mw @ lf.head); fwd = Vector((tv.x, tv.y, 0)).normalized()
        if a.advance == 'auto':
            prev = None; vs = []
            for fr in range(f0, f1 + 1):
                sc.frame_set(fr); bpy.context.view_layer.update()
                hp = mw @ hip.head
                fe = min((mw @ lf.head, 'L'), (mw @ rf.head, 'R'), key=lambda x: x[0].z)
                cur = (fe[1], (fe[0] - hp).dot(fwd))
                if prev and prev[0] == cur[0]: vs.append(prev[1] - cur[1])
                prev = cur
            vs = sorted(vs); vs = vs[len(vs) // 4: 3 * len(vs) // 4] or vs
            speed = max(0.0, sum(vs) / max(1, len(vs))) * sc.render.fps   # metres (scene units) per second
        else:
            speed = float(a.advance)
        print('ADVANCE speed (scene units/s)', round(speed, 3), 'per 1.54m body:', round(speed, 3))
    for fr in fs:
        yawe.location = (0, 0, 0)
        sc.frame_set(fr)
        if speed:
            off = fwd * speed * (fr - f0) / sc.render.fps
            yawe.location = off; cam.location = cam0 + off
            bpy.context.view_layer.update()
        if hip is not None and a.inplace and not speed:
            bpy.context.view_layer.update()
            hp = hip_w()
            if ref is None: ref = hp.copy()
            yawe.location = (ref.x - hp.x, ref.y - hp.y, 0)
            bpy.context.view_layer.update()
        if a.focus and arms:
            bpy.context.view_layer.update()
            pb = next(b for b in arms[0].pose.bones if a.focus.lower() in b.name.lower())
            mw = arms[0].matrix_world
            fp = mw @ ((pb.head + pb.tail) / 2)
            look(cam, fp, fp - d * a.fdist)
        elif a.focuspt:
            bpy.context.view_layer.update()
            fp = Vector([float(x) for x in a.focuspt.split(',')])
            look(cam, fp, fp - d * a.fdist)
        sc.render.filepath = os.path.join(a.out, f'{a.prefix}_{fr:04d}.png')
        bpy.ops.render.render(write_still=True)
print('DONE', a.out)
