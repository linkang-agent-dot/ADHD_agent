"""Read exact native FoodCar skin weights; no derived rendering or invented assignments."""
import hashlib
from pathlib import Path
from dw_single_rig_batch_20261119 import CACHE,OUT,read_json,write_json,load_bundle
from UnityPy.helpers.MeshHelper import MeshHandler
inv=read_json(OUT/'inventory.json');env,objects=load_bundle(inv['source_bundle']);renderer=objects[-3856821578561873142].read_typetree();ptr=renderer['m_Mesh'];cab=inv['externals'][ptr['m_FileID']-1].rsplit('/',1)[-1].lower();maps=read_json(CACHE/'dark_war_survival/march_motion/original_index/cab_to_bundle.json');bundle=maps[cab];path=OUT/'source'/Path(bundle).name;assert path.is_file();me,mo=load_bundle(path);obj=mo[int(ptr['m_PathID'])];mesh=obj.read();h=MeshHandler(mesh);h.process()
result={'source_path':str(path),'source_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'renderer_id':'-3856821578561873142','renderer':renderer,'mesh_id':str(obj.path_id),'vertices':h.m_Vertices,'bone_indices':h.m_BoneIndices,'bone_weights':h.m_BoneWeights,'bone_hashes':mesh.m_BoneNameHashes,'bindposes':obj.read_typetree()['m_BindPose'],'normals':h.m_Normals,'uv0':h.m_UV0,'triangles':[tri for group in h.get_triangles() for tri in group]}
write_json(OUT/'four_transform/food_native_mesh_probe.json',result)
print('vertices',len(h.m_Vertices),'indices',len(h.m_BoneIndices or []),'weights',len(h.m_BoneWeights or []),'hashes',len(mesh.m_BoneNameHashes),'bindposes',len(result['bindposes']))
print('indices_sample',(h.m_BoneIndices or [])[:8],'weights_sample',(h.m_BoneWeights or [])[:8])
