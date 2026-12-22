import json,struct,sys
from pathlib import Path
from mathutils import Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent));from render_original_march_walk import node_matrix
B=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\dark_war_survival\march_motion\batch_20261119_single_rig');rows=[]
for p in (B/'models').glob('*/*.glb'):
    if '_original_walk' in p.stem:continue
    raw=p.read_bytes();size=struct.unpack_from('<I',raw,12)[0];d=json.loads(raw[20:20+size]);binary=raw[28+size:]
    if len(d.get('skins',[]))!=1:continue
    skin=d['skins'][0];a=d['accessors'][skin['inverseBindMatrices']];view=d['bufferViews'][a['bufferView']];offset=view.get('byteOffset',0)+a.get('byteOffset',0)
    ibm=[]
    for i in range(a['count']):
        v=struct.unpack_from('<16f',binary,offset+i*64);ibm.append(Matrix([v[k::4] for k in range(4)]))
    parents={c:i for i,n in enumerate(d['nodes']) for c in n.get('children',[])};cache={}
    def world(i):
        if i not in cache:cache[i]=(world(parents[i]) if i in parents else Matrix.Identity(4))@node_matrix(d['nodes'][i])
        return cache[i]
    mesh_indices=[i for i,n in enumerate(d['nodes']) if n.get('skin')==0]
    matrices=[world(j)@bind for j,bind in zip(skin['joints'],ibm)]
    differences=[max(abs(m[r][c]-matrices[0][r][c]) for r in range(4) for c in range(4)) for m in matrices]
    row={'model':p.parent.name,'rest_bind_products_max_difference':max(differences),'mesh_worlds':[[list(r) for r in world(i)] for i in mesh_indices],'first_bind_product':[list(r) for r in matrices[0]],'joint_differences':differences}
    rows.append(row);print(row['model'],row['rest_bind_products_max_difference'],flush=True)
(B/'basis_probe/bind_pose_audit.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
