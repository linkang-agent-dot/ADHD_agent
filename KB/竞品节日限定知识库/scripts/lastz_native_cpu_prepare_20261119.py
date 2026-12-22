"""LastZ15 regular source rigs: fresh raw-source proof and original CPU skinning, no Blender/network."""
import csv,hashlib,json,math,shutil,sys,zipfile
from collections import defaultdict
from pathlib import Path
import numpy as np
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
from UnityPy.helpers.MeshHelper import MeshHandler
from dw_native_target_graph import canon
from sample_original_march_clips import sample_clip
ROOT=Path(__file__).resolve().parent.parent;CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117');NATIVE=CACHE/'lastz/march_motion/native_20261119';OUT=CACHE/'lastz/march_motion/batch_20261119';APK=Path(r'D:\gamelab_cache\_awm\20261117\lastz_smoke\input\split_install_time_pack.apk');S=np.array([[1,0,0,0],[0,0,1,0],[0,1,0,0],[0,0,0,1]],float)
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def write(p,d):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(canon(d),ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
def matrix(t,q,s):
    x,y,z,w=[q[k] for k in 'xyzw'];r=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]],float);m=np.eye(4);m[:3,:3]=r@np.diag([s[k] for k in 'xyz']);m[:3,3]=[t[k] for k in 'xyz'];return m
def chain_matrix(chain,pose=None,actor_path=None):
    m=np.eye(4);relative=None
    for index,node in enumerate(chain):
        n={'t':node['m_LocalPosition'],'q':node['m_LocalRotation'],'s':node['m_LocalScale']};path=chain_paths.get(str(node['m_GameObject']['m_PathID']))
        if pose is not None and actor_path and path and (path==actor_path or path.startswith(actor_path+'/')):relative=path[len(actor_path):].lstrip('/');v=pose.get(relative,{})
        else:v={}
        tr={k:dict(zip(axes,v.get(k,[n[k][a] for a in axes]))) for k,axes in [('t','xyz'),('q','xyzw'),('s','xyz')]};m=m@matrix(tr['t'],tr['q'],tr['s'])
    return m
sources=read(NATIVE/'source_files.json');cab_to_member=read(NATIVE/'cab_to_member.json');loaded={};source_receipts={};zip_=None
def load(cab):
    global zip_
    if cab not in loaded:
        record=sources.get(cab)
        if record and Path(record['path']).is_file():
            p=Path(record['path']);raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==record['sha256'];receipt={'kind':'existing_native_source_file','path':str(p),'sha256':record['sha256'],'bytes':len(raw),'apk_member':record.get('apk_member')}
        else:
            if zip_ is None:zip_=zipfile.ZipFile(APK)
            member=cab_to_member[cab];member=member['member'] if isinstance(member,dict) and 'member' in member else member;info=zip_.getinfo(member);assert info.file_size<=4*2**20,'Uncached exact source member above4MiB; report gap instead';raw=zip_.read(info);receipt={'kind':'existing_apk_member_in_memory','path':str(APK),'apk_member':member,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'materialized_to_disk':False}
        payload=raw[8:] if raw.startswith(b'UnityRawUnityFS\0') else raw;env=UnityPy.load(payload);objects={o.path_id:o for o in env.objects};af=next(iter(objects.values())).assets_file;loaded[cab]={'env':env,'objects':objects,'externals':[str(e.path).rsplit('/',1)[-1].lower() for e in af.externals]};source_receipts[cab]={**receipt,'unity_version':str(getattr(af,'unity_version','未取到')),'payload_sha256':hashlib.sha256(payload).hexdigest()}
    return loaded[cab]
def resolve(cab,pointer):
    p=load(cab);c=cab if not pointer['m_FileID'] else p['externals'][int(pointer['m_FileID'])-1];s=load(c);return c,s['objects'][int(pointer['m_PathID'])]
