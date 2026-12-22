"""Restore only original omitted skin attributes after proving source vertex order."""
import hashlib,json,struct,zlib
from pathlib import Path
import numpy as np
from dw_four_transform_batch_20261119 import OUT,read_json,write_json,mat
folder=OUT/'models/WorldTroopSkin_FoodCar';src=folder/'WorldTroopSkin_FoodCar.glb';raw=src.read_bytes();size=struct.unpack_from('<I',raw,12)[0];d=json.loads(raw[20:20+size]);blen=struct.unpack_from('<I',raw,20+size)[0];binary=bytearray(raw[28+size:28+size+blen]);native=read_json(OUT/'food_native_mesh_probe.json');samples=read_json(folder/'original_walk_samples.json')
def accessor(i):
    a=d['accessors'][i];v=d['bufferViews'][a['bufferView']];width={'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16,'SCALAR':1}[a['type']];dtype={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']];return np.frombuffer(binary,dtype=dtype,count=a['count']*width,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape((-1,width)).copy()
nodes=[n for n in d['nodes'] if 'mesh' in n];assert len(nodes)==1 and 'skin' not in nodes[0];prim=d['meshes'][nodes[0]['mesh']]['primitives'];assert len(prim)==1;prim=prim[0];uv=accessor(prim['attributes']['TEXCOORD_0']);nativeuv=np.array(native['uv0']);assert uv.shape==nativeuv.shape
uv_error=float(np.max(abs(uv-nativeuv)));uvflip_error=float(np.max(abs(uv-np.column_stack([nativeuv[:,0],1-nativeuv[:,1]]))));assert min(uv_error,uvflip_error)<1e-6,('Original vertex order cannot be proven from UV',uv_error,uvflip_error)
joints=d['skins'][0]['joints'];hashpaths={zlib.crc32(p.encode()):p for p in samples['rest']};jointnames=[d['nodes'][j]['name'] for j in joints];hashjoint={h:jointnames.index(hashpaths[h].rsplit('/',1)[-1]) for h in native['bone_hashes']};mapping=[hashjoint[h] for h in native['bone_hashes']];assert len(mapping)==len(joints)==16 and len(set(mapping))==16
parents={c:i for i,n in enumerate(d['nodes']) for c in n.get('children',[])};worlds={}
def world(j):
    if j not in worlds:
        n=d['nodes'][j];m=np.array(n['matrix']).reshape((4,4),order='F') if 'matrix' in n else mat(dict(zip('xyz',n.get('translation',[0,0,0]))),dict(zip('xyzw',n.get('rotation',[0,0,0,1]))),dict(zip('xyz',n.get('scale',[1,1,1]))));worlds[j]=(world(parents[j]) if j in parents else np.eye(4))@m
    return worlds[j]
ib=accessor(d['skins'][0]['inverseBindMatrices']);mesh_index=next(i for i,n in enumerate(d['nodes']) if n is nodes[0]);mesh_world=world(mesh_index);products=[world(j)@ib[k].reshape((4,4),order='F') for k,j in enumerate(joints)];bind_error=max(float(np.max(abs(p-mesh_world))) for p in products);bind_common_error=max(float(np.max(abs(p-products[0]))) for p in products);assert bind_common_error<1e-5,('Dormant source skin bind matrices lack a common rest basis',bind_common_error)
# The source exporter baked its mesh into scene space but left an unreferenced skin
# in its earlier common rest basis. One mathematically determined common right
# correction makes the exact original indices/weights preserve that exported rest.
bind_correction=np.linalg.inv(products[0])@mesh_world
corrected_ib=np.array([(ib[k].reshape((4,4),order='F')@bind_correction).reshape(16,order='F') for k in range(len(joints))],dtype='<f4')
corrected_error=max(float(np.max(abs(world(j)@corrected_ib[k].reshape((4,4),order='F')-mesh_world))) for k,j in enumerate(joints));assert corrected_error<1e-5
indices=np.array(native['bone_indices'],dtype=int);weights=np.array(native['bone_weights'],dtype=float);count=accessor(prim['attributes']['POSITION']).shape[0];assert count==len(indices)==len(weights)==len(nativeuv);assert indices.shape==weights.shape==(count,2);assert np.max(abs(weights.sum(1)-1))<1e-6 and np.min(weights)>=0
ji=np.zeros((count,4),dtype='<u2');ww=np.zeros((count,4),dtype='<f4')
for i in range(count):
    for k in range(2):ji[i,k]=mapping[indices[i,k]];ww[i,k]=weights[i,k]
def add(array,kind,component):
    while len(binary)%4:binary.append(0)
    offset=len(binary);binary.extend(array.tobytes());view=len(d['bufferViews']);d['bufferViews'].append({'buffer':0,'byteOffset':offset,'byteLength':array.nbytes});idx=len(d['accessors']);d['accessors'].append({'bufferView':view,'componentType':component,'count':len(array),'type':kind});return idx
prim['attributes']['JOINTS_0']=add(ji,'VEC4',5123);prim['attributes']['WEIGHTS_0']=add(ww,'VEC4',5126);d['skins'][0]['inverseBindMatrices']=add(corrected_ib,'MAT4',5126);nodes[0]['skin']=0;d['buffers'][0]['byteLength']=len(binary);jb=json.dumps(d,separators=(',',':')).encode();jb+=b' '*((-len(jb))%4);binary+=b'\0'*((-len(binary))%4);output=struct.pack('<III',0x46546c67,2,12+8+len(jb)+8+len(binary))+struct.pack('<II',len(jb),0x4e4f534a)+jb+struct.pack('<II',len(binary),0x004e4942)+binary;target=folder/'WorldTroopSkin_FoodCar_native_skin.glb';target.write_bytes(output)
e={'original_unbound_glb':str(src),'original_unbound_glb_sha256':hashlib.sha256(raw).hexdigest(),'derived_glb':str(target),'derived_glb_sha256':hashlib.sha256(output).hexdigest(),'native_mesh_source':native['source_path'],'native_mesh_source_sha256':native['source_sha256'],'native_mesh_id':native['mesh_id'],'vertex_count':count,'native_weight_slots':2,'gltf_slots':4,'zero_padding_only':True,'vertex_order_uv_max_error':uv_error,'vertex_order_flipped_v_max_error':uvflip_error,'native_bone_hash_to_existing_joint_index':mapping,'existing_inverse_bind_rest_max_error':bind_error,'existing_inverse_bind_common_basis_max_error':bind_common_error,'common_inverse_bind_basis_correction':bind_correction.tolist(),'corrected_inverse_bind_rest_max_error':corrected_error,'unchanged':'Original GLB positions,normals,UVs,triangles,material and joint hierarchy unchanged. Exact original bone indices/weights padded with0 and node.skin assigned. Exporter dormant skin bind matrices corrected by one algebraic common right-transform to preserve its baked exported rest, residual explicitly checked. No synthetic Avatar.'};write_json(folder/'native_skin_restoration.json',e);print(json.dumps(e,ensure_ascii=False))
