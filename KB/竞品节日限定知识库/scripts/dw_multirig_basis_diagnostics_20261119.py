"""Compare native source basis methods per exported skin without Blender or rendering."""
import json,struct
import numpy as np
from dw_multirig_batch_20261119 import OUT,read,write,original,node_matrix
S=np.array([[1,0,0,0],[0,0,1,0],[0,1,0,0],[0,0,0,1]],dtype=float)
T=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1]],dtype=float)
def chain(path,rest):
    m=np.eye(4)
    for p in ['']+['/'.join(path.split('/')[:i]) for i in range(1,len(path.split('/'))+1)]:
        if p in rest:m=m@original(rest[p])
    return m
def fit(x,y):
    x=np.asarray(x);y=np.asarray(y);xm=x.mean(0);ym=y.mean(0);xc=x-xm;yc=y-ym
    if np.sum(xc*xc)<1e-15:
        return {'underdetermined':True,'relative_max_error':None,'scale':None,'matrix':None,'extent':float(np.linalg.norm(y.max(0)-y.min(0))),'points':len(x)}
    u,sv,vt=np.linalg.svd(xc.T@yc);r=vt.T@u.T
    if np.linalg.det(r)<0:vt[-1]*=-1;r=vt.T@u.T
    scale=float(np.sum((xc@r.T)*yc)/np.sum(xc*xc));tr=ym-scale*r@xm
    err=np.linalg.norm(scale*x@r.T+tr-y,axis=1);extent=float(np.linalg.norm(y.max(0)-y.min(0)))
    m=np.eye(4);m[:3,:3]=scale*r;m[:3,3]=tr
    design=np.c_[x,np.ones(len(x))];coeff,_,rank,_=np.linalg.lstsq(design,y,rcond=None);ae=np.linalg.norm(design@coeff-y,axis=1);am=np.eye(4);am[:3,:]=coeff.T
    return {'relative_max_error':float(err.max()/extent),'scale':scale,'matrix':m.tolist(),'extent':extent,'points':len(x),'affine':{'rank':int(rank),'relative_max_error':float(ae.max()/extent),'matrix':am.tolist(),'axis_singular_values':np.linalg.svd(am[:3,:3],compute_uv=False).tolist(),'determinant':float(np.linalg.det(am[:3,:3]))}}
result=[]
for record in read(OUT/'prepared.json')['records']:
    folder=OUT/'models'/record['model'];raw=(folder/(record['model']+'.glb')).read_bytes();g=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
    parents={c:i for i,n in enumerate(g['nodes']) for c in n.get('children',[])};globals={};samples=read(folder/'original_walk_samples.json');rest=samples['rest'];native=read(folder/'source_transform_rest.json');actor=record['actor_path']
    def world(i):
        if i not in globals:globals[i]=(world(parents[i]) if i in parents else np.eye(4))@node_matrix(g['nodes'][i])
        return globals[i]
    rows=[];allpoints={mode:([],[]) for mode in ['avatar','native']}
    for skin in record['skins']:
        row={'skin':skin['index'],'name':skin['name'],'nodes':[]};points={mode:([],[]) for mode in allpoints}
        for joint in skin['joint_map']:
            p=joint['original_path'];full=actor+('/'+p if p else '');x=(T@world(joint['node']))[:3,3]
            avatar=(chain(actor,native)@chain(p,rest)) if record['source_avatar_id'] else chain('/'.join(actor.split('/')[:-1]),native)@chain(p,rest)
            native_pose=chain(full,native) if full in native else avatar
            for mode,source in [('avatar',avatar),('native',native_pose)]:points[mode][0].append(x);points[mode][1].append((S@source)[:3,3])
            row['nodes'].append({'node':joint['node'],'name':joint['name'],'original_path':p,'native_rest_present':full in native})
        for mode,(x,y) in points.items():
            row[mode]=fit(x,y);allpoints[mode][0].extend(x);allpoints[mode][1].extend(y)
        rows.append(row)
    data={'model':record['model'],'name':record['name'],'combined':{mode:fit(x,y) for mode,(x,y) in allpoints.items()},'skins':rows};result.append(data)
    print(record['name'],'per_skin',[(r['skin'],r['avatar']['relative_max_error'],r['avatar'].get('affine',{}).get('relative_max_error'),r['avatar'].get('affine',{}).get('rank'),r['avatar'].get('affine',{}).get('axis_singular_values')) for r in rows],flush=True)
write(OUT/'basis_diagnostics.json',result)
