"""Original mesh/texture-matrix skinning for WorldTroop and original Avatar/run for PurpleBoss."""
import hashlib,json,math,shutil,struct,sys
from pathlib import Path
import numpy as np
from dw_single_rig_batch_20261119 import ROOT,CACHE,OUT,read_json,write_json,load_bundle,state_array
from dw_four_transform_batch_20261119 import mat
from sample_original_march_clips import sample_clip
from UnityPy.helpers.MeshHelper import MeshHandler
HAND=Path(r'C:\ADHD_agent\CodexMemory\handoffs\2026-11-18_上夜班_21016f27\sub-agent\explorer_01a46b18')
DEST=OUT/'two_native_roots_20261119';native=read_json(HAND/'dw_remaining_two_roots_native.json');links=read_json(HAND/'dw_two_roots_material_links_readonly.json');inventory=read_json(OUT/'inventory.json');world_env,world_objects=load_bundle(inventory['source_bundle']);models={r['model']:r for r in read_json(CACHE/'march_original_models.json')};S=np.array([[1,0,0,0],[0,0,1,0],[0,1,0,0],[0,0,0,1]],float)
def world_matrix(record,path):
    value=np.eye(4);parts=path.split('/')
    for i in range(1,len(parts)+1):
        p='/'.join(parts[:i]);assert p in record['transform_rest'],p;r=record['transform_rest'][p];value=value@mat(r['t'],r['q'],r['s'])
    return value
def source_visibility(model):
    record=native['records'][model];root=int(record['root_path_id']);queue=[(root,'',True)];nodes=[]
    while queue:
        gid,parent,active=queue.pop(0);go=world_objects[gid].read_typetree();path=(parent+'/'+go['m_Name']).lstrip('/');active=active and bool(go['m_IsActive']);node={'path':path,'active':active,'particles':[],'renderers':[]}
        for ref in go['m_Component']:
            ptr=ref.get('component',ref)
            if ptr['m_FileID'] or not ptr['m_PathID']:continue
            obj=world_objects[int(ptr['m_PathID'])];kind=obj.type.name
            if kind not in ['Transform','ParticleSystem','ParticleSystemRenderer','MeshRenderer','SkinnedMeshRenderer']:continue
            t=obj.read_typetree()
            if kind=='Transform':
                if all(abs(t['m_LocalScale'][k])<1e-8 for k in 'xyz'):active=node['active']=False
                for c in t['m_Children']:
                    assert not c['m_FileID'];cg=world_objects[int(c['m_PathID'])].read_typetree()['m_GameObject']['m_PathID'];queue.append((cg,path,active))
            elif kind=='ParticleSystem':node['particles'].append({'id':str(obj.path_id),'playOnAwake':t.get('playOnAwake'),'emission':t.get('EmissionModule',{}).get('enabled'),'duration':t.get('lengthInSec')})
            else:node['renderers'].append({'id':str(obj.path_id),'type':kind,'enabled':t.get('m_Enabled'),'materials':t.get('m_Materials')})
        if node['particles'] or node['renderers']:nodes.append(node)
    active_ps=[n for n in nodes if n['active'] and any(p.get('playOnAwake') and p.get('emission') for p in n['particles']) and any(r['type']=='ParticleSystemRenderer' and r['enabled'] for r in n['renderers'])]
    return {'original_particle_count':sum(len(n['particles']) for n in nodes),'initial_active_emitting_renderer_enabled_ps_count':len(active_ps),'pending_original_ps_nodes':active_ps,'source_nodes':nodes,'exporter_report_omissions':models[model]['report'].get('omitted_renderers',[]),'scope':'Initial source hierarchy/emission/renderer flags; no runtime toggles or particle restoration implied.'}
def mesh_arrays(obj):
    mesh=obj.read();h=MeshHandler(mesh);h.process();return mesh,h,{'vertices':np.array(h.m_Vertices,dtype=float),'normals':np.array(h.m_Normals,dtype=float),'uv0':np.array(h.m_UV0,dtype=float),'uv1':np.array(h.m_UV1,dtype=float) if h.m_UV1 else None,'triangles':np.array([t for group in h.get_triangles() for t in group],dtype=np.int32)}
def native_material(objects,pid,folder):
    obj=objects[int(pid)];t=obj.read_typetree();env=dict(t['m_SavedProperties']['m_TexEnvs']);slot=next(k for k in ['_BaseMap','_MainTex','_Main_Tex'] if k in env and env[k]['m_Texture']['m_PathID']);p=env[slot]['m_Texture'];assert p['m_FileID']==0;tex=objects[int(p['m_PathID'])];tt=tex.read_typetree();image=tex.read().image;png=folder/(tt['m_Name']+'_native.png');image.save(png)
    return {'material_id':str(pid),'name':t['m_Name'],'data':t,'texture_slot':slot,'texture_id':str(tex.path_id),'texture_name':tt['m_Name'],'texture_color_space':tt.get('m_ColorSpace'),'texture_settings':tt.get('m_TextureSettings'),'texture_png':str(png),'texture_png_sha256':hashlib.sha256(png.read_bytes()).hexdigest(),'original_uv_transform':env[slot],'original_shader_equivalence_claimed':False}
