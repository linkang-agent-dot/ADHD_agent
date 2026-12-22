"""Read-only CPU comparison of exact source Mesh skinning and exported GLB rigs.

No renderer, network, image, or new source files. The small JSON is diagnostic,
not acceptance or a basis override. Source bone indices follow original Mesh
m_BoneNameHashes, never the GLB joint order.
"""
import json,struct,zipfile,zlib
from pathlib import Path
import numpy as np
from dw_multirig_batch_20261119 import CACHE,DIR,OUT,REPORT,read,write,load,original,node_matrix,trs
from UnityPy.helpers.MeshHelper import MeshHandler

S=np.array([[1,0,0,0],[0,0,1,0],[0,1,0,0],[0,0,0,1]],float)
T=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1]],float)

def chain(path,mapping,pose=None):
    m=np.eye(4)
    for p in ['']+['/'.join(path.split('/')[:i]) for i in range(1,len(path.split('/'))+1)]:
        if p not in mapping:continue
        r=mapping[p];v=(pose or {}).get(p,{})
        m=m@trs(v.get('t',[r['t'][k] for k in 'xyz']),v.get('q',[r['q'][k] for k in 'xyzw']),v.get('s',[r['s'][k] for k in 'xyz']))
    return m

def glb(path):
    raw=Path(path).read_bytes();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);offset=20+n;size=struct.unpack_from('<I',raw,offset)[0];binary=raw[offset+8:offset+8+size]
    def accessor(index):
        a=g['accessors'][index];v=g['bufferViews'][a['bufferView']];dtype=np.dtype({5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]);width={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];offset=v.get('byteOffset',0)+a.get('byteOffset',0);stride=v.get('byteStride',width*dtype.itemsize)
        values=np.ndarray((a['count'],width),dtype=dtype,buffer=binary,offset=offset,strides=(stride,dtype.itemsize)).astype(float)
        if a.get('normalized') and a['componentType']!=5126:
            values=np.maximum(values/np.iinfo(dtype).max,-1)
        assert 'sparse' not in a
        return values
    parents={c:i for i,n in enumerate(g['nodes']) for c in n.get('children',[])}
    def worlds(locals):
        out={}
        def one(i):
            if i not in out:out[i]=(one(parents[i]) if i in parents else np.eye(4))@locals[i]
            return out[i]
        for i in range(len(g['nodes'])):one(i)
        return out
    return g,accessor,worlds

def cloud_error(a,b):
    extent=max(np.linalg.norm(np.ptp(a,axis=0)),1e-12)
    if a.shape==b.shape:
        delta=np.linalg.norm(a-b,axis=1)
        if delta.max()<extent*1e-5:return {'relative_max':float(delta.max()/extent),'correspondence':'same_vertex_order','vertices':len(a)}
    # Only validation samples; do not allocate the full N*M distance matrix.
    indices=np.unique(np.linspace(0,len(a)-1,min(96,len(a))).astype(int));d=[]
    for i in indices:d.append(float(np.sqrt(np.min(np.sum((b-a[i])**2,axis=1)))))
    return {'relative_max':max(d)/extent,'relative_rms':float(np.sqrt(np.mean(np.square(d)))/extent),'correspondence':'96_or_fewer_source_vertices_to_nearest_target','vertices':[len(a),len(b)]}

def skin(vertices,indices,weights,matrices):
    v=np.c_[vertices,np.ones(len(vertices))];out=np.zeros((len(v),4))
    for slot in range(indices.shape[1]):out+=weights[:,slot,None]*np.einsum('nij,nj->ni',matrices[indices[:,slot].astype(int)],v)
    return out[:,:3]

