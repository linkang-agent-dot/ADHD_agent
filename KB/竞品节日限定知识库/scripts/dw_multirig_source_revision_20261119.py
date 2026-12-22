"""Build new GLB revisions from original Mesh, weights, bindposes and absolute run.

Original exported GLB supplies original materials/textures only. No rest-fitting,
affine guessing, mesh baking, or modification of the frozen candidate revision.
"""
import argparse,copy,ctypes,hashlib,io,json,math,shutil,struct,zlib
from pathlib import Path
import numpy as np
from dw_multirig_batch_20261119 import OUT,ROOT,REPORT,read,write,sha,original,trs
from dw_multirig_source_readonly_20261119 import Sources
from dw_multirig_cpu_skinning_20261119 import S,T,chain,skin
from UnityPy.helpers.MeshHelper import MeshHandler

REV=OUT/'source_r2'
F=np.diag([-1.,1.,1.,1.]);H=S@np.linalg.inv(T@F)
class Memory(ctypes.Structure):_fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong),('total',ctypes.c_ulonglong),('available',ctypes.c_ulonglong),('page',ctypes.c_ulonglong),('page_available',ctypes.c_ulonglong),('virtual',ctypes.c_ulonglong),('virtual_available',ctypes.c_ulonglong),('extended',ctypes.c_ulonglong)]
def guard():
    m=Memory();m.length=ctypes.sizeof(m);assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m));disk=shutil.disk_usage('D:/').free/2**30;ram=m.available/2**30
    assert disk>=5 and ram>=3,('resource stop',disk,ram)
    return {'D_free_GiB':disk,'RAM_free_GiB':ram}
def mat(v):return np.array([[v['e%d%d'%(i,j)] for j in range(4)] for i in range(4)],float)
def glb_bytes(g,binary):
    g['buffers']=[{'byteLength':len(binary)}];js=json.dumps(g,separators=(',',':')).encode();js+=b' '*((-len(js))%4);binary+=b'\0'*((-len(binary))%4)
    return struct.pack('<III',0x46546c67,2,12+8+len(js)+8+len(binary))+struct.pack('<II',len(js),0x4e4f534a)+js+struct.pack('<II',len(binary),0x004e4942)+binary

def frozen_models():return {r['model'] for p in REV.glob('candidate_batch_source_r2*frozen*.json') for r in read(p)['records']}

