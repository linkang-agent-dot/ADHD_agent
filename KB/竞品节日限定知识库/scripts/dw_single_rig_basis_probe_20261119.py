"""Compare unanimated source GLB and exact run frame0 under explicit global-axis variants."""
import bpy,json,math,sys
from pathlib import Path
from mathutils import Vector,Matrix
BASE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\dark_war_survival\march_motion\batch_20261119_single_rig')
names=['WorldTroopSkin_Dva02','WorldTroopSkin_VehicleJinyu','WorldTroopSkin_PiJiuJie','WorldTroopSkin_GanEnJie','WorldTroopSkin_huojianche01','WorldTroopSkin_huojianche03']
fits={r['model']:r for r in json.loads((BASE/'basis_probe/world_basis_fit.json').read_text(encoding='utf-8'))}
out=BASE/'basis_probe/native';out.mkdir(exist_ok=True);rows=[]
for name in names:
    for mode in ['run0']:
        for rx in ['native']:
            bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
            source=BASE/'models'/name/(name+('_original_walk' if mode=='run0' else '')+'.glb')
            bpy.ops.import_scene.gltf(filepath=str(source));scene.frame_set(0)
            roots=[o for o in scene.objects if o.parent is None];holder=bpy.data.objects.new('AxisProbe',None);scene.collection.objects.link(holder)
            for o in roots:o.parent=holder
            assert fits[name]['basis_verified'];holder.matrix_world=Matrix(fits[name]['matrix']);bpy.context.view_layer.update()
            points=[];deps=bpy.context.evaluated_depsgraph_get()
            for o in scene.objects:
                if o.type!='MESH':continue
                if o.name.startswith('Icosphere'):o.hide_render=True;continue
                ev=o.evaluated_get(deps);mesh=ev.to_mesh();points.extend(ev.matrix_world@v.co for v in mesh.vertices);ev.to_mesh_clear()
            low=Vector([min(v[k] for v in points) for k in range(3)]);high=Vector([max(v[k] for v in points) for k in range(3)]);center=(low+high)*.5;extent=max(high-low)
            bpy.ops.object.camera_add(location=center+Vector((1.25,-1.7,1.05))*extent);camera=bpy.context.object;camera.rotation_euler=(center-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.type='ORTHO';camera.data.ortho_scale=extent*1.65;scene.camera=camera
            scene.render.engine='BLENDER_EEVEE_NEXT';scene.render.resolution_x=384;scene.render.resolution_y=384;scene.render.resolution_percentage=100
            if hasattr(scene.eevee,'taa_render_samples'):scene.eevee.taa_render_samples=8
            scene.world=bpy.data.worlds.new('Neutral');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.018,.026,.041,1);scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.8
            for loc in [(3,-4,6),(-4,-1,2),(1,4,5)]:
                bpy.ops.object.light_add(type='AREA',location=center+Vector(loc)*extent*.6);o=bpy.context.object;o.data.energy=1000*max(extent,1)**2*.15;o.data.size=3*extent;o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
            scene.view_settings.view_transform='Standard';p=out/(name+'_'+mode+'_rx'+str(rx)+'.png');scene.render.filepath=str(p);bpy.ops.render.render(write_still=True)
            rows.append({'model':name,'mode':mode,'rx':rx,'image':str(p),'bounds':[list(low),list(high)]})
(out/'rows.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
