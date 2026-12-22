# Blender 4.2 无头建模：黑金海兽颈环（黑环＋金铆钉＋前挂发光琥珀宝石）。用法: blender -b --python build_collar.py -- <out_dir>
# 调色板 64x64 四格：gold/black/gem/hi；另出 emission 贴图(只有 gem 格亮)，Unity 里当 _EmissionMap 让宝石发光。
import bpy, math, sys, os, mathutils
out = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
PAL = {"gold":(0.25,0.25), "black":(0.75,0.25), "gem":(0.25,0.75), "hi":(0.75,0.75)}
parts=[]
def add(o, cell):
    me=o.data; me.uv_layers.new() if not me.uv_layers else None
    for l in me.uv_layers.active.data: l.uv=PAL[cell]
    parts.append(o)
R=0.34
bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=0.055, major_segments=32, minor_segments=8); t=bpy.context.object; t.scale=(1,1,0.8); add(t,"black")
for z in (0.04,-0.04):
    bpy.ops.mesh.primitive_torus_add(major_radius=R+0.02, minor_radius=0.012, major_segments=32, minor_segments=6, location=(0,0,z)); add(bpy.context.object,"gold")
N=10
for i in range(N):
    a=2*math.pi*i/N
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.025, depth=0.07, location=((R+0.06)*math.cos(a),(R+0.06)*math.sin(a),0))
    c=bpy.context.object; c.rotation_euler=(0,math.pi/2,0); c.rotation_euler.rotate(mathutils.Euler((0,0,a))); add(c,"hi")
# 前挂吊坠：金托＋宝石（前方 = +Y）
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.09, depth=0.03, location=(0,R+0.09,-0.06)); p=bpy.context.object; p.rotation_euler=(math.pi/2,0,0); add(p,"gold")
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.07, location=(0,R+0.115,-0.06)); g=bpy.context.object; g.scale=(1,0.55,1.2); add(g,"gem")
bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.join(); col=bpy.context.object; col.name="Collar_SeaDragon3"
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.shade_flat()
def palette(name, cols):
    img=bpy.data.images.new(name,64,64); px=[0.0]*(64*64*4)
    for k,(u,v) in PAL.items():
        r,g_,b=cols.get(k,(0,0,0)); x0=int((u-0.25)*64); y0=int((v-0.25)*64)
        for yy in range(y0,y0+32):
            for xx in range(x0,x0+32): i=(yy*64+xx)*4; px[i:i+4]=[r,g_,b,1.0]
    img.pixels=px; img.filepath_raw=os.path.join(out,name+".png"); img.file_format='PNG'; img.save(); return img
img=palette("T_Collar_SeaDragon3_D",{"gold":(0.93,0.70,0.25),"black":(0.05,0.045,0.04),"gem":(1.0,0.55,0.10),"hi":(1.0,0.88,0.55)})
palette("T_Collar_SeaDragon3_Emis",{"gem":(1.0,0.6,0.15)})
mat=bpy.data.materials.new("M_Collar"); mat.use_nodes=True; tex=mat.node_tree.nodes.new("ShaderNodeTexImage"); tex.image=img; tex.interpolation='Closest'
mat.node_tree.links.new(tex.outputs["Color"], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"]); col.data.materials.append(mat)
print("TRIS", sum(len(p.vertices)-2 for p in col.data.polygons))
bpy.ops.export_scene.fbx(filepath=os.path.join(out,"Collar_SeaDragon3.fbx"), use_selection=True, apply_unit_scale=True, bake_space_transform=True, axis_forward='-Z', axis_up='Y')
print("DONE")
