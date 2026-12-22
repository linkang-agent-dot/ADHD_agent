"""Fit a uniform world-basis transform using exact GLB-joint / original Avatar-rest correspondences."""
import json,struct,sys
from pathlib import Path
import numpy as np
from mathutils import Matrix,Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_original_march_walk import node_matrix,original,S
B=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\dark_war_survival\march_motion\batch_20261119_single_rig')
sources=json.loads((B/'basis_probe/source_basis.json').read_text(encoding='utf-8'));out=[]
inventory={r['model']:r for r in json.loads((B/'inventory.json').read_text(encoding='utf-8'))['rows']}
T=Matrix.Rotation(np.pi/2,4,'X')
for row in sources:
    name=row['model'];p=B/'models'/name/(name+'.glb');raw=p.read_bytes();d=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
    rest=json.loads((p.parent/'original_walk_samples.json').read_text(encoding='utf-8'))['rest'];paths={k.rsplit('/',1)[-1]:k for k in rest}
    parents={c:i for i,n in enumerate(d['nodes']) for c in n.get('children',[])};globals={}
    def gltf_world(i):
        if i not in globals:globals[i]=(gltf_world(parents[i]) if i in parents else Matrix.Identity(4))@node_matrix(d['nodes'][i])
        return globals[i]
    def source_world(path):
        prefix=['']+['/'.join(path.split('/')[:i]) for i in range(1,len(path.split('/'))+1)]
        result=Matrix.Identity(4)
        for k in prefix:
            if k in rest:result=result@original(rest[k])
        return result
    actor=Matrix.Identity(4)
    names={m['game_object'] for m in inventory[name]['motion_components'] if m['type']=='Animator' and int(m['data'].get('m_Avatar',{}).get('m_PathID',0))}
    actors=[a for a in row['actors'] if a['animator'] in names]
    assert len(actors)==1
    for t in actors[0]['chain']:actor=actor@original(t)
    pairs=[]
    for j in d['skins'][0]['joints']:
        path=paths[d['nodes'][j]['name']]
        a=T@gltf_world(j).translation;b=S@(actor@source_world(path)).translation
        pairs.append({'joint':d['nodes'][j]['name'],'source_path':path,'glb_world':list(a),'unity_world_in_zup':list(b)})
    x=np.array([r['glb_world'] for r in pairs]);y=np.array([r['unity_world_in_zup'] for r in pairs]);xm=x.mean(0);ym=y.mean(0);xc=x-xm;yc=y-ym
    u,s,vt=np.linalg.svd(xc.T@yc);r=vt.T@u.T
    if np.linalg.det(r)<0:vt[-1]*=-1;r=vt.T@u.T
    scale=float(np.sum((xc@r.T)*yc)/np.sum(xc*xc));translation=ym-scale*r@xm
    transformed=scale*x@r.T+translation;errors=np.linalg.norm(transformed-y,axis=1);extent=float(np.linalg.norm(y.max(0)-y.min(0)))
    matrix=Matrix.Identity(4)
    for i in range(3):
        for j in range(3):matrix[i][j]=float(scale*r[i,j])
        matrix[i][3]=float(translation[i])
    result={'model':name,'matrix':[list(v) for v in matrix],'anchor_count':len(pairs),'scale':scale,'rms_error':float(np.sqrt(np.mean(errors*errors))),'max_error':float(errors.max()),'extent':extent,'relative_max_error':float(errors.max()/extent),'rotation_degrees':[float(v*180/np.pi) for v in matrix.to_euler()],'source_applyRootMotion':row['actors'][0]['applyRootMotion'],'basis_verified':bool(errors.max()/extent<.0001),'pairs':pairs,'method':'Exact original source Avatar skeleton rest global points + native prefab Animator ancestor TRS; rigid similarity fit to raw GLB joint world points converted with standard glTF Y-up to Blender Z-up. No clip alteration or eye-selected rotation.'}
    out.append(result);print(name,result['relative_max_error'],result['rotation_degrees'],flush=True)
(B/'basis_probe/world_basis_fit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