def save_result(model,folder,parts,positions,normals,meta):
    arrays={};bounds=[];offset=0
    for i,(p,ps,ns) in enumerate(zip(parts,positions,normals)):
        assert np.isfinite(ps).all() and np.isfinite(ns).all();arrays['positions_'+str(i)]=ps.astype(np.float32);arrays['normals_'+str(i)]=ns.astype(np.float32);arrays['uv_'+str(i)]=p.pop('uv0').astype(np.float32);arrays['triangles_'+str(i)]=p.pop('triangles');p['array_index']=i
    for f in range(meta['original_sample_count']):
        pts=np.concatenate([p[f] for p in positions]);bounds.append({'source_frame':f,'time':min(f/meta['source_sample_rate'],meta['source_duration_seconds']),'min':pts.min(0).tolist(),'max':pts.max(0).tolist()})
    target=folder/'original_deformation.npz';np.savez_compressed(target,**arrays);model_row=models[model];v=source_visibility(model);result={**meta,'model':model,'name':'默认行军参考 / 沙虫-Ⅰ同根' if model=='WorldTroop' else model_row['name'],'key':'dark_war_survival-skin-40000' if model=='WorldTroop' else model_row['key'],'root_id':native['records'][model]['root_path_id'],'source_prefab':inventory['source_bundle'],'source_prefab_sha256':inventory['source_bundle_sha256'],'parts':parts,'arrays':str(target),'arrays_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'coordinate_space':'Original mesh deformation in Unity coordinates, then exact original world ancestor TRS, then only UnityYup-to-BlenderZup S swap. No GLB export pose used.','source_visibility':v,'frame_metrics':bounds,'maximum_original_vertex_movement':max(float(np.linalg.norm(p[0]-p[len(p)//2],axis=1).max()) for p in positions),'runtime_speed_multiplier':'未取到','runtime_loop_endpoint_rule':'未取到','default_reference_only':model=='WorldTroop','counts_as_skin_completion':model!='WorldTroop','status':'prepared_original_source_pending_visual_review','web_data_modified':False}
    write_json(folder/'source.json',result);print('PREPARED',model,meta['display_frame_count'],'samples',meta['original_sample_count'],'PS',v['initial_active_emitting_renderer_enabled_ps_count'],'arraysMiB',round(target.stat().st_size/2**20,3),flush=True)
def prepare_gpu():
    model='WorldTroop';folder=DEST/model;folder.mkdir(parents=True,exist_ok=True);source=CACHE/'dark_war_survival/march_motion/raw_source/gameres_art_vehicle_a_vehicle_xingjunche_01_b67f8225a81cc14b2432350ff081a052.bundle';env,objs=load_bundle(source);mesh,h,a=mesh_arrays(objs[4318464687429161357]);uv3=np.array(h.m_UV3);uv4=np.array(h.m_UV4);ids=np.column_stack([uv3[:,0],uv3[:,2],uv4[:,0],uv4[:,2]]);weights=np.column_stack([uv3[:,1],uv3[:,3],uv4[:,1],uv4[:,3]]);assert np.max(abs(ids-np.round(ids)))==0 and np.max(abs(weights.sum(1)-1))==0;ids=ids.astype(int)
    anim=objs[5007906507482085190].get_raw_data();assert struct.unpack_from('<i',anim,2684)[0]==6;pos=2688;run=None
    def string(pos):
        length=struct.unpack_from('<i',anim,pos)[0];pos+=4;value=anim[pos:pos+length].decode();return value,(pos+length+3)&~3
    for _ in range(6):
        alias,pos=string(pos);name,pos=string(pos);duration,fps,wrap,count=struct.unpack_from('<fiii',anim,pos);pos+=16;mats=[]
        for f in range(count):
            bonecount=struct.unpack_from('<i',anim,pos)[0];pos+=4;assert bonecount==20;mats.append(np.frombuffer(anim,dtype='<f4',count=bonecount*16,offset=pos).reshape((20,4,4)).copy());pos+=bonecount*64
        segment=struct.unpack_from('<i',anim,pos)[0];pos+=4
        if alias=='run':run={'alias':alias,'name':name,'duration':duration,'fps':fps,'wrap':wrap,'count':count,'matrices':np.array(mats),'segment':segment}
    assert run and run['count']==9 and run['segment']==8640 and run['fps']==30 and abs(run['duration']*30-8)<.0001
    tex=objs[-170170639394691266].read_typetree();raw=bytes(tex['image data']);assert tex['m_Width']==tex['m_Height']==128 and tex['m_TextureFormat']==17 and len(raw)==131072;pixels=np.frombuffer(raw,dtype='<f2').reshape((-1,4));matrix=pixels[8640:8640+9*60].astype(np.float64).reshape((9,20,3,4));error_row=float(np.max(abs(matrix-run['matrices'][:,:,:3,:])));error_col=float(np.max(abs(matrix-run['matrices'].transpose(0,1,3,2)[:,:,:3,:])));assert min(error_row,error_col)<.001
    (folder/'original_gpu_matrix_rgba16f.bin').write_bytes(raw);hom=np.column_stack([a['vertices'],np.ones(len(a['vertices']))]);local=np.array([np.einsum('vijk,vk,vi->vj',m[ids],hom,weights) for m in matrix]);normal_local=np.array([np.einsum('vijk,vk,vi->vj',m[ids][:,:,:,:3],a['normals'],weights) for m in matrix]);record=native['records'][model];renderer_path=None
    for key,path in record['node_paths'].items():
        obj=world_objects[int(key)]
        if obj.type.name!='GameObject':continue
        for c in obj.read_typetree()['m_Component']:
            ptr=c.get('component',c);comp=world_objects[int(ptr['m_PathID'])]
            if comp.type.name=='MeshFilter':
                p=comp.read_typetree()['m_Mesh']
                if int(p['m_PathID'])==4318464687429161357:renderer_path=path
    assert renderer_path;world=world_matrix(record,renderer_path);conversion=S@world;ps=np.einsum('ij,fvj->fvi',conversion[:3,:3],local)+conversion[:3,3];normal=np.einsum('ij,fvj->fvi',S[:3,:3]@np.linalg.inv(world[:3,:3]).T,normal_local);normal/=np.maximum(np.linalg.norm(normal,axis=2,keepdims=True),1e-20);material=native_material(objs,8147242279990012327,folder);parts=[{'mesh_id':'4318464687429161357','name':mesh.m_Name,'vertex_count':len(a['vertices']),'uv0':a['uv0'],'triangles':a['triangles'],'material':material}]
    meta={'source_bundle':str(source),'source_bundle_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'source_clip_id':'5007906507482085190','source_clip_name':run['name'],'source_run_alias':'run','source_animation_type':'Original GPUSkinningAnimation exact run matrices sampled from original RGBAHalf shader texture','source_sample_rate':30,'source_duration_seconds':run['duration'],'source_wrap_field':run['wrap'],'original_sample_count':9,'display_frame_count':8,'offline_endpoint_packaging':'8 displayed source samples [0..7];original sample8 retained as endpoint. Physical duration8/30s. Runtime endpoint interpolation/wrap and speed are unverified.','original_matrix_texture_id':'-170170639394691266','original_matrix_texture_pixels_start':8640,'original_matrix_texture_row_order':'3RGBAHalf rows per bone;already skinning matrices,no extra bindpose','original_clip_to_texture_max_error':min(error_row,error_col),'matrix_serialization_match':'row_major' if error_row<error_col else 'column_major','original_matrix_bytes':str(folder/'original_gpu_matrix_rgba16f.bin'),'original_matrix_bytes_sha256':hashlib.sha256(raw).hexdigest(),'source_renderer_path':renderer_path,'source_actor_world':world.tolist(),'original_skin_weight_sum_max_error':0,'source_uv_weight_channels':['TEXCOORD3/channel7','TEXCOORD4/channel8'],'configuration_aliases':['40000 默认外观','49900 沙虫-Ⅰ']};save_result(model,folder,parts,[ps],[normal],meta)
def prepare_purple():
    model='WorldTroop_PurpleBoss';folder=DEST/model;folder.mkdir(parents=True,exist_ok=True);source=Path(links['purple'][0]['mesh']['source']);env,objs=load_bundle(source);clip=objs[-4570349337870594124].read_typetree();avatar=objs[7641654958930026590].read_typetree();samples=sample_clip(clip,avatar);assert samples['fps']==samples['source_sample_rate']==30 and len(samples['frames'])==161
    mono=world_objects[1616729791602513190];states=state_array(mono.get_raw_data());run=next(s for s in states if s['alias']=='run');assert int(run['clip']['m_PathID'])==-4570349337870594124 and run['clip']['m_FileID']==11
    sk=avatar['m_Avatar']['m_AvatarSkeleton']['data'];hashes=sk['m_ID'];parents=[n['m_ParentId'] for n in sk['m_Node']];tos=dict(avatar['m_TOS']);rest=avatar['m_Avatar']['m_AvatarSkeletonPose']['data']['m_X'];globals=[];rest_globals=[]
    def pose_globals(pose):
        out={}
        def calc(i):
            if i not in out:
                r=rest[i];p=pose.get(tos[hashes[i]],{});t=dict(zip('xyz',p.get('t',[r['t'][k] for k in 'xyz'])));q=dict(zip('xyzw',p.get('q',[r['q'][k] for k in 'xyzw'])));s=dict(zip('xyz',p.get('s',[r['s'][k] for k in 'xyz'])));out[i]=(calc(parents[i]) if parents[i]>=0 else np.eye(4))@mat(t,q,s)
            return out[i]
        return np.array([calc(i) for i in range(len(hashes))])
    rest_globals=pose_globals({});globals=np.array([pose_globals(f['pose']) for f in samples['frames']]);hashindex={int(h)&0xffffffff:i for i,h in enumerate(hashes)};record=native['records'][model];actor=next(a for a in record['animations'] if a['component_id']=='1616729791602513190')['path'];world=world_matrix(record,actor);convert=S@world;parts=[];positions=[];normals=[];checks=[]
    for link in links['purple']:
        obj=objs[int(link['mesh']['path_id'])];mesh,h,a=mesh_arrays(obj);indices=np.array(h.m_BoneIndices,dtype=int);weights=np.array(h.m_BoneWeights,dtype=float);assert np.max(abs(weights.sum(1)-1))<1e-5;bind=np.array([[[p['e'+str(i)+str(j)] for j in range(4)] for i in range(4)] for p in obj.read_typetree()['m_BindPose']]);boneindex=np.array([hashindex[int(k)&0xffffffff] for k in mesh.m_BoneNameHashes]);assert len(boneindex)==len(bind)==112
        rest_error=float(np.max(abs(rest_globals[boneindex]@bind-np.eye(4))));assert rest_error<2e-6;hom=np.column_stack([a['vertices'],np.ones(len(a['vertices']))]);ps=[];ns=[]
        for g in globals:
            matrices=g[boneindex]@bind;local=np.einsum('vijk,vk,vi->vj',matrices[indices],hom,weights);nlocal=np.einsum('vijk,vk,vi->vj',matrices[indices][:,:,:3,:3],a['normals'],weights);p=local[:,:3]@convert[:3,:3].T+convert[:3,3];n=nlocal@(S[:3,:3]@np.linalg.inv(world[:3,:3]).T).T;n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-20);ps.append(p);ns.append(n)
        material=native_material(objs,int(link['materials'][0]['ref']['path_id']),folder);use_uv1='_UV1_ON' in material['data'].get('m_ValidKeywords',[])
        if use_uv1:assert a['uv1'] is not None and len(a['uv1'])==len(a['vertices'])
        parts.append({'mesh_id':str(obj.path_id),'name':mesh.m_Name,'vertex_count':len(a['vertices']),'uv0':a['uv1'] if use_uv1 else a['uv0'],'source_uv_channel':'TEXCOORD1' if use_uv1 else 'TEXCOORD0','source_uv_selection_keyword':'_UV1_ON' if use_uv1 else None,'triangles':a['triangles'],'material':material,'original_bindpose_count':112,'original_weight_channels':4,'original_rest_identity_max_error':rest_error,'source_SMR_component_id':link['smr_component_id']});positions.append(np.array(ps));normals.append(np.array(ns));checks.append(rest_error)
    write_json(folder/'original_walk_samples.json',samples);meta={'source_bundle':str(source),'source_bundle_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'source_clip_id':'-4570349337870594124','source_clip_name':samples['name'],'source_run_alias':run,'source_simple_animation_component_id':'1616729791602513190','source_avatar_id':'7641654958930026590','source_avatar_bone_count':121,'source_sample_rate':30,'source_duration_seconds':samples['duration'],'source_loop_time':samples['source_loop_time'],'original_sample_count':161,'display_frame_count':160,'original_skeletal_samples':str(folder/'original_walk_samples.json'),'source_actor_path':actor,'source_actor_world':world.tolist(),'original_bindpose_identity_max_error':max(checks),'source_animation_type':'Exact native SimpleAnimation.run→original Avatar121bones→Mesh112hash/bindposes→original4weights pervertex','offline_endpoint_packaging':'160 displayed samples[0..159];source endpoint160 retained. Runtime speed unverified.'};save_result(model,folder,parts,positions,normals,meta)
if __name__=='__main__':
    assert shutil.disk_usage('D:/').free>5*2**30;DEST.mkdir(parents=True,exist_ok=True);prepare_gpu();prepare_purple()
