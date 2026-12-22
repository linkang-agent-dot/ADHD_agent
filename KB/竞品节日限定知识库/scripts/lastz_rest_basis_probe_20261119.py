"""Inspect3conservative rest guards, preserving original data and recording rigid common bases."""
import hashlib,json
from pathlib import Path
import numpy as np
from lastz_native_cpu_prepare_20261119 import NATIVE,OUT,read,write,load,skin_globals,matrix
rows=[]
for model in ['WorldTroop_001','WorldTroop_002','WorldTroop_004']:
    p=read(NATIVE/'models'/model/'prepared.json');avatar=load(p['source_avatar_cab'])['objects'][int(p['source_avatar_id'])].read_typetree();g=skin_globals(avatar,{});hi={int(h)&0xffffffff:i for i,h in enumerate(avatar['m_Avatar']['m_AvatarSkeleton']['data']['m_ID'])};meshes=[]
    for m in p['meshes']:
        if all(mat['shader']['name']=='Survival/PlaneShadowOnly_GlobalParm' for mat in m['materials']):continue
        if m['type']!='SkinnedMeshRenderer':continue
        o=load(m['mesh_cab'])['objects'][int(m['mesh_id'])];t=o.read_typetree();hashes=t['m_BoneNameHashes'];b=np.array([[[v['e'+str(i)+str(j)] for j in range(4)] for i in range(4)] for v in t['m_BindPose']]);products=g[[hi[int(h)&0xffffffff] for h in hashes]]@b
        meshes.append({'mesh':m['mesh_name'],'source_mesh_id':m['mesh_id'],'rest_product_common_max_error':float(np.max(abs(products-products[0]))),'rest_product_identity_max_error':float(np.max(abs(products-np.eye(4)))),'first_rest_product':products[0].tolist(),'product_offsets_per_bone':[(str(h),products[i][:3,3].tolist()) for i,h in enumerate(hashes)],'source_renderer_chain':m['chain']})
    rows.append({'model':model,'meshes':meshes,'actor_chain':p['animator_chain'],'source_avatar_name':avatar['m_Name'],'source_avatar_id':p['source_avatar_id']})
write(OUT/'rest_basis_probe.json',{'rows':rows,'no_original_correction_applied':True});print(json.dumps([{'model':r['model'],'meshes':[{'mesh':m['mesh'],'commonError':m['rest_product_common_max_error'],'identityError':m['rest_product_identity_max_error'],'firstBasis':m['first_rest_product']} for m in r['meshes']]} for r in rows],ensure_ascii=False))
