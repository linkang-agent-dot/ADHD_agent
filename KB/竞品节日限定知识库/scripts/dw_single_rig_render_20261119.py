"""Blender-side exact single-rig clip application; preserve all original exported meshes."""
import bpy,hashlib,json,math,sys
from pathlib import Path
from mathutils import Vector,Matrix
SCRIPTS=Path(__file__).resolve().parent;sys.path.insert(0,str(SCRIPTS))
import render_original_march_walk as original
BASE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\dark_war_survival\march_motion\batch_20261119_single_rig')
original.BASE=BASE/'models'

def render(name,track_r2=False):
    folder=BASE/'models'/name;target,clip=original.animated_glb(folder,name)
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=clip['fps']
    bpy.ops.import_scene.gltf(filepath=str(target))
    action_ranges={a.name:list(a.frame_range) for a in bpy.data.actions}
    assert action_ranges and all(abs(r[0])<.001 and abs(r[1]-clip['duration']*clip['fps'])<.001 for r in action_ranges.values())
    roots=[o for o in scene.objects if o.parent is None];holder=bpy.data.objects.new('Presentation_Yup_to_Zup',None);scene.collection.objects.link(holder)
    for root in roots:root.parent=holder
    basis_path=BASE/'basis_probe/world_basis_fit.json'
    basis=next(r for r in json.loads(basis_path.read_text(encoding='utf-8')) if r['model']==name)
    assert basis['basis_verified'] and basis['relative_max_error']<.0001
    holder.matrix_world=Matrix(basis['matrix'])
    body_frames=round(clip['duration']*clip['fps']);track_meta=None;update_uv=lambda time:None
    if track_r2:
        from dw_track_blender_r2_20261119 import add_original_track
        track_meta,update_uv=add_original_track(name,clip,body_frames)
    meshes=[o for o in scene.objects if o.type=='MESH' and not o.name.startswith('Icosphere')]
    helpers=[o for o in scene.objects if o.type=='MESH' and o.name.startswith('Icosphere')]
    for o in helpers:o.hide_render=True
    assert meshes and any(m.type=='ARMATURE' for o in meshes for m in o.modifiers)
    scene.render.engine='BLENDER_EEVEE_NEXT';scene.render.resolution_x=512;scene.render.resolution_y=512;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
    if hasattr(scene.eevee,'taa_render_samples'):scene.eevee.taa_render_samples=16
    scene.world=bpy.data.worlds.new('Neutral studio');scene.world.use_nodes=True
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.018,.026,.041,1);scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.8
    frame_count=track_meta['combined_cycle_frames'] if track_r2 else body_frames;assert 1<frame_count<=900
    points=[];snapshots=[];metrics=[]
    for frame in range(frame_count+1):
        source_frame=(frame%body_frames if clip['source_loop_time'] else min(frame,body_frames)) if track_r2 else frame
        scene.frame_set(source_frame);update_uv(frame/clip['fps']);deps=bpy.context.evaluated_depsgraph_get();snap=[]
        for o in meshes:
            evaluated=o.evaluated_get(deps);mesh=evaluated.to_mesh();verts=[evaluated.matrix_world@v.co for v in mesh.vertices]
            points.extend(verts);snap.extend(tuple(v) for v in verts);evaluated.to_mesh_clear()
        assert all(math.isfinite(v) for xyz in snap for v in xyz)
        snapshots.append(snap);metrics.append({'frame':frame,'time':frame/clip['fps'],'min':[min(v[k] for v in snap) for k in range(3)],'max':[max(v[k] for v in snap) for k in range(3)]})
    check_frames=[1,max(1,body_frames//3),max(1,body_frames//2)]
    delta=max((Vector(a)-Vector(b)).length for index in check_frames for a,b in zip(snapshots[0],snapshots[index]));assert delta>.00001 or track_r2,('original run has no mesh movement',name,delta)
    endpoint=max((Vector(a)-Vector(b)).length for a,b in zip(snapshots[0],snapshots[-1]))
    low=Vector([min(v[k] for v in points) for k in range(3)]);high=Vector([max(v[k] for v in points) for k in range(3)]);center=(low+high)*.5;extent=max(high-low)
    bpy.ops.object.camera_add(location=center+Vector((1.25,1.7,1.05))*extent);camera=bpy.context.object
    camera.rotation_euler=(center-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.type='ORTHO';camera.data.ortho_scale=extent*1.65;scene.camera=camera
    for loc,power,size in [((3,-4,6),1300,5),((-4,-1,2),700,4),((1,4,5),1000,3)]:
        bpy.ops.object.light_add(type='AREA',location=center+Vector(loc)*extent*.6);o=bpy.context.object;o.data.energy=power*max(extent,1)**2*.15;o.data.shape='DISK';o.data.size=size*extent*.5;o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
    scene.view_settings.view_transform='Standard'
    materials=[m for o in meshes for m in o.data.materials if m];textures=sorted({n.image.name for m in materials if m.use_nodes for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image})
    assert textures,'Original albedo textures required'
    evidence={'model':name,'clip':clip['name'],'duration':clip['duration'],'source_fps':clip['fps'],'source_clip_id':clip['source_clip_id'],'source_bundle':clip['source_bundle'],'frames':frame_count,'source_meshes':[o.name for o in meshes],'excluded_importer_helpers':[o.name for o in helpers],'static_source_meshes_preserved':[o.name for o in meshes if not any(m.type=='ARMATURE' for m in o.modifiers)],'original_texture_images':textures,'mesh_vertex_delta_midframe':delta,'loop_endpoint_vertex_delta':endpoint,'imported_action_frame_ranges':action_ranges,'frame_zero_is_source_time_zero':True,'bounds':[list(low),list(high)],'camera_location':list(camera.location),'camera_rotation':list(camera.rotation_euler),'fixed_camera':True,'camera_framing':'full-cycle union of all original exported skinned AND static mesh vertices, no helper meshes','game_camera_verified':False,'original_shader_restored':False,'particle_systems_restored':False,'frame_metrics':metrics,'source_files_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [folder/(name+'.glb'),folder/'original_walk_samples.json']}}
    evidence['source_basis_fit']={k:v for k,v in basis.items() if k!='pairs'}
    evidence['source_basis_file_sha256']=hashlib.sha256(basis_path.read_bytes()).hexdigest()
    evidence['revision']='source_basis';evidence['camera_side']='front-side relative to native world +Z forward; no per-model eye-selected rotation'
    output_folder=BASE/'track_r2'/name if track_r2 else folder
    if track_r2:
        evidence['track_restoration']=track_meta;evidence['duration']=frame_count/clip['fps'];evidence['skeletal_run_duration']=clip['duration'];evidence['revision']='track_r2'
    out=output_folder/('frames' if track_r2 else 'frames_source_basis');out.mkdir(exist_ok=True)
    for frame in range(frame_count):
        source_frame=(frame%body_frames if clip['source_loop_time'] else min(frame,body_frames)) if track_r2 else frame
        scene.frame_set(source_frame);update_uv(frame/clip['fps']);scene.render.filepath=str(out/('%04d.png'%(frame+1)));bpy.ops.render.render(write_still=True)
    (output_folder/('playback_evidence.json' if track_r2 else 'playback_evidence_source_basis.json')).write_text(json.dumps(evidence,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
    print('RENDER_DONE',name,frame_count,flush=True)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:];assert 1<=len(args)<=2;render(args[0],track_r2='--track-r2' in args)
