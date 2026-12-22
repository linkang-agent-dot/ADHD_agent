import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];D=R/'成品';W=R/'过程'
bpy.ops.wm.read_factory_settings(use_empty=True)
stats={}
for f in D.glob('*.fbx'):
 bpy.ops.import_scene.fbx(filepath=str(f))
 o=bpy.context.scene.objects[f.stem];m=o.data
 m.calc_loop_triangles()
 points=[o.matrix_world@v.co for v in m.vertices]
 bounds=[[round(op(v[i] for v in points),5) for i in range(3)] for op in [min,max]]
 a,b=bounds
 stats[f.stem]=dict(name=o.name,mesh=m.name,mat=[ma.name for ma in m.materials],tri=len(m.loop_triangles),bbox=bounds,uv=len(m.uv_layers),flat=sum(1 for f in m.polygons if f.area<1e-10))
 part=f.stem.split('_')[1];print('ROUNDTRIP',stats[f.stem])
 assert len(m.uv_layers)==1 and len(m.materials)==1 and m.name==o.name and abs(a[2])<.00001
 assert all(-.0001<=t<=1.0001 for v in m.uv_layers.active.data for t in v.uv)
 assert len(m.loop_triangles)<={'Door':6000,'Wall':600,'Column':800}[part]
 if part=='Door':assert max(abs(a[0]),b[0])<=3.1 and a[1]>=-1.25 and b[1]<=1.25 and b[2]<=4.54
 if part=='Column':assert a[:2]==[-.52,-.52] and b==[.52,.52,2.26]
 if part=='Wall':assert a[:2]==[-3.04,-.25] and b==[3.06,.25,2.]
(W/'probe.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),'utf8')
bpy.ops.wm.open_mainfile(filepath=str(D/'Skin16.blend'))
assert len([o for o in bpy.context.scene.objects if o.type=='MESH'])==3
pics=[im for im in bpy.data.images if im.source=='FILE' and im.packed_file]
print('BLEND',[(im.name,tuple(im.size)) for im in pics])
assert len(pics)==2
