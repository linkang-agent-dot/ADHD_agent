# Blender 4.2 无头建模：黑金海兽金冠。用法: blender -b --python build_crown.py -- <out_dir>
# 贴图走 64x64 调色板（每个部件 UV 塌缩到一个色块），进 Unity 后用海兽同款 Kraken shader，光照一致。
import bpy, bmesh, math, sys, os
out = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
PAL = {"gold":(0.25,0.25), "black":(0.75,0.25), "gem":(0.25,0.75), "hi":(0.75,0.75)}
def uv_to(obj, cell):
    u,v = PAL[cell]; me=obj.data
    if not me.uv_layers: me.uv_layers.new()
    for l in me.uv_layers.active.data: l.uv=(u,v)
parts=[]
def add(o, cell): uv_to(o, cell); parts.append(o)
R, H = 0.22, 0.07
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=R, depth=H, location=(0,0,H/2)); band=bpy.context.object
# 掏空成环：内圈缩
bpy.ops.object.mode_set(mode='EDIT'); bm=bmesh.from_edit_mesh(band.data)
caps=[f for f in bm.faces if abs(f.normal.z)>0.9]; bmesh.ops.delete(bm, geom=caps, context='FACES_ONLY')
bmesh.update_edit_mesh(band.data); bpy.ops.object.mode_set(mode='OBJECT')
band.modifiers.new("s","SOLIDIFY").thickness=0.03; bpy.ops.object.modifier_apply(modifier="s")
add(band,"black")
bpy.ops.mesh.primitive_torus_add(major_radius=R+0.005, minor_radius=0.012, location=(0,0,H)); add(bpy.context.object,"hi")
bpy.ops.mesh.primitive_torus_add(major_radius=R+0.005, minor_radius=0.010, location=(0,0,0)); add(bpy.context.object,"gold")
N=7
for i in range(N):
    a = math.pi/2 + 2*math.pi*i/N   # i=0 在正前方(+Y)
    front = (i==0); h = 0.20 if front else (0.14 if i in (1,N-1) else 0.11)
    x,y = R*math.cos(a), R*math.sin(a)
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.035 if front else 0.028, radius2=0, depth=h, location=(x,y,H+h/2))
    c=bpy.context.object; c.rotation_euler=(0,0,a); add(c,"gold")
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.016 if not front else 0.022, location=(x*1.0,y*1.0,H+h+0.01)); add(bpy.context.object,"hi")
# 正前宝石
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.035, location=(0,R+0.02,H*0.55)); g=bpy.context.object; g.scale=(1,0.6,1.25); add(g,"gem")
bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.join(); crown=bpy.context.object; crown.name="Crown_SeaDragon3"
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.ops.object.shade_flat()
# 调色板贴图
img=bpy.data.images.new("crown_palette",64,64); px=[0.0]*(64*64*4)
cols={"gold":(0.93,0.70,0.25),"black":(0.07,0.06,0.05),"gem":(1.0,0.55,0.10),"hi":(1.0,0.88,0.55)}
for name,(u,v) in PAL.items():
    r,g_,b=cols[name]; x0=int((u-0.25)*64); y0=int((v-0.25)*64)
    for yy in range(y0,y0+32):
        for xx in range(x0,x0+32):
            k=(yy*64+xx)*4; px[k:k+4]=[r,g_,b,1.0]
img.pixels=px; img.filepath_raw=os.path.join(out,"T_Crown_SeaDragon3_palette.png"); img.file_format='PNG'; img.save()
mat=bpy.data.materials.new("M_Crown"); mat.use_nodes=True; bsdf=mat.node_tree.nodes["Principled BSDF"]
tex=mat.node_tree.nodes.new("ShaderNodeTexImage"); tex.image=img; tex.interpolation='Closest'
mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"]); bsdf.inputs["Metallic"].default_value=0.9; bsdf.inputs["Roughness"].default_value=0.3
crown.data.materials.append(mat)
print("TRIS", sum(len(p.vertices)-2 for p in crown.data.polygons))
bpy.ops.export_scene.fbx(filepath=os.path.join(out,"Crown_SeaDragon3.fbx"), use_selection=True, apply_unit_scale=True, bake_space_transform=True, axis_forward='-Z', axis_up='Y', path_mode='COPY')
# 预览渲染
bpy.ops.object.camera_add(location=(0.55,0.75,0.45)); cam=bpy.context.object
d=crown.location; import mathutils
cam.rotation_euler=(mathutils.Vector((0,0,0.1))-cam.location).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=cam
bpy.ops.object.light_add(type='SUN', location=(1,1,2)); bpy.context.object.data.energy=4
w=bpy.data.worlds.new("w"); w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(0.1,0.3,0.4,1); bpy.context.scene.world=w
sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE_NEXT'; sc.render.resolution_x=sc.render.resolution_y=640
sc.render.filepath=os.path.join(out,"crown_preview.png"); bpy.ops.render.render(write_still=True)
print("DONE")
