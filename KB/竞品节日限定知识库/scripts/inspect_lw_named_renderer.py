"""Bounded source audit for a named original renderer/particle object."""
import argparse,json,sys,warnings
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
ap=argparse.ArgumentParser();ap.add_argument('--id',required=True);ap.add_argument('--name',required=True);ap.add_argument('--all-renderers',action='store_true');args=ap.parse_args()
ROOT=Path(__file__).resolve().parent.parent;BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119\night')
audit=json.loads((ROOT/('美术资产/主城皮肤_批次_20261119/LastWar/DLC原根判定/'+args.id+'.json')).read_text(encoding='utf-8'))
env=UnityPy.load(Path(audit['source']['path']).read_bytes());out=[]
def full_path(go):
    names=[];seen=set()
    while go is not None:
        assert go.path_id not in seen;seen.add(go.path_id);gt=go.read_typetree();names.append(gt['m_Name']);parent=None
        for cp in gt['m_Component']:
            ref=cp.get('component',cp);obj=go.assets_file.objects[ref['m_PathID']]
            if obj.type.name not in ('Transform','RectTransform'):continue
            father=obj.read_typetree()['m_Father']['m_PathID']
            if father:
                tid=go.assets_file.objects[father].read_typetree()['m_GameObject']['m_PathID'];parent=go.assets_file.objects[tid]
            break
        go=parent
    return '/'.join(reversed(names))
for go in env.objects:
    if go.type.name!='GameObject':continue
    gt=go.read_typetree()
    if gt['m_Name']!=args.name:continue
    components=[]
    for cp in gt['m_Component']:
        cp=cp.get('component',cp);o=go.assets_file.objects[cp['m_PathID']]
        allowed=['ParticleSystem','ParticleSystemRenderer']+(['MeshRenderer','SkinnedMeshRenderer','TrailRenderer','LineRenderer','MeshFilter'] if args.all_renderers else [])
        if o.type.name not in allowed:continue
        t=o.read_typetree()
        if o.type.name=='ParticleSystemRenderer':selected={k:t.get(k) for k in ['m_Enabled','m_RenderMode','m_Materials']}
        elif o.type.name=='ParticleSystem':selected={k:t.get(k) for k in ['lengthInSec','looping','playOnAwake','InitialModule','EmissionModule','SubModule','TrailModule']}
        else:selected={k:t.get(k) for k in ['m_Enabled','m_Materials','m_Mesh','m_Positions','m_Parameters','m_Time','m_LocalAABB'] if k in t}
        components.append({'type':o.type.name,'path_id':str(o.path_id),'tree':selected})
    out.append({'name':gt['m_Name'],'path':full_path(go),'gameobject_id':str(go.path_id),'active':gt['m_IsActive'],'components':components})
target=BASE/(args.id+('_all_named_renderer_audit.json' if args.all_renderers else '_named_renderer_audit.json'));target.write_text(json.dumps({'source':audit['source'],'objects':out},ensure_ascii=False,indent=2),encoding='utf-8')
summary=[]
for r in out:
    ps=next((c['tree'] for c in r['components'] if c['type']=='ParticleSystem'),{})
    renderer=next((c['tree'] for c in r['components'] if c['type']=='ParticleSystemRenderer'),{})
    summary.append({'path':r['path'],'component_types':[c['type'] for c in r['components']],'maxParticles':ps.get('InitialModule',{}).get('maxNumParticles'),'emissionEnabled':ps.get('EmissionModule',{}).get('enabled'),'trailEnabled':ps.get('TrailModule',{}).get('enabled'),'materials':renderer.get('m_Materials')})
print(json.dumps({'output':str(target),'objects':len(out),'summary':summary},ensure_ascii=False))
