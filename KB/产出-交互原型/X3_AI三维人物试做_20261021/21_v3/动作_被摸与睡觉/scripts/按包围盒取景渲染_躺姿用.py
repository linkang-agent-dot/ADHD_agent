import bpy, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
src, out, nfr = a[0], a[1], int(a[2]); YAW = float(a[3]) if len(a) > 3 else -45; PIT = float(a[4]) if len(a) > 4 else 50
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=src)
arm = next(o for o in sc.objects if o.type == 'ARMATURE')
for o in list(sc.objects):
    if o.type == 'MESH' and not any(m.type == 'ARMATURE' for m in o.modifiers): bpy.data.objects.remove(o)
act = arm.animation_data.action; f0, f1 = map(int, act.frame_range)
print('RANGE', f0, f1, (f1 - f0) / 30.0)
meshes = [o for o in sc.objects if o.type == 'MESH']
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.render.resolution_x = sc.render.resolution_y = 384
sc.render.film_transparent = True
w = bpy.data.worlds.new('w'); sc.world = w; w.color = (0.6, 0.6, 0.6)
L = bpy.data.lights.new('s', 'SUN'); L.energy = 3; lo = bpy.data.objects.new('s', L); sc.collection.objects.link(lo); lo.rotation_euler = (0.6, 0.2, 0.8)
cd = bpy.data.cameras.new('c'); cd.lens = 50; cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
# floor plane
bpy.ops.mesh.primitive_plane_add(size=6); fl = bpy.context.object
m = bpy.data.materials.new('f'); m.diffuse_color = (0.8, 0.7, 0.55, 1); fl.data.materials.append(m)
dg = bpy.context.evaluated_depsgraph_get()
for i in range(nfr):
    f = f0 + (f1 - f0) * i // max(1, nfr - 1)
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in meshes:
        e = o.evaluated_get(dg); me = e.to_mesh()
        pts += [e.matrix_world @ v.co for v in list(me.vertices)[::40]]; e.to_mesh_clear()
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c = (mn + mx) / 2; r = (mx - mn).length
    fl.location = (c.x, c.y, mn.z)
    d = Vector((math.cos(math.radians(YAW)) * math.cos(math.radians(PIT)), math.sin(math.radians(YAW)) * math.cos(math.radians(PIT)), math.sin(math.radians(PIT))))
    cam.location = c + d * r * 1.6
    cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{out}_{i}.png'; bpy.ops.render.render(write_still=True)