def build(model):
    assert model not in frozen_models(),'Frozen source_r2 model: create a new revision instead of rebuilding'
    resources=guard();source=Sources();record=next(r for r in read(OUT/'prepared.json')['records'] if r['model']==model);samples=read(OUT/'models'/model/'original_walk_samples.json');native=read(OUT/'models'/model/'source_transform_rest.json');folder=REV/model;folder.mkdir(parents=True,exist_ok=True)
    raw=Path(record['source_glb']).read_bytes();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);off=20+n;binary=bytearray(raw[off+8:off+8+struct.unpack_from('<I',raw,off)[0]]);old=copy.deepcopy(g)
    rest=samples['rest'];actor=record['actor_path'];actorworld=chain(actor,native) if record['source_avatar_id'] else chain('/'.join(actor.split('/')[:-1]),native);paths=set(rest)
    for p in list(paths):paths.update('/'.join(p.split('/')[:i]) for i in range(1,len(p.split('/'))))
    paths=sorted(paths,key=lambda p:(len(p.split('/')) if p else 0,p));indices={p:i+1 for i,p in enumerate(paths)}
    g['nodes']=[{'name':'OriginalPrefabAnimatorAncestors','matrix':(F@actorworld@F).flatten(order='F').tolist(),'children':[indices['']] if '' in indices else [indices[p] for p in paths if '/' not in p]}]
    def converted(v):
        return {'translation':[-v['t']['x'],v['t']['y'],v['t']['z']],'rotation':[v['q']['x'],-v['q']['y'],-v['q']['z'],v['q']['w']],'scale':[v['s'][k] for k in 'xyz']}
    identity={'t':dict.fromkeys('xyz',0.),'q':dict(zip('xyzw',[0.,0.,0.,1.])),'s':dict.fromkeys('xyz',1.)}
    for p in paths:
        node={'name':p or 'OriginalAnimatorRoot',**converted(rest.get(p,identity)),'extras':{'original_path':p}}
        children=[indices[c] for c in paths if c and c.rsplit('/',1)[0]==p and '/' in c] if p else [indices[c] for c in paths if c and '/' not in c]
        if children:node['children']=children
        g['nodes'].append(node)
    g['scenes']=[{'nodes':[0]}];g['scene']=0;g['skins']=[];g['meshes']=[];g.pop('animations',None);g.pop('extensions',None)
    def accessor(values,kind,component=5126):
        a=np.asarray(values,dtype={5126:'<f4',5123:'<u2',5125:'<u4'}[component]);a=a.reshape(len(values),-1)
        while len(binary)%4:binary.append(0)
        offset=len(binary);data=a.tobytes();binary.extend(data);view=len(g.setdefault('bufferViews',[]));g['bufferViews'].append({'buffer':0,'byteOffset':offset,'byteLength':len(data)});index=len(g.setdefault('accessors',[]));entry={'bufferView':view,'componentType':component,'count':len(a),'type':kind}
        if kind in ['SCALAR','VEC3']:entry.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        g['accessors'].append(entry);return index
    audits={r['model']:r for r in read(OUT/'mesh_bone_hash_audit.json')};mesh_refs=[r['source_mesh_ref'] for r in audits[model]['skins']];renderer_paths=[r['source_renderer_path'] for r in audits[model]['skins']];material_groups=[];meshes=[]
    for i in range(len(record['skins'])):
        nodes=[n for n in old['nodes'] if n.get('skin')==i];assert len(nodes)==1
        material_groups.append([p.get('material') for p in old['meshes'][nodes[0]['mesh']]['primitives']])
    track=None
    if model=='WorldTroopSkin_NanGua':
        prep=read(OUT/'r2_cpu_source_corrections_20261119.json')['NanGua_track'];assert prep['shader_formula_eligible'];report=read(REPORT);rootcabs=[c for c,b in source.cabmap.items() if Path(b).name==Path(report['source_bundle']).name];rootcab=rootcabs[0];renderer=source.cab(rootcab)['objects'][int(prep['original_renderer_id'])].read_typetree();cab,obj=source.ptr(rootcab,renderer['m_Mesh']);mesh_refs.append({'cab':cab,'path_id':str(obj.path_id)});renderer_paths.append(prep['source_node']['path']);material_groups.append([len(g.setdefault('materials',[]))]);g['materials'].append({'name':'NanGua_OriginalTread_ShaderUV_r2','pbrMetallicRoughness':{'baseColorFactor':[1,1,1,1],'metallicFactor':0,'roughnessFactor':1}})
        matcab,matobj=source.ptr(rootcab,renderer['m_Materials'][0]);texenv=dict(matobj.read_typetree()['m_SavedProperties']['m_TexEnvs'])['_Main_Tex'];tcab,tobj=source.ptr(matcab,texenv['m_Texture']);png=folder/'original_track_texture.png';tobj.read().image.save(png);track={**prep,'texture_path':str(png),'texture_png_sha256':sha(png)}
    tos={zlib.crc32(p.encode())&0xffffffff:p for p in rest};cpu=[]
    for si,(ref,renderer_path,materials) in enumerate(zip(mesh_refs,renderer_paths,material_groups)):
        obj=source.ref(ref);tree=obj.read_typetree();h=MeshHandler(obj.read());h.process();vertices=np.asarray(h.m_Vertices,float);weights=np.asarray(h.m_BoneWeights);bones=np.asarray(h.m_BoneIndices);rigid=weights.ndim!=2 and bones.ndim==2 and bones.shape==(len(vertices),1)
        if rigid:weights=np.ones_like(bones,float)
        assert weights.ndim==bones.ndim==2 and weights.shape==bones.shape and weights.shape[1]<=4 and np.max(abs(weights.sum(1)-1))<1e-6
        bonepaths=[tos[v] for v in tree['m_BoneNameHashes']];bind=np.array([mat(v) for v in tree['m_BindPose']]);assert len(bind)==len(bonepaths)
        mesh={'name':tree['m_Name']+'_original_source_r2','primitives':[]};pos=accessor(vertices@F[:3,:3],'VEC3');attrs={'POSITION':pos};normals=np.asarray(h.m_Normals,float)
        if len(normals)==len(vertices):attrs['NORMAL']=accessor(normals[:,:3]@F[:3,:3],'VEC3')
        if h.m_Colors is not None:assert len(h.m_Colors)==len(vertices);attrs['COLOR_0']=accessor(h.m_Colors,'VEC4')
        uv=np.asarray(h.m_UV0,float);assert len(uv)==len(vertices);uv=uv.copy();uv[:,1]=1-uv[:,1];attrs['TEXCOORD_0']=accessor(uv,'VEC2');padded_i=np.zeros((len(vertices),4),int);padded_w=np.zeros((len(vertices),4));padded_i[:,:bones.shape[1]]=bones;padded_w[:,:weights.shape[1]]=weights;attrs['JOINTS_0']=accessor(padded_i,'VEC4',5123);attrs['WEIGHTS_0']=accessor(padded_w,'VEC4')
        groups=h.get_triangles();assert len(groups)==len(materials),(model,si,len(groups),len(materials))
        for triangles,material in zip(groups,materials):
            if not triangles:continue
            tri=np.asarray(triangles,int)[:,::-1].reshape(-1,1);primitive={'attributes':attrs.copy(),'indices':accessor(tri,'SCALAR',5125),'mode':4}
            if material is not None:primitive['material']=material
            mesh['primitives'].append(primitive)
        g['meshes'].append(mesh);g['skins'].append({'name':tree['m_Name']+'_original_bind','joints':[indices[p] for p in bonepaths],'skeleton':indices[''] if '' in indices else indices[paths[0]],'inverseBindMatrices':accessor(np.array([F@b@F for b in bind]).transpose(0,2,1).reshape(-1,16),'MAT4')});g['nodes'].append({'name':tree['m_Name']+'_original_mesh_r2','mesh':si,'skin':si,'extras':{'original_renderer_path':renderer_path,'original_mesh_path_id':str(obj.path_id)}});g['scenes'][0]['nodes'].append(len(g['nodes'])-1)
        max_error=0
        for test_index,frame in enumerate([None,samples['frames'][0],samples['frames'][len(samples['frames'])//2],samples['frames'][-1]]):
            pose=frame['pose'] if frame else None;world=np.array([actorworld@chain(p,rest,pose) for p in bonepaths]);expected=skin(vertices,bones,weights,world@bind);expected=(S@np.c_[expected,np.ones(len(expected))].T).T[:,:3]
            gltfworld=np.array([F@v@F for v in world]);converted=skin(vertices@F[:3,:3],bones,weights,gltfworld@np.array([F@b@F for b in bind]));actual=(H@T@np.c_[converted,np.ones(len(converted))].T).T[:,:3];max_error=max(max_error,float(np.max(abs(expected-actual))))
            lo=expected.min(0);hi=expected.max(0)
            if len(cpu)<=test_index:cpu.append({'time':None if frame is None else frame['time'],'min':lo.tolist(),'max':hi.tolist()})
            else:cpu[test_index]['min']=np.minimum(cpu[test_index]['min'],lo).tolist();cpu[test_index]['max']=np.maximum(cpu[test_index]['max'],hi).tolist()
        assert max_error<1e-10
        meshes.append({'source_mesh_name':tree['m_Name'],'source_mesh_id':str(obj.path_id),'source_renderer_path':renderer_path,'source':source.cab(ref['cab'])['source'],'vertex_count':len(vertices),'triangle_count':sum(len(t) for t in groups),'original_bone_paths':bonepaths,'implicit_single_bone_weights':rigid,'cpu_four_pose_coordinate_roundtrip_max_error':max_error,'source_bone_hash_order_preserved':True})
    def append_values(values,kind):return accessor(np.asarray(values,float),kind)
    times=append_values([[f['time']] for f in samples['frames']],'SCALAR');animation={'name':samples['name'],'samplers':[],'channels':[]};animated=sorted({p for f in samples['frames'] for p in f['pose']});assert set(animated)<=set(rest)
    for path in animated:
        for prop,field,keys,kind in [('translation','t','xyz','VEC3'),('rotation','q','xyzw','VEC4'),('scale','s','xyz','VEC3')]:
            if not any(field in f['pose'].get(path,{}) for f in samples['frames']):continue
            values=[];previous=None
            for frame in samples['frames']:
                pose=frame['pose'].get(path,{});v=list(pose.get(field,[rest[path][field][k] for k in keys]));assert 'e' not in pose
                if field=='t':v[0]*=-1
                elif field=='q':
                    v[1]*=-1;v[2]*=-1
                    if previous is not None and np.dot(previous,v)<0:v=[-x for x in v]
                    previous=v
                values.append(v)
            ai=append_values(values,kind);sampler=len(animation['samplers']);animation['samplers'].append({'input':times,'output':ai,'interpolation':'LINEAR'});animation['channels'].append({'sampler':sampler,'target':{'node':indices[path],'path':prop}})
    g['animations']=[animation];target=folder/(model+'_source_r2.glb');guard();target.write_bytes(glb_bytes(g,binary));manifest={'model':model,'name':record['name'],'key':record['key'],'revision':'source_r2','glb':str(target),'glb_sha256':sha(target),'original_glb':record['source_glb'],'original_glb_sha256':record['source_glb_sha256'],'original_glb_use':'unchanged embedded original materials and textures only; source mesh/skeleton/weights/bindposes rebuilt','original_clip_id':record['source_clip_id'],'original_avatar_id':record['source_avatar_id'],'original_clip_bundle':record['source_clip_bundle'],'source_avatar_basis':record['source_avatar_basis'],'source_actor_path':actor,'source_actor_ancestor_world':actorworld.tolist(),'source_fps':samples['fps'],'original_duration_seconds':samples['duration'],'source_sample_rate':samples['source_sample_rate'],'source_loop_time':samples['source_loop_time'],'original_body_frames':round(samples['duration']*samples['fps']),'demonstration_frames':track['combined_demonstration_cycle_frames'] if track else round(samples['duration']*samples['fps']),'source_skeletal_skin_count':len(record['skins']),'restored_extra_tread_skin':bool(track),'mesh_sources':meshes,'expected_original_pose_bounds':cpu,'holder_matrix':H.tolist(),'coordinate_basis':'Unity original -> F=mirrorX glTF; Blender glTF importer T=+90X; H=S inverse(TF) yields native world axes with vertical +Z','track':track,'source_particle_shader_fx_unrestored':True,'extra_fx_animation_unrestored':True,'native_game_runtime_claimed':False,'frozen_files_modified':False,'resources_before_build':resources};write(folder/'source_r2_manifest.json',manifest);source.close();print('SOURCE_R2_READY',model,len(meshes),manifest['demonstration_frames'],flush=True);return manifest

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('model');build(p.parse_args().model)