def skin_globals(avatar,pose):
    skeleton=avatar['m_Avatar']['m_AvatarSkeleton']['data'];ids=skeleton['m_ID'];rest=avatar['m_Avatar']['m_AvatarSkeletonPose']['data']['m_X'];parents=[n['m_ParentId'] for n in skeleton['m_Node']];paths=dict(avatar['m_TOS']);done={}
    def one(i):
        if i not in done:
            r=rest[i];p=pose.get(paths[ids[i]],{});tr={k:dict(zip(axes,p.get(k,[r[k][a] for a in axes]))) for k,axes in [('t','xyz'),('q','xyzw'),('s','xyz')]};done[i]=(one(parents[i]) if parents[i]>=0 else np.eye(4))@matrix(tr['t'],tr['q'],tr['s'])
        return done[i]
    return np.array([one(i) for i in range(len(ids))])
def visibility(record):
    comps=record['components'];by_path=defaultdict(list)
    for c in comps:by_path[c['path']].append(c)
    zeros=[]
    for t in record['transforms']:
        tr=t.get('data',t);scale=tr.get('m_LocalScale',{})
        if scale and all(abs(scale[a])<1e-8 for a in 'xyz'):zeros.append(t['path'])
    ps=[];trails=[];other=[]
    for c in comps:
        path=c['path'];active=c.get('active_in_hierarchy',False) and not any(path==z or path.startswith(z+'/') for z in zeros);t=c['data'];typ=c['type']
        if typ=='ParticleSystem':ps.append({'id':str(c['id']),'path':path,'active_initial_hierarchy':active,'playOnAwake':t.get('playOnAwake'),'emission':t.get('EmissionModule',{}).get('enabled'),'renderer_enabled':any(x['type']=='ParticleSystemRenderer' and x['data'].get('m_Enabled') for x in by_path[path]),'scope':'Model3D' if '/Model/' in path else 'other','length':t.get('lengthInSec')})
        if typ=='TrailRenderer':trails.append({'id':str(c['id']),'path':path,'active_initial_hierarchy':active,'enabled':t.get('m_Enabled'),'emitting':t.get('m_Emitting'),'scope':'Model3D' if '/Model/' in path else 'other','original_duration':t.get('m_Time')})
        if typ in ['Animation','Animator','PlayableDirector']:other.append({'id':str(c['id']),'path':path,'type':typ,'active_initial_hierarchy':active,'enabled':t.get('m_Enabled'),'avatar':t.get('m_Avatar'),'default_clip':t.get('m_Animation'),'play_automatically':t.get('m_PlayAutomatically')})
    actual=[p for p in ps if p['active_initial_hierarchy'] and p['playOnAwake'] and p['emission'] and p['renderer_enabled']];return {'source_particle_total':len(ps),'source_initial_emitting_renderer_enabled_PS':actual,'source_initial_emitting_renderer_enabled_PS_count':len(actual),'source_trails':trails,'source_initial_enabled_trail_count':sum(t['active_initial_hierarchy'] and bool(t['enabled']) for t in trails),'source_other_animation_components':other,'scope':'Source prefab initial flags/zero-scale ancestry only. Total PS count is separate from visible missing effects; runtime host toggles not inferred.'}
def material(cab,obj,existing):
    t=obj.read_typetree();sc,shader=resolve(cab,t['m_Shader']);st=shader.read_typetree();texture_rows={}
    for prop,env in t['m_SavedProperties']['m_TexEnvs']:
        p=env['m_Texture']
        if not p['m_PathID']:continue
        tc,to=resolve(cab,p);tt=to.read_typetree();old=existing.get('textures',{}).get(prop);png=None
        if old and Path(old['path']).is_file():assert str(to.path_id)==old['texture_id'] and hashlib.sha256(Path(old['path']).read_bytes()).hexdigest()==old['sha256'];png=old['path'];sha=old['sha256']
        else:raise AssertionError('Original texture has no existing verified PNG; keep minimum source gap '+prop)
        texture_rows[prop]={'id':str(to.path_id),'cab':tc,'name':tt.get('m_Name'),'width':tt.get('m_Width'),'height':tt.get('m_Height'),'color_space':tt.get('m_ColorSpace'),'settings':tt.get('m_TextureSettings'),'uv_transform':env,'png':png,'png_sha256':sha}
    return {'id':str(obj.path_id),'cab':cab,'name':t['m_Name'],'shader_id':str(shader.path_id),'shader_cab':sc,'shader':st['m_ParsedForm']['m_Name'],'data':t,'textures':texture_rows}
