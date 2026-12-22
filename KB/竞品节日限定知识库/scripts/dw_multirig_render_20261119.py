"""Blender-side all-skin original-run playback for source-basis-verified DW models."""
import bpy,hashlib,json,math,struct,sys
from pathlib import Path
from mathutils import Matrix,Vector
SCRIPTS=Path(__file__).resolve().parent;sys.path.insert(0,str(SCRIPTS))
from render_original_march_walk import node_matrix,original,trs,S
BASE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\dark_war_survival\march_motion\batch_20261119_multirig')

def animated_glb(folder,name):
    raw=(folder/(name+'.glb')).read_bytes();size=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+size]);offset=20+size;binary_size=struct.unpack_from('<I',raw,offset)[0];binary=bytearray(raw[offset+8:offset+8+binary_size])
    clip=json.loads((folder/'original_walk_samples.json').read_text(encoding='utf-8'));mapping={}
    for skin in clip['skin_joint_maps']:
        assert skin['matched']==skin['joint_count'] and not skin['unknown']
        for joint in skin['joint_map']:
            j=joint['node'];p=joint['original_path'];assert j not in mapping or mapping[j]==p;mapping[j]=p
    assert set(mapping)==set(j for skin in g['skins'] for j in skin['joints'])
    def accessor(values,width,kind):
        while len(binary)%4:binary.append(0)
        off=len(binary);flat=[x for row in values for x in (row if isinstance(row,list) else [row])];binary.extend(struct.pack('<'+'f'*len(flat),*flat));vi=len(g.setdefault('bufferViews',[]));g['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(flat)*4});ai=len(g.setdefault('accessors',[]));entry={'bufferView':vi,'componentType':5126,'count':len(values),'type':kind}
        if width==1:entry.update(min=[min(flat)],max=[max(flat)])
        g['accessors'].append(entry);return ai
    times=accessor([f['time'] for f in clip['frames']],1,'SCALAR');animation={'name':clip['name'],'samplers':[],'channels':[]}
    for joint,path in mapping.items():
        rest=clip['rest'][path];values={'translation':[],'rotation':[],'scale':[]};previous=None
        for frame in clip['frames']:
            pose=frame['pose'].get(path,{});assert 'e' not in pose
            t=pose.get('t',[rest['t'][k] for k in 'xyz']);q=pose.get('q',[rest['q'][k] for k in 'xyzw']);s=pose.get('s',[rest['s'][k] for k in 'xyz'])
            local=node_matrix(g['nodes'][joint])@(S@original(rest)@S).inverted()@S@trs(t,q,s)@S
            position,rotation,scale=local.decompose()
            if previous is not None and previous.dot(rotation)<0:rotation.negate()
            previous=rotation.copy();values['translation'].append(list(position));values['rotation'].append([rotation.x,rotation.y,rotation.z,rotation.w]);values['scale'].append(list(scale))
        for prop,data in values.items():
            ai=accessor(data,4 if prop=='rotation' else 3,'VEC4' if prop=='rotation' else 'VEC3');si=len(animation['samplers']);animation['samplers'].append({'input':times,'output':ai,'interpolation':'LINEAR'});animation['channels'].append({'sampler':si,'target':{'node':joint,'path':prop}})
    g['animations']=[animation];g['buffers'][0]['byteLength']=len(binary);js=json.dumps(g,separators=(',',':')).encode();js+=b' '*((-len(js))%4);binary+=b'\0'*((-len(binary))%4)
    data=struct.pack('<III',0x46546c67,2,12+8+len(js)+8+len(binary))+struct.pack('<II',len(js),0x4e4f534a)+js+struct.pack('<II',len(binary),0x004e4942)+binary
    target=folder/(name+'_original_run_multirig.glb');target.write_bytes(data);return target,clip

def render(name):
    folder=BASE/'models'/name;basis=next(r for r in json.loads((BASE/'world_basis_fit.json').read_text(encoding='utf-8')) if r['model']==name);assert basis['basis_verified'] and basis['relative_max_error']<.0001
    target,clip=animated_glb(folder,name);bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=clip['fps'];bpy.ops.import_scene.gltf(filepath=str(target))
    action_ranges={a.name:list(a.frame_range) for a in bpy.data.actions};assert action_ranges and all(abs(r[0])<.001 and abs(r[1]-clip['duration']*clip['fps'])<.001 for r in action_ranges.values())
    roots=[o for o in scene.objects if o.parent is None];holder=bpy.data.objects.new('Original_world_basis',None);scene.collection.objects.link(holder)
    for root in roots:root.parent=holder
    holder.matrix_world=Matrix(basis['matrix'])
    meshes=[o for o in scene.objects if o.type=='MESH' and not o.name.startswith('Icosphere')];helpers=[o for o in scene.objects if o.type=='MESH' and o.name.startswith('Icosphere')]
    for o in helpers:o.hide_render=True
    assert meshes and any(m.type=='ARMATURE' for o in meshes for m in o.modifiers)
    scene.render.engine='BLENDER_EEVEE_NEXT';scene.render.resolution_x=512;scene.render.resolution_y=512;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
    if hasattr(scene.eevee,'taa_render_samples'):scene.eevee.taa_render_samples=16
    scene.world=bpy.data.worlds.new('Neutral studio');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.018,.026,.041,1);scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.8
    count=round(clip['duration']*clip['fps']);assert 1<count<=180;points=[];snapshots=[];metrics=[]
    for frame in range(count+1):
        scene.frame_set(frame);deps=bpy.context.evaluated_depsgraph_get();snapshot=[]
        for o in meshes:
            ev=o.evaluated_get(deps);mesh=ev.to_mesh();vertices=[ev.matrix_world@v.co for v in mesh.vertices];points.extend(vertices);snapshot.extend(tuple(v) for v in vertices);ev.to_mesh_clear()
        assert all(math.isfinite(v) for xyz in snapshot for v in xyz);snapshots.append(snapshot)
        metrics.append({'frame':frame,'time':frame/clip['fps'],'min':[min(v[k] for v in snapshot) for k in range(3)],'max':[max(v[k] for v in snapshot) for k in range(3)]})
    delta=max((Vector(a)-Vector(b)).length for a,b in zip(snapshots[0],snapshots[count//2]));assert delta>.00001
    endpoint=max((Vector(a)-Vector(b)).length for a,b in zip(snapshots[0],snapshots[-1]));low=Vector([min(v[k] for v in points) for k in range(3)]);high=Vector([max(v[k] for v in points) for k in range(3)]);center=(low+high)*.5;extent=max(high-low)
    bpy.ops.object.camera_add(location=center+Vector((1.25,1.7,1.05))*extent);camera=bpy.context.object;camera.rotation_euler=(center-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.type='ORTHO';camera.data.ortho_scale=extent*1.65;scene.camera=camera
    for loc,power,size in [((3,-4,6),1300,5),((-4,-1,2),700,4),((1,4,5),1000,3)]:
        bpy.ops.object.light_add(type='AREA',location=center+Vector(loc)*extent*.6);o=bpy.context.object;o.data.energy=power*max(extent,1)**2*.15;o.data.shape='DISK';o.data.size=size*extent*.5;o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
    scene.view_settings.view_transform='Standard';materials=[m for o in meshes for m in o.data.materials if m];textures=sorted({n.image.name for m in materials if m.use_nodes for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image});assert textures
    evidence={'model':name,'clip':clip['name'],'duration':clip['duration'],'source_fps':clip['fps'],'source_clip_id':clip['source_clip_id'],'source_bundle':clip['source_bundle'],'source_avatar_id':clip['source_avatar_id'],'source_avatar_basis':clip['source_avatar_basis'],'frames':count,'skin_count':len(clip['skin_joint_maps']),'skin_joint_mapping':clip['skin_joint_maps'],'source_meshes':[o.name for o in meshes],'original_texture_images':textures,'excluded_importer_helpers':[o.name for o in helpers],'static_source_meshes_preserved':[o.name for o in meshes if not any(m.type=='ARMATURE' for m in o.modifiers)],'mesh_vertex_delta_midframe':delta,'loop_endpoint_vertex_delta':endpoint,'frame_metrics':metrics,'source_basis_fit':{k:v for k,v in basis.items() if k!='pairs'},'imported_action_frame_ranges':action_ranges,'frame_zero_is_source_time_zero':True,'fixed_camera':True,'camera_side':'front-side relative to native world +Z','camera_framing':'Full-cycle union of every original exported skinned AND static mesh; importer helpers excluded','bounds':[list(low),list(high)],'original_shader_restored':False,'particle_systems_restored':False,'extra_fx_animations_restored':False,'source_files_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [folder/(name+'.glb'),folder/'original_walk_samples.json']}}
    out=folder/'frames_source_basis';out.mkdir(exist_ok=True)
    for frame in range(count):scene.frame_set(frame);scene.render.filepath=str(out/('%04d.png'%(frame+1)));bpy.ops.render.render(write_still=True)
    (folder/'playback_evidence_source_basis.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8');print('MULTIRIG_RENDER_DONE',name,count,flush=True)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:];assert len(args)==1;render(args[0])
