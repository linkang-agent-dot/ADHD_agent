"""Restore native tread mesh, original rigid vertex weights and verified original UV shader terms."""
import bpy,json,math
from fractions import Fraction
from pathlib import Path
from mathutils import Matrix,Vector
from render_original_march_walk import original,S
B=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\dark_war_survival\march_motion\batch_20261119_single_rig')
def add_original_track(name,clip,body_frames):
    source=json.loads((B/'track_r2'/name/'source.json').read_text(encoding='utf-8'))
    shader=B/'track_r2/shader_programs/platform9_000.glsl';text=shader.read_text(encoding='utf-8')
    assert '_Time.yy * _Main_UV.xy + u_xlat0.xy' in text and source['material']['m_ValidKeywords']==[]
    floats=dict(source['material']['m_SavedProperties']['m_Floats']);colors=dict(source['material']['m_SavedProperties']['m_Colors']);texenv=dict(source['material']['m_SavedProperties']['m_TexEnvs'])['_Main_Tex']
    assert floats['_Particle_SpeedUV']==0 and floats.get('_Turb_MainTex_Value',0)==0
    assert floats.get('_Src')==1 and floats.get('_Dst')==0,'Only exact opaque One/Zero source blend covered'
    uv=colors['_Main_UV'];speed=(uv['r'],uv['g']);fps=clip['fps'];uv_frames=[]
    for value in speed:
        if value:
            f=Fraction(value).limit_denominator(10000);period=Fraction(fps,1)/abs(f);assert period.denominator==1
            uv_frames.append(period.numerator)
    assert uv_frames
    total_frames=math.lcm(body_frames,*uv_frames);assert total_frames<=900
    basis=json.loads((B/'basis_probe/source_basis.json').read_text(encoding='utf-8'));basis=next(r for r in basis if r['model']==name)
    inventory=json.loads((B/'inventory.json').read_text(encoding='utf-8'));inventory=next(r for r in inventory['rows'] if r['model']==name)
    names={m['game_object'] for m in inventory['motion_components'] if m['type']=='Animator' and int(m['data'].get('m_Avatar',{}).get('m_PathID',0))}
    actor=next(a for a in basis['actors'] if a['animator'] in names);actor_world=Matrix.Identity(4)
    for tr in actor['chain']:actor_world=actor_world@original(tr)
    tos={int(k)&0xffffffff:v for k,v in source['avatar_tos']};paths=[tos[int(h)&0xffffffff] for h in source['bone_name_hashes']]
    armatures=[o for o in bpy.context.scene.objects if o.type=='ARMATURE'];assert len(armatures)==1;armature=armatures[0]
    assert all(path.rsplit('/',1)[-1] in armature.data.bones for path in paths)
    def bone_world(path):
        value=actor_world.copy();prefix=['']+['/'.join(path.split('/')[:i]) for i in range(1,len(path.split('/'))+1)]
        for key in prefix:
            if key in clip['rest']:value=value@original(clip['rest'][key])
        return value
    bind=[Matrix([[v['e'+str(i)+str(j)] for j in range(4)] for i in range(4)]) for v in source['bindposes']]
    matrices=[bone_world(path)@matrix for path,matrix in zip(paths,bind)]
    assert source['bone_weights'] is None and all(len(x)==1 for x in source['bone_indices']),'Only verified one rigid source index per vertex'
    vertices=[S@(matrices[indices[0]]@Vector(v)) for v,indices in zip(source['vertices'],source['bone_indices'])]
    mesh=bpy.data.meshes.new(source['mesh_name']+'_native_r2');mesh.from_pydata(vertices,[],[(c,b,a) for a,b,c in source['triangles']]);mesh.update()
    obj=bpy.data.objects.new(source['mesh_name']+'_native_r2',mesh);bpy.context.scene.collection.objects.link(obj)
    uv_layer=mesh.uv_layers.new(name='OriginalUV0')
    for poly in mesh.polygons:
        for li in poly.loop_indices:uv_layer.data[li].uv=source['uv0'][mesh.loops[li].vertex_index]
    groups=[obj.vertex_groups.new(name=p.rsplit('/',1)[-1]) for p in paths]
    for index,indices in enumerate(source['bone_indices']):groups[indices[0]].add([index],1.0,'REPLACE')
    modifier=obj.modifiers.new('Original_single_index_skin','ARMATURE');modifier.object=armature;modifier.use_deform_preserve_volume=False
    mat=bpy.data.materials.new(source['material']['m_Name']+'_native_r2');mat.use_nodes=True;nodes=mat.node_tree.nodes;nodes.clear();links=mat.node_tree.links
    output=nodes.new('ShaderNodeOutputMaterial');emission=nodes.new('ShaderNodeEmission');texture=nodes.new('ShaderNodeTexImage');texture.image=bpy.data.images.load(source['texture']['path']);texture.extension='REPEAT'
    uvnode=nodes.new('ShaderNodeTexCoord');scale=nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(texenv['m_Scale']['x'],texenv['m_Scale']['y'],1)
    offset=nodes.new('ShaderNodeVectorMath');offset.operation='ADD';links.new(uvnode.outputs['UV'],scale.inputs[0]);links.new(scale.outputs['Vector'],offset.inputs[0]);links.new(offset.outputs['Vector'],texture.inputs['Vector'])
    multiply=nodes.new('ShaderNodeMixRGB');multiply.blend_type='MULTIPLY';multiply.inputs[0].default_value=1
    c=colors['_Main_Color'];multiply.inputs[2].default_value=(c['r'],c['g'],c['b'],c['a']);links.new(texture.outputs['Color'],multiply.inputs[1]);links.new(multiply.outputs['Color'],emission.inputs['Color']);emission.inputs['Strength'].default_value=floats['_Brightness'];links.new(emission.outputs[0],output.inputs['Surface'])
    mat.use_backface_culling=bool(floats.get('_Cull',2)==2);obj.data.materials.append(mat)
    def update(time):offset.inputs[1].default_value=(texenv['m_Offset']['x']+speed[0]*time,texenv['m_Offset']['y']+speed[1]*time,0)
    return {'name':source['mesh_name'],'vertices':len(vertices),'bone_paths':paths,'one_source_rigid_index_per_vertex':True,'uv_speed_original':speed,'source_texture':source['texture'],'source_shader':str(shader),'source_uv_formula':'uv0*MainTex_ST.xy + MainTex_ST.zw + Time.y*Main_UV.xy; Particle_SpeedUV=0','body_cycle_frames':body_frames,'source_skeletal_loop':clip['source_loop_time'],'skeletal_playback':'repeat_source_loop' if clip['source_loop_time'] else 'original_run_once_then_original_end_pose','original_host_replay_verified':False,'uv_period_frames':uv_frames,'combined_cycle_frames':total_frames,'uv_closure_error':[abs(v*total_frames/fps-round(v*total_frames/fps)) for v in speed],'renderer_initially_active':source['source_node']['source_initial_active_hierarchy'],'source_vertex_colors_present':bool(source['vertex_colors']),'shader_scope':'Verified original no-keyword fragment UV/color and opaque One/Zero blend; original Unity shader/runtime not reproduced.'},update