def main():
    report=read(REPORT);cabmap=read(DIR/'original_index/cab_to_bundle.json');apk=zipfile.ZipFile(r'D:\gamelab_cache\_awm\20261117\darkwar_smoke\input\install_time_pack.apk');members={Path(n).name:n for n in apk.namelist() if not n.endswith('/')};loaded={}
    def resolve(ref):
        cab=ref['cab']
        if cab not in loaded:
            name=Path(cabmap[cab]).name;paths=[DIR/'raw_source'/name,OUT/'source'/name,Path(r'D:\gamelab_cache\dw_native_20261117\bundles')/name];p=next((p for p in paths if p.is_file()),None)
            raw=p.read_bytes() if p else apk.read(members[name]);assert len(raw)<=4*2**20
            env=load(raw);loaded[cab]=(env,{o.path_id:o for o in env.objects})
        return loaded[cab][1][int(ref['path_id'])]
    proven={r['model']:r for r in read(OUT/'world_basis_fit.json') if r['basis_verified']};per_skin={r['model']:r for r in read(OUT/'basis_diagnostics.json')};hashes={r['model']:r for r in read(OUT/'mesh_bone_hash_audit.json')};result=[]
    for record in read(OUT/'prepared.json')['records']:
        model=record['model'];folder=OUT/'models'/model;sample=read(folder/'original_walk_samples.json');rest=sample['rest'];native=read(folder/'source_transform_rest.json');actor=record['actor_path'];actor_world=chain(actor,native);parent_world=chain('/'.join(actor.split('/')[:-1]),native);tos={zlib.crc32(p.encode())&0xffffffff:p for p in rest};g,accessor,worlds=glb(record['source_glb']);glb_rest=[node_matrix(n) for n in g['nodes']];mapping={j['node']:j['original_path'] for s in record['skins'] for j in s['joint_map']};rows=[]
        for skin_record,hash_record in zip(record['skins'],hashes[model]['skins']):
            mesh_obj=resolve(hash_record['source_mesh_ref']);mesh=mesh_obj.read();tree=mesh_obj.read_typetree();handler=MeshHandler(mesh);handler.process();vertices=np.asarray(handler.m_Vertices);weights=np.asarray(handler.m_BoneWeights);indices=np.asarray(handler.m_BoneIndices);bind=np.array([[[b['e%d%d'%(r,c)] for c in range(4)] for r in range(4)] for b in tree['m_BindPose']],float);paths=[tos[h] for h in tree['m_BoneNameHashes']]
            rigid_single_index=weights.ndim!=2 and indices.ndim==2 and indices.shape==(len(vertices),1) and tree['m_VertexData']['m_Channels'][12]['dimension']==0 and tree['m_VertexData']['m_Channels'][13]['dimension']==1
            if rigid_single_index:weights=np.ones_like(indices,dtype=float)
            if weights.ndim!=2 or indices.ndim!=2:
                rows.append({'skin':skin_record['index'],'name':skin_record['name'],'source_mesh':hash_record['source_mesh_ref'],'vertex_count':len(vertices),'status':'source_mesh_has_no_decoded_boneweights_do_not_invent','source_bone_count':len(paths),'source_channel_dimensions':[c['dimension'] for c in tree['m_VertexData']['m_Channels']],'source_compressed_weight_items':tree['m_CompressedMesh']['m_Weights']['m_NumItems'],'source_other_weight_fields':{k:v if isinstance(v,(int,float,str)) else len(v) for k,v in tree.items() if ('Weight' in k or k=='m_Skin') and v is not None},'source_bindbone_world_matrix_spread':None,'comparison_to_exported_glb':[]});continue
            assert len(bind)==len(paths) and np.isfinite(vertices).all() and indices.max()<len(bind)
            source_worlds=[]
            def source_bones(frame):
                pose=frame['pose'] if frame else None
                return np.array([(actor_world if record['source_avatar_id'] else parent_world)@chain(path,rest,pose) for path in paths])
            bones=source_bones(None);bind_world=bones@bind;bind_spread=float(np.max(np.abs(bind_world-bind_world[:1])));native_rest=skin(vertices,indices,weights,bind_world)
            mesh_nodes=[(i,n) for i,n in enumerate(g['nodes']) if n.get('skin')==skin_record['index']];assert mesh_nodes
            glb_skin=g['skins'][skin_record['index']];ib=accessor(glb_skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);primitives=[];seen=set()
            for node,n in mesh_nodes:
                for primitive in g['meshes'][n['mesh']]['primitives']:
                    attrs=primitive['attributes'];key=(attrs['POSITION'],attrs['JOINTS_0'],attrs['WEIGHTS_0'])
                    if key not in seen:seen.add(key);primitives.append(tuple(accessor(a) for a in key))
            local_fit=next(r for r in per_skin[model]['skins'] if r['skin']==skin_record['index'])['native'];basis=proven.get(model) or (local_fit if local_fit['relative_max_error'] is not None and local_fit['relative_max_error']<1e-4 else None)
            stats={'skin':skin_record['index'],'name':skin_record['name'],'source_mesh':hash_record['source_mesh_ref'],'vertex_count':len(vertices),'source_weight_encoding':'original one rigid bone index per vertex, no weight stream, exact implicit unit weight' if rigid_single_index else 'original explicit weight stream','source_weight_sum_max_error':float(np.max(abs(weights.sum(1)-1))),'source_bindbone_world_matrix_spread':bind_spread,'bindbone_world_uniform':bind_spread<1e-5,'comparison_basis':'frozen_combined_rigid' if model in proven else 'per_skin_rigid_diagnostic_only' if basis else None,'comparison_to_exported_glb':[]}
            for frame in [None,sample['frames'][0],sample['frames'][len(sample['frames'])//2],sample['frames'][-1]]:
                source=skin(vertices,indices,weights,source_bones(frame)@bind);source=(S@np.c_[source,np.ones(len(source))].T).T[:,:3]
                assert np.isfinite(source).all()
                if frame is None:source_worlds.append(source)
                stats.setdefault('source_samples',[]).append({'time':None if frame is None else frame['time'],'bounds':[source.min(0).tolist(),source.max(0).tolist()]})
                if basis is None:continue
                locals=[m.copy() for m in glb_rest]
                if frame:
                    for node,path in mapping.items():
                        r=rest[path];v=frame['pose'].get(path,{})
                        locals[node]=glb_rest[node]@np.linalg.inv(S@original(r)@S)@S@trs(v.get('t',[r['t'][k] for k in 'xyz']),v.get('q',[r['q'][k] for k in 'xyzw']),v.get('s',[r['s'][k] for k in 'xyz']))@S
                global_pose=worlds(locals);mat=np.array([global_pose[j]@b for j,b in zip(glb_skin['joints'],ib)]);target=np.concatenate([skin(v,i,w,mat) for v,i,w in primitives]);transform=np.array(basis['matrix'])@T;target=(transform@np.c_[target,np.ones(len(target))].T).T[:,:3]
                stats['comparison_to_exported_glb'].append({'time':None if frame is None else frame['time'],**cloud_error(source,target)})
            rows.append(stats)
        result.append({'model':model,'name':record['name'],'skins':rows,'source_bone_order':'original Mesh m_BoneNameHashes resolved by exact CRC32 source hierarchy paths','not_acceptance':True});write(OUT/'cpu_skinning_diagnostic.json',{'records':result,'images_written':False,'source_files_modified':False,'warning':'Direct source mesh skinning compared in memory only; this does not validate materials/FX, decide rest selection, or authorize a renderer basis override.'});print(model,[(r['skin'],r['source_bindbone_world_matrix_spread'],[round(c['relative_max'],6) for c in r['comparison_to_exported_glb']]) for r in rows],flush=True)
    apk.close()

if __name__=='__main__':main()
