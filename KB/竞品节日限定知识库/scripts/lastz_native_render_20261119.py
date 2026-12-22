"""LastZ original source CPU deformation renderer, all original body parts/submaterials."""
import bpy,hashlib,json,math,shutil,sys
from pathlib import Path
import numpy as np
from mathutils import Vector
B=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\lastz\march_motion\batch_20261119')
def render(model):
    folder=B/model;s=json.loads((folder/'source.json').read_text(encoding='utf-8'));assert hashlib.sha256(Path(s['arrays']).read_bytes()).hexdigest()==s['arrays_sha256'];a=np.load(s['arrays']);bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=s['source_sample_rate'];scene.render.engine='BLENDER_EEVEE_NEXT';scene.render.resolution_x=scene.render.resolution_y=512;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False;scene.eevee.taa_render_samples=16;scene.view_settings.view_transform='Standard';objects=[];mapped_materials=[];material_gaps=[]
    def make_material(info,uv_channel):
        nodes_mat=bpy.data.materials.new(info['name']);nodes_mat.use_nodes=True;nodes=nodes_mat.node_tree.nodes;nodes.clear();links=nodes_mat.node_tree.links;output=nodes.new('ShaderNodeOutputMaterial');props=info['data']['m_SavedProperties'];floats=dict(props['m_Floats']);colors=dict(props['m_Colors']);c=colors.get('_BaseColor',colors.get('_Color',dict(r=1,g=1,b=1,a=1)));slot=next((k for k in ['_MainTex','_BaseMap'] if k in info['textures']),None);texture=None
        if slot:
            t=info['textures'][slot];assert hashlib.sha256(Path(t['png']).read_bytes()).hexdigest()==t['png_sha256'];texture=nodes.new('ShaderNodeTexImage');texture.image=bpy.data.images.load(t['png'],check_existing=True);texture.image.colorspace_settings.name='sRGB' if t['color_space']==1 else 'Non-Color';texture.extension='REPEAT';texture.interpolation='Linear';uv=nodes.new('ShaderNodeUVMap');uv.uv_map=uv_channel;scale=nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';st=t['uv_transform'];scale.inputs[1].default_value=(st['m_Scale']['x'],st['m_Scale']['y'],1);offset=nodes.new('ShaderNodeVectorMath');offset.operation='ADD';offset.inputs[1].default_value=(st['m_Offset']['x'],st['m_Offset']['y'],0);links.new(uv.outputs[0],scale.inputs[0]);links.new(scale.outputs[0],offset.inputs[0]);links.new(offset.outputs[0],texture.inputs['Vector']);multiply=nodes.new('ShaderNodeMixRGB');multiply.blend_type='MULTIPLY';multiply.inputs[0].default_value=1;multiply.inputs[2].default_value=(c['r'],c['g'],c['b'],c['a']);links.new(texture.outputs['Color'],multiply.inputs[1]);color_socket=multiply.outputs[0]
        else:color_socket=None
        nodes_mat.use_backface_culling=floats.get('_Cullz',floats.get('_Cull',2))==2
        if info['shader']=='Survival/Unlit_Shadow':
            assert floats.get('_UV2_ON',0)==0 and floats.get('_SheetAnimationON',0)==0 and floats.get('_Fresnel_ON',0)==0 and floats.get('_MainLightOn',0)==0
            shader=nodes.new('ShaderNodeEmission');shader.inputs['Strength'].default_value=floats.get('_Intensity',1)
            if color_socket:links.new(color_socket,shader.inputs['Color'])
            else:shader.inputs['Color'].default_value=(c['r'],c['g'],c['b'],1)
            source_blend=(floats.get('_SrcBlend',1),floats.get('_DstBlend',0));assert source_blend in [(1,0),(5,10)]
            if source_blend==(5,10):
                nodes_mat.surface_render_method='DITHERED';transparent=nodes.new('ShaderNodeBsdfTransparent');mix=nodes.new('ShaderNodeMixShader');links.new(transparent.outputs[0],mix.inputs[1]);links.new(shader.outputs[0],mix.inputs[2]);alpha=nodes.new('ShaderNodeMath');alpha.operation='MULTIPLY';alpha.inputs[1].default_value=c['a'];links.new(texture.outputs['Alpha'],alpha.inputs[0]);links.new(alpha.outputs[0],mix.inputs[0]);links.new(mix.outputs[0],output.inputs['Surface'])
            else:links.new(shader.outputs[0],output.inputs['Surface'])
        else:
            assert info['shader']=='Universal Render Pipeline/Lit';shader=nodes.new('ShaderNodeBsdfPrincipled');shader.inputs['Metallic'].default_value=floats.get('_Metallic',0);shader.inputs['Roughness'].default_value=1-floats.get('_Smoothness',.5)
            if color_socket:links.new(color_socket,shader.inputs['Base Color'])
            else:shader.inputs['Base Color'].default_value=(c['r'],c['g'],c['b'],c['a'])
            links.new(shader.outputs[0],output.inputs['Surface'])
        if '_EmissionMap' in info['textures']:material_gaps.append({'material_id':info['id'],'material':info['name'],'feature':'Original EmissionMap saved+PPtr available; original Building/global-daytime branch not reconstructed in baseline preview.'})
        mapped_materials.append({'id':info['id'],'name':info['name'],'source_shader':info['shader'],'original_alpha_blend':[floats.get('_SrcBlend',1),floats.get('_DstBlend',0)],'source_uv_channel':uv_channel,'source_texture_slot':slot,'display_mapping':'Original unlit texture/Color/Intensity/ST/alpha for Survival; original Lit BaseColor/Metallic/Smoothness for2source untextured missile parts;exact original Unity custom render pipeline equivalence not asserted.'});return nodes_mat
    for p in s['parts']:
        k=p['array_index'];ps=a['positions_'+str(k)];ns=a['normals_'+str(k)];assert len(ps)==s['source_endpoint_samples'];faces=[];slots=[]
        for sub in range(p['submesh_count']):
            tris=a['triangles_'+str(k)+'_'+str(sub)];faces.extend((int(c),int(b),int(v)) for v,b,c in tris);slots.extend([sub]*len(tris))
        mesh=bpy.data.meshes.new(p['mesh_name']);mesh.from_pydata(ps[0],[],faces);mesh.update()
        for poly,slot in zip(mesh.polygons,slots):poly.use_smooth=True;poly.material_index=slot
        mesh.normals_split_custom_set_from_vertices(ns[0]);uv0=mesh.uv_layers.new(name='OriginalUV0')
        for poly in mesh.polygons:
            for li in poly.loop_indices:uv0.data[li].uv=a['uv0_'+str(k)][mesh.loops[li].vertex_index]
        obj=bpy.data.objects.new(p['mesh_name'],mesh);scene.collection.objects.link(obj);objects.append((obj,ps,ns))
        for m in p['materials']:obj.data.materials.append(make_material(m,'OriginalUV0'))
    scene.world=bpy.data.worlds.new('Uniform dark neutral');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.018,.026,.041,1);scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.8;low=Vector(np.array([r['min'] for r in s['bounds_all_source_samples']]).min(0));high=Vector(np.array([r['max'] for r in s['bounds_all_source_samples']]).max(0));center=(low+high)*.5;extent=max(high-low);bpy.ops.object.camera_add(location=center+Vector((1.25,1.7,1.05))*extent);camera=bpy.context.object;camera.rotation_euler=(center-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.type='ORTHO';camera.data.clip_start=.001;camera.data.clip_end=max(100,extent*100);scene.camera=camera;bpy.context.view_layer.update();inv=np.array(camera.matrix_world.inverted());mins=[];maxs=[]
    for obj,ps,ns in objects:
        projected=ps@inv[:3,:3].T+inv[:3,3];mins.append(projected[:,:,:2].min((0,1)));maxs.append(projected[:,:,:2].max((0,1)))
    lo=np.array(mins).min(0);hi=np.array(maxs).max(0);mid=(lo+hi)*.5;shift=camera.rotation_euler.to_matrix()@Vector((mid[0],mid[1],0));camera.location+=shift;camera.data.ortho_scale=float((hi-lo).max()*1.14);project_bounds=[((lo-mid)/camera.data.ortho_scale).tolist(),((hi-mid)/camera.data.ortho_scale).tolist()];assert max(abs(v) for b in project_bounds for v in b)<.44
    for loc,power,size in [((3,-4,6),1300,5),((-4,-1,2),700,4),((1,4,5),1000,3)]:
        bpy.ops.object.light_add(type='AREA',location=center+Vector(loc)*extent*.6);light=bpy.context.object;light.data.energy=power*max(extent,1)**2*.15;light.data.shape='DISK';light.data.size=size*extent*.5;light.rotation_euler=(center-light.location).to_track_quat('-Z','Y').to_euler()
    target=folder/'native_r1';out=target/'frames';out.mkdir(parents=True,exist_ok=True)
    for f in range(s['display_frames']):
        assert shutil.disk_usage('D:/').free>=5*2**30,'D below5GiB stop'
        for obj,ps,ns in objects:assert np.isfinite(ps[f]).all();obj.data.vertices.foreach_set('co',ps[f].reshape(-1));obj.data.update();obj.data.normals_split_custom_set_from_vertices(ns[f])
        scene.render.filepath=str(out/('%04d.png'%(f+1)));bpy.ops.render.render(write_still=True)
    e={'model':model,'revision':'lastz_native_r1','frames':s['display_frames'],'fps':s['source_sample_rate'],'source_duration_seconds':s['source_duration_seconds'],'source_endpoint_samples':s['source_endpoint_samples'],'source_clip_id':s['source_clip_id'],'source_avatar_id':s['source_avatar_id'],'source_mesh_ids':[p['mesh_id'] for p in s['parts']],'source_files_sha256':{'source.json':hashlib.sha256((folder/'source.json').read_bytes()).hexdigest(),'original_deformation.npz':s['arrays_sha256']},'source_type':s['type_raw'],'source_type_gain':s['type_gain_raw'],'source_para_gain':s['para_gain_raw'],'purchase_or_free_interpretation':'未取到，不推断','source_actor_world':s['source_actor_world'],'fixed_camera':True,'camera_location':list(camera.location),'camera_rotation':list(camera.rotation_euler),'camera_ortho_scale':camera.data.ortho_scale,'camera_framing':'Union of every actual source vertex across all parts/all samples including original endpoint;single fixed player-like oblique front-side view;no perframe recenter/no original rootmotion changes','all_source_vertex_projected_bounds_half_screen_units':project_bounds,'all_parts':len(objects),'original_material_mappings':mapped_materials,'original_material_features_pending':material_gaps,'particle_systems_restored':False,'trails_restored':False,'original_Unity_shader_equivalence':False,'source_initial_active_PS_pending':s['source_visibility']['source_initial_emitting_renderer_enabled_PS_count'],'source_initial_enabled_trail_pending':s['source_visibility']['source_initial_enabled_trail_count'],'rest_diagnostic_max':[p.get('source_rest_world_max_vertex_error',0) for p in s['parts']],'rest_or_bind_source_correction_applied':False};(target/'playback_evidence.json').write_text(json.dumps(e,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8');print('LASTZ_RENDER_DONE',model,s['display_frames'],flush=True)
if __name__=='__main__':render(sys.argv[sys.argv.index('--')+1])
