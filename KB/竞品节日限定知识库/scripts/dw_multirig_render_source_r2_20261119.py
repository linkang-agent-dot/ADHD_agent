"""Render source-rebuilt DW GLB revisions, all meshes and exact native run."""
import bpy,json,math,sys,shutil
from pathlib import Path
from mathutils import Matrix,Vector
BASE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\dark_war_survival\march_motion\batch_20261119_multirig\source_r2')

def render(model):
    assert model not in {r['model'] for p in BASE.glob('candidate_batch_source_r2*frozen*.json') for r in json.loads(p.read_text(encoding='utf-8'))['records']},'Frozen model: use a new revision'
    folder=BASE/model;m=json.loads((folder/'source_r2_manifest.json').read_text(encoding='utf-8'));assert shutil.disk_usage('D:/').free>=5*2**30
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;fps=m['source_fps'];scene.render.fps=fps;bpy.ops.import_scene.gltf(filepath=m['glb']);roots=[o for o in scene.objects if o.parent is None];holder=bpy.data.objects.new('Exact_native_world_coordinates',None);scene.collection.objects.link(holder)
    for obj in roots:obj.parent=holder
    holder.matrix_world=Matrix(m['holder_matrix']);expected={s['source_mesh_name']+'_original_source_r2' for s in m['mesh_sources']};meshes=[o for o in scene.objects if o.type=='MESH' and o.data.name in expected];helpers=[o for o in scene.objects if o.type=='MESH' and o not in meshes];assert all(o.name.startswith('Icosphere') for o in helpers),[o.name for o in helpers]
    for o in helpers:o.hide_render=True
    assert len(meshes)==len(m['mesh_sources']),([o.name for o in meshes],expected);assert all(any(mod.type=='ARMATURE' for mod in o.modifiers) for o in meshes)
    action_ranges={a.name:list(a.frame_range) for a in bpy.data.actions};assert action_ranges and all(abs(r[0])<.001 and abs(r[1]-m['original_duration_seconds']*fps)<.001 for r in action_ranges.values())
    bodyframes=m['original_body_frames'];count=m['demonstration_frames'];track=m['track'];update=lambda t:None
    if track:
        assert track['shader_formula_eligible'];obj=next(o for o in meshes if o.data.name.startswith(track['source_mesh_name']));mat=bpy.data.materials.new('NanGua_Exact_original_UV_r2');mat.use_nodes=True;nodes=mat.node_tree.nodes;nodes.clear();links=mat.node_tree.links
        output=nodes.new('ShaderNodeOutputMaterial');emission=nodes.new('ShaderNodeEmission');texture=nodes.new('ShaderNodeTexImage');texture.image=bpy.data.images.load(track['texture_path']);texture.extension='REPEAT';uv=nodes.new('ShaderNodeTexCoord');scale=nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';st=track['main_texture_ST'];scale.inputs[1].default_value=(st['scale']['x'],st['scale']['y'],1);offset=nodes.new('ShaderNodeVectorMath');offset.operation='ADD';links.new(uv.outputs['UV'],scale.inputs[0]);links.new(scale.outputs['Vector'],offset.inputs[0]);links.new(offset.outputs['Vector'],texture.inputs['Vector']);multiply=nodes.new('ShaderNodeMixRGB');multiply.blend_type='MULTIPLY';multiply.inputs[0].default_value=1;colors=track['source_colors'];floats=track['source_floats'];color=colors['_Main_Color'];multiply.inputs[2].default_value=(color['r'],color['g'],color['b'],color['a']);links.new(texture.outputs['Color'],multiply.inputs[1]);links.new(multiply.outputs[0],emission.inputs['Color']);emission.inputs['Strength'].default_value=floats['_Brightness'];links.new(emission.outputs[0],output.inputs['Surface']);mat.use_backface_culling=floats.get('_Cull',2)==2;obj.data.materials.clear();obj.data.materials.append(mat)
        def update(t):offset.inputs[1].default_value=(st['offset']['x']+track['original_uv_speed'][0]*t,st['offset']['y']+track['original_uv_speed'][1]*t,0)
    def sample(frame):
        scene.frame_set(frame);deps=bpy.context.evaluated_depsgraph_get();vertices=[]
        for obj in meshes:
            ev=obj.evaluated_get(deps);mesh=ev.to_mesh();vertices.extend(ev.matrix_world@v.co for v in mesh.vertices);ev.to_mesh_clear()
        assert all(math.isfinite(v) for p in vertices for v in p)
        return vertices
    checks=[]
    for reference in m['expected_original_pose_bounds'][1:]:
        frame=round(reference['time']*fps);vertices=sample(frame);lo=[min(v[k] for v in vertices) for k in range(3)];hi=[max(v[k] for v in vertices) for k in range(3)];error=max(abs(v-r) for a,b in [(lo,reference['min']),(hi,reference['max'])] for v,r in zip(a,b));extent=max(reference['max'][k]-reference['min'][k] for k in range(3));assert error<max(1e-5,extent*1e-4),(model,frame,error,lo,hi,reference);checks.append({'time':reference['time'],'absolute_bounds_max_error':error})
    points=[];metrics=[];snapshots=[]
    for frame in range(bodyframes+1):
        vertices=sample(frame);points.extend(vertices);snapshots.append(vertices);metrics.append({'frame':frame,'time':frame/fps,'min':[min(v[k] for v in vertices) for k in range(3)],'max':[max(v[k] for v in vertices) for k in range(3)]})
    motion=max((a-b).length for a,b in zip(snapshots[0],snapshots[bodyframes//2]));assert motion>1e-5;endpoint=max((a-b).length for a,b in zip(snapshots[0],snapshots[-1]));low=Vector([min(p[k] for p in points) for k in range(3)]);high=Vector([max(p[k] for p in points) for k in range(3)]);center=(low+high)*.5;extent=max(high-low)
    scene.render.engine='BLENDER_EEVEE_NEXT';scene.render.resolution_x=512;scene.render.resolution_y=512;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
    if hasattr(scene.eevee,'taa_render_samples'):scene.eevee.taa_render_samples=16
    scene.world=bpy.data.worlds.new('Neutral studio');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.018,.026,.041,1);scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.8
    bpy.ops.object.camera_add(location=center+Vector((1.25,1.7,1.05))*extent);camera=bpy.context.object;camera.rotation_euler=(center-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.type='ORTHO';camera.data.ortho_scale=extent*1.65;scene.camera=camera
    for loc,power,size in [((3,-4,6),1300,5),((-4,-1,2),700,4),((1,4,5),1000,3)]:
        bpy.ops.object.light_add(type='AREA',location=center+Vector(loc)*extent*.6);obj=bpy.context.object;obj.data.energy=power*max(extent,1)**2*.15;obj.data.shape='DISK';obj.data.size=size*extent*.5;obj.rotation_euler=(center-obj.location).to_track_quat('-Z','Y').to_euler()
    scene.view_settings.view_transform='Standard';out=folder/'frames';out.mkdir(exist_ok=True);evidence={'source_revision_manifest':str(folder/'source_r2_manifest.json'),'model':model,'all_source_meshes':m['mesh_sources'],'rendered_mesh_names':[o.name for o in meshes],'source_body_frames':bodyframes,'original_duration_seconds':m['original_duration_seconds'],'demonstration_frames':count,'demonstration_seconds':count/fps,'source_fps':fps,'source_clip_id':m['original_clip_id'],'source_avatar_id':m['original_avatar_id'],'source_coordinate_checks':checks,'original_action_frame_ranges':action_ranges,'source_midpoint_mesh_motion':motion,'source_endpoint_mesh_delta':endpoint,'original_pose_frame_bounds':metrics,'full_cycle_bounds':[list(low),list(high)],'fixed_camera_native_world_positive_Z_side':True,'projection':'orthographic player-oblique fixed camera, no orbit','source_particles_and_other_FX_unrestored':True,'source_track_uv_restored':bool(track),'native_game_runtime_claimed':False}
    for frame in range(count):
        if frame%30==0:assert shutil.disk_usage('D:/').free>=5*2**30,'D below5GiB, stopped frames'
        scene.frame_set(frame%bodyframes if m['source_loop_time'] else min(frame,bodyframes));update(frame/fps);scene.render.filepath=str(out/('%04d.png'%(frame+1)));bpy.ops.render.render(write_still=True)
    (folder/'playback_evidence_source_r2.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8');print('SOURCE_R2_RENDER_DONE',model,count,flush=True)

if __name__=='__main__':render(sys.argv[sys.argv.index('--')+1])
