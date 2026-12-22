"""Restore2exact source rigid meshes and native Fresnel/UV material equations."""
import bpy,json,hashlib
from pathlib import Path
from mathutils import Matrix,Vector
from render_original_march_walk import original,S,trs
B=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\dark_war_survival\march_motion\batch_20261119_single_rig\four_transform')
def add_original_train_fx(name,clip,body_frames):
    assert name=='WorldTroopSkin_Huochetou' and clip['source_loop_time'] and body_frames==60
    data=json.loads((B/'fx_cpu_20261119/render_inputs.json').read_text(encoding='utf-8'));basis=next(r for r in json.loads((B/'basis_probe/world_basis_fit.json').read_text(encoding='utf-8')) if r['model']==name);actor_name=basis['source_transform_actor_chain'][-1]['name'];updates=[];restored=[]
    for src in data['nodes']:
        chain=list(reversed(src['ancestor_chain']));assert not any(c['type'] in ['Animation','ParticleSystem'] for n in chain for c in n['components']);assert sum(n['name']==actor_name for n in chain)==1
        vertices=[S@Vector(v) for v in src['mesh']['vertices']];mesh=bpy.data.meshes.new(src['name']+'_native_fresnel_r1');mesh.from_pydata(vertices,[],[(c,b,a) for a,b,c in src['mesh']['triangles']]);mesh.update()
        normals=[(S.to_3x3()@Vector(n)).normalized() for n in src['mesh']['normals']];assert len(normals)==len(vertices)
        for p in mesh.polygons:p.use_smooth=True
        mesh.normals_split_custom_set_from_vertices(normals);obj=bpy.data.objects.new(src['name']+'_native_fresnel_r1',mesh);bpy.context.scene.collection.objects.link(obj)
        uv_layer=mesh.uv_layers.new(name='OriginalUV0')
        for p in mesh.polygons:
            for li in p.loop_indices:uv_layer.data[li].uv=src['mesh']['uv0'][mesh.loops[li].vertex_index]
        assert not src['mesh']['colors'],'Only original absent-color default-white input handled'
        source_mat=src['materials'][0]['data'];floats=dict(source_mat['m_SavedProperties']['m_Floats']);colors=dict(source_mat['m_SavedProperties']['m_Colors']);texenv=dict(source_mat['m_SavedProperties']['m_TexEnvs']);assert source_mat['m_ValidKeywords']==[] and floats['_SrcBlend0']==floats['_DstBlend0']==1
        mat=bpy.data.materials.new(source_mat['m_Name']+'_source_fresnel_r1');mat.use_nodes=True;mat.use_backface_culling=True;mat.surface_render_method='DITHERED';nodes=mat.node_tree.nodes;nodes.clear();links=mat.node_tree.links
        def math_(op,a,b=None):
            n=nodes.new('ShaderNodeMath');n.operation=op
            for i,value in enumerate([a,b] if b is not None else [a]):
                if isinstance(value,bpy.types.NodeSocket):links.new(value,n.inputs[i])
                else:n.inputs[i].default_value=value
            return n.outputs[0]
        geom=nodes.new('ShaderNodeNewGeometry');cam=nodes.new('ShaderNodeCombineXYZ');difference=nodes.new('ShaderNodeVectorMath');difference.operation='SUBTRACT';links.new(cam.outputs[0],difference.inputs[0]);links.new(geom.outputs['Position'],difference.inputs[1]);view=nodes.new('ShaderNodeVectorMath');view.operation='NORMALIZE';links.new(difference.outputs['Vector'],view.inputs[0]);dot=nodes.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';links.new(geom.outputs['Normal'],dot.inputs[0]);links.new(view.outputs['Vector'],dot.inputs[1])
        d=dot.outputs['Value'];one_minus=math_('SUBTRACT',1,d);base=math_('ADD',one_minus,math_('MULTIPLY',floats['_OneMinusFre_ON'],math_('SUBTRACT',d,one_minus)));base=math_('MAXIMUM',base,1e-4);fres=math_('ADD',math_('MULTIPLY',floats['_Fresnel_Scale'],math_('POWER',base,floats['_Fresnel_Power'])),floats['_Fresnel_Bias']);fres=math_('DIVIDE',math_('SUBTRACT',fres,floats['_Smoothstep_Min']),floats['_Smoothstep_Max']-floats['_Smoothstep_Min']);fres=math_('MINIMUM',math_('MAXIMUM',fres,0),1);smooth=math_('MULTIPLY',math_('MULTIPLY',fres,fres),math_('SUBTRACT',3,math_('MULTIPLY',2,fres)))
        uvnode=nodes.new('ShaderNodeTexCoord');samplers={};uv_offsets={}
        for prop in ['_Mask','_Texture']:
            info=src['resolved_textures'][prop];assert info['texture_settings']['m_WrapU']==info['texture_settings']['m_WrapV']==0;texture=nodes.new('ShaderNodeTexImage');texture.image=bpy.data.images.load(info['decoded_png'],check_existing=True);texture.image.colorspace_settings.name='sRGB' if info['color_space']==1 else 'Non-Color';texture.extension='REPEAT';texture.interpolation='Linear';st=texenv[prop];scale=nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(st['m_Scale']['x'],st['m_Scale']['y'],1);links.new(uvnode.outputs['UV'],scale.inputs[0]);off=nodes.new('ShaderNodeVectorMath');off.operation='ADD';links.new(scale.outputs['Vector'],off.inputs[0]);links.new(off.outputs['Vector'],texture.inputs['Vector']);sep=nodes.new('ShaderNodeSeparateColor');sep.mode='RGB';links.new(texture.outputs['Color'],sep.inputs[0]);samplers[prop]=sep.outputs[0];uv_offsets[prop]=off
        c=colors['_Color'];factor=math_('MULTIPLY',smooth,samplers['_Mask']);factor=math_('MULTIPLY',factor,samplers['_Texture']);factor=math_('MULTIPLY',factor,floats['_Texture_Intensity']*floats['_Alpha']*c['a']);emission=nodes.new('ShaderNodeEmission');emission.inputs['Color'].default_value=(c['r'],c['g'],c['b'],1);links.new(factor,emission.inputs['Strength']);transparent=nodes.new('ShaderNodeBsdfTransparent');add=nodes.new('ShaderNodeAddShader');links.new(transparent.outputs[0],add.inputs[0]);links.new(emission.outputs[0],add.inputs[1]);out=nodes.new('ShaderNodeOutputMaterial');links.new(add.outputs[0],out.inputs['Surface']);obj.data.materials.append(mat)
        def update(time,offsets=uv_offsets,env=texenv,values=floats,camera_node=cam,source_chain=chain,source_obj=obj):
            frame=int(round(time*clip['fps']))%body_frames;pose=clip['frames'][frame]['pose'];world=Matrix.Identity(4);relative=None
            for node in source_chain:
                if node['name']==actor_name:relative=''
                elif relative is not None:relative=(relative+'/'+node['name']).lstrip('/')
                p=pose.get(relative,{}) if relative is not None else {};local=trs(p.get('t',[node['t'][k] for k in 'xyz']),p.get('q',[node['q'][k] for k in 'xyzw']),p.get('s',[node['s'][k] for k in 'xyz']));assert 'e' not in p;world=world@local
            source_obj.matrix_world=S@world@S
            for prop,speed in [('_Mask',(values['_U_Speed_Mask'],values['_V_Speed_mask'])),('_Texture',(values['_U_Speed'],values['_V_Speed']))]:offsets[prop].inputs[1].default_value=(env[prop]['m_Offset']['x']+time*speed[0],env[prop]['m_Offset']['y']+time*speed[1],0)
            camera=bpy.context.scene.camera
            if camera:
                for i,value in enumerate(camera.matrix_world.translation):camera_node.inputs[i].default_value=value
        updates.append(update);restored.append({'name':src['name'],'renderer_id':src['renderer_id'],'source_mesh_id':src['mesh']['id'],'vertices':len(vertices),'source_rigid_parent_method':'Exact original Transform chain evaluated from original run samples per source time; no synthesized skin or Avatar','parent_chain_exact':True,'native_normals':True,'native_colors_absent_default_white':True,'main_uv_speed':[floats['_U_Speed'],floats['_V_Speed']],'mask_uv_speed':[floats['_U_Speed_Mask'],floats['_V_Speed_mask']],'texture_ids':{k:v['id'] for k,v in src['resolved_textures'].items()},'color_spaces':{k:v['color_space'] for k,v in src['resolved_textures'].items()}})
    def update_all(time):
        for update in updates:update(time)
    return {'restored_parts':restored,'source_skeletal_loop':True,'body_cycle_frames':body_frames,'combined_cycle_frames':600,'combined_period_seconds':20,'uv_closure_error':[abs(.20000000298023224*20-4),abs(.15000000596046448*20-3)],'selected_original_gles_sha256':data['selected_gles_program_sha256'],'inputs_sha256':hashlib.sha256((B/'fx_cpu_20261119/render_inputs.json').read_bytes()).hexdigest(),'original_unrestored_bodyPS_count':3,'unrestored_mesh_names':['wind_01','wind_02'],'source_original_fragment_formula':'Color=vertexRGBA * _ColorRGBA * Mask.R * smoothstep(min,max,bias+scale*pow(max(mix(1-dotNView,dotNView,OneMinus),1e-4),power))*Texture.R*TextureIntensity*Alpha; UV each=UV0*ST.xy+ST.zw+Time.y*speed. RGB One+One blend, cullBack,zWriteOff.','scope':'Original2rigidmeshes/originalUV/texture/native GLSL math, Blender additive closure; exact Unity raster/depth/color-management equivalence not asserted. No invented particle geometry or motion.'},update_all