if __name__=='__main__':
    assert not any(OUT.glob('candidate_batch_*_frozen.json')),'This output contains frozen media inputs. Use a new explicit revision directory;do not overwrite source.json/arrays underneath frozen GIFs.'
    assert shutil.disk_usage('D:/').free>=5*2**30;OUT.mkdir(parents=True,exist_ok=True);manifest=read(NATIVE/'prepared_manifest.json');inventory=read(NATIVE/'inventory.json');rootcab=next(c for c,v in sources.items() if Path(v['path']).name=='main_prefabs_march_447397be24889f6007c3295bd6d93165.bundle');root=load(rootcab);world=root['objects'];table=CACHE/'lastz/tables/decoration.csv';rows={r['id']:r for r in csv.DictReader(table.open(encoding='utf-8-sig',newline=''))};results=[];gaps=[]
    for index,item in enumerate(manifest):
        try:
            assert shutil.disk_usage('D:/').free>=5*2**30;p=read(item['prepared']);inv=next(r for r in inventory['records'] if r['id']==p['id']);assert rows[p['id']]==p['source_row'] and p['source_row']['type']=='4';go=world[int(p['root_id'])].read_typetree();assert go['m_Name']==p['model'];actor_id=int(p['animator_chain'][-1]['m_GameObject']['m_PathID']);actor_go=world[actor_id].read_typetree();monos=[];runtime_avatar=None
            for c in actor_go['m_Component']:
                ref=c.get('component',c);o=world[int(ref['m_PathID'])]
                if o.type.name=='MonoBehaviour':
                    t=o.read_typetree()
                    if 'm_States' in t:monos.append((o,t))
                elif o.type.name=='Animator':runtime_avatar=o.read_typetree()['m_Avatar']
            assert len(monos)==1;mono,md=monos[0];run=next(s for s in md['m_States'] if s['name']=='run');assert run==p['source_run'];clipcab,clipobj=resolve(rootcab,run['clip']);clip=clipobj.read_typetree();assert clip['m_SampleRate']==30;avatarcab=p['source_avatar_cab'];avatarobj=load(avatarcab)['objects'][int(p['source_avatar_id'])];runtime_cab,runtime_obj=resolve(rootcab,runtime_avatar);assert runtime_cab==avatarcab and runtime_obj.path_id==avatarobj.path_id,'Must use exact original runtime Animator Avatar, not a same-name rig';avatar=avatarobj.read_typetree();samples=sample_clip(clip,avatar);assert samples['name']==p['samples']['name'];duration=samples['duration'];frames=round(duration*30);assert len(samples['frames'])==frames+1
            chain_paths={str(c['data']['m_GameObject']['m_PathID']):c['path'] for c in inv['components'] if c['type'] in ['Animator','MonoBehaviour']}
            for t in inv['transforms']:
                d=t.get('data',t)
                if 'm_GameObject' in d:chain_paths[str(d['m_GameObject']['m_PathID'])]=t['path']
            actor_world=chain_matrix(p['animator_chain']);grest=skin_globals(avatar,{});gframes=np.array([skin_globals(avatar,f['pose']) for f in samples['frames']]);hashindex={int(h)&0xffffffff:i for i,h in enumerate(avatar['m_Avatar']['m_AvatarSkeleton']['data']['m_ID'])};parts=[];arrays={};omissions=[];model_folder=OUT/p['model'];model_folder.mkdir(exist_ok=True)
            for mesh_index,old in enumerate(p['meshes']):
                mcab=old['mesh_cab'];meshobj=load(mcab)['objects'][int(old['mesh_id'])];mesh=meshobj.read();h=MeshHandler(mesh);h.process();v=np.asarray(h.m_Vertices,float);norm=np.asarray(h.m_Normals,float);assert np.max(abs(v-np.array(old['vertices'])))<1e-7;tri=h.get_triangles();assert len(tri)==len(old['materials']);renderer=world[int(old['renderer_id'])].read_typetree();materials=[]
                for mr,previous in zip(renderer['m_Materials'],old['materials']):
                    c,o=resolve(rootcab,mr);materials.append(material(c,o,previous))
                if all(m['shader']=='Survival/PlaneShadowOnly_GlobalParm' for m in materials):omissions.append({'path':old['path'],'renderer_id':old['renderer_id'],'reason':'Original generic plane-projected shadow shader; separate from body geometry','materials':[m['name'] for m in materials]});continue
                if old['type']=='SkinnedMeshRenderer':
                    ids=np.array(h.m_BoneIndices,dtype=int);weights=np.asarray(h.m_BoneWeights,float) if h.m_BoneWeights is not None else np.ones(ids.shape,float);assert h.m_BoneWeights is not None or ids.shape[1]==1;assert np.max(abs(weights.sum(1)-1))<1e-5;boneindex=np.array([hashindex[int(k)&0xffffffff] for k in mesh.m_BoneNameHashes]);bind=np.array([[[b['e'+str(i)+str(j)] for j in range(4)] for i in range(4)] for b in meshobj.read_typetree()['m_BindPose']]);assert len(bind)==len(boneindex) and ids.min()>=0 and ids.max()<len(bind);hom=np.column_stack([v,np.ones(len(v))]);expected_world=chain_matrix(old['chain']);rest_pos=np.einsum('vijk,vk,vi->vj',(grest[boneindex]@bind)[ids],hom,weights);rest_world=rest_pos[:,:3]@actor_world[:3,:3].T+actor_world[:3,3];expected=v@expected_world[:3,:3].T+expected_world[:3,3];rest_error=float(np.linalg.norm(rest_world-expected,axis=1).max());ps=[];ns=[]
                    for g in gframes:
                        m=g[boneindex]@bind;local=np.einsum('vijk,vk,vi->vj',m[ids],hom,weights);nlocal=np.einsum('vijk,vk,vi->vj',m[ids][:,:,:3,:3],norm,weights);pos=local[:,:3]@actor_world[:3,:3].T+actor_world[:3,3];normal=nlocal@np.linalg.inv(actor_world[:3,:3]);ps.append(pos@S[:3,:3].T);normal=normal@S[:3,:3].T;ns.append(normal/np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-20))
                    skin={'native_skin':True,'original_bone_hashes':len(boneindex),'original_bindpose_count':len(bind),'native_weight_slots':ids.shape[1],'native_weights_present':h.m_BoneWeights is not None,'one_rigid_original_index_if_no_weights':h.m_BoneWeights is None,'source_rest_world_max_vertex_error':rest_error,'rest_diagnostic_only':'Original Avatar rest is not necessarily bind pose. Skinned rendering world positions are G_bone_world @ bindpose @ vertex; do not force equality to ordinary MeshRenderer transform or alter original bind/rest to satisfy an identity guard. Exact original runtime Avatar PPtr is verified.','original_rest_correction_applied':False}
                else:
                    ps=[];ns=[]
                    for f in samples['frames']:
                        w=chain_matrix(old['chain'],f['pose'],p['animator_path']);ps.append((v@w[:3,:3].T+w[:3,3])@S[:3,:3].T);n=(norm@np.linalg.inv(w[:3,:3]))@S[:3,:3].T;ns.append(n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-20))
                    skin={'native_skin':False,'source_transform_chain_evaluated_at_every_run_sample':True}
                ps=np.array(ps);ns=np.array(ns);assert np.isfinite(ps).all() and np.isfinite(ns).all();a=len(parts);arrays['positions_'+str(a)]=ps.astype(np.float32);arrays['normals_'+str(a)]=ns.astype(np.float32);arrays['uv0_'+str(a)]=np.array(h.m_UV0,dtype=np.float32)
                if h.m_UV1:arrays['uv1_'+str(a)]=np.array(h.m_UV1,dtype=np.float32)
                for sub,triangles in enumerate(tri):arrays['triangles_'+str(a)+'_'+str(sub)]=np.array(triangles,dtype=np.int32)
                parts.append({'path':old['path'],'renderer_id':old['renderer_id'],'mesh_id':str(meshobj.path_id),'mesh_cab':mcab,'mesh_name':mesh.m_Name,'vertex_count':len(v),'array_index':a,'submesh_count':len(tri),'materials':materials,'motion_max_from_frame0':float(np.linalg.norm(ps-ps[0],axis=2).max()),**skin})
            assert parts and max(m['motion_max_from_frame0'] for m in parts)>1e-5;npz=model_folder/'original_deformation.npz';np.savez_compressed(npz,**arrays);v=visibility(inv);bounds=[]
            for f in range(frames+1):
                points=np.concatenate([arrays['positions_'+str(i)][f] for i in range(len(parts))]);bounds.append({'source_frame':f,'min':points.min(0).tolist(),'max':points.max(0).tolist()})
            write(model_folder/'original_run_samples.json',samples);result={'key':p['key'],'id':p['id'],'name':p['name'],'model':p['model'],'root_id':p['root_id'],'source_row':p['source_row'],'source_table':str(table),'source_table_sha256':hashlib.sha256(table.read_bytes()).hexdigest(),'type_raw':p['source_row']['type'],'type_gain_raw':p['source_row']['type_gain'],'para_gain_raw':p['source_row']['para_gain'],'purchase_or_free_interpretation':'未取到，不推断','source_prefab':p['source_prefab'],'source_prefab_sha256':p['source_prefab_sha256'],'simple_animation_component_id':str(mono.path_id),'simple_animation_raw_sha256':hashlib.sha256(mono.get_raw_data()).hexdigest(),'source_run':run,'source_clip_id':str(clipobj.path_id),'source_clip_cab':clipcab,'source_clip_name':samples['name'],'source_avatar_id':str(avatarobj.path_id),'source_avatar_cab':avatarcab,'runtime_avatar_pointer':runtime_avatar,'source_actor_path':p['animator_path'],'source_actor_world':actor_world.tolist(),'source_sample_rate':30,'source_duration_seconds':duration,'source_loop_time':samples['source_loop_time'],'source_endpoint_samples':frames+1,'display_frames':frames,'parts':parts,'generic_shadow_omissions':omissions,'source_visibility':v,'arrays':str(npz),'arrays_sha256':hashlib.sha256(npz.read_bytes()).hexdigest(),'original_run_samples':str(model_folder/'original_run_samples.json'),'bounds_all_source_samples':bounds,'source_coordinate_space':'Exact original Avatar/mesh/bindpose/run or actual native rigid Transform chain in Unity coordinates; exact prefab ancestors,then only Y-up to Z-up S swap.','status':'CPU prepared pending root single-batch render-go; not a visual acceptance','rendered':False,'web_modified':False};write(model_folder/'source.json',result);results.append({'key':p['key'],'name':p['name'],'model':p['model'],'source_json':str(model_folder/'source.json'),'clip_id':str(clipobj.path_id),'clip':samples['name'],'source_fps':30,'seconds':duration,'display_frames':frames,'parts':len(parts),'generic_shadow_meshes':len(omissions),'vertices':sum(x['vertex_count'] for x in parts),'max_rest_error':max((m.get('source_rest_world_max_vertex_error',0) for m in parts),default=0),'initial_active_emitting_PS':v['source_initial_emitting_renderer_enabled_PS_count'],'initial_enabled_trails':v['source_initial_enabled_trail_count'],'type_raw':p['source_row']['type'],'type_gain_raw':p['source_row']['type_gain'],'para_gain_raw':p['source_row']['para_gain'],'rendered':False});print('CPU_READY',len(results),p['name'],p['model'],frames,'parts',len(parts),'PS',v['source_initial_emitting_renderer_enabled_PS_count'],flush=True)
        except Exception as error:gaps.append({'key':item['key'],'model':item['model'],'reason':repr(error)});print('CPU_GAP',item['model'],repr(error),flush=True)
        write(OUT/'cpu_manifest.json',{'records':results,'gaps':gaps,'s4_deferred':[{'id':r['id'],'name':r['name'],'model':r['model']} for r in inventory['records'] if r['s4_deferred']],'source_resources':source_receipts,'network_downloaded_bytes':0,'Blender_started':False,'web_modified':False})
    print('CPU_BATCH_DONE',len(results),'gaps',len(gaps),'min_source_bundles',len(source_receipts),'D_GiB',round(shutil.disk_usage('D:/').free/2**30,3),flush=True)
