"""Trace the exact original default-world prefab across CAB boundaries to its visual model."""
import hashlib,json,sys,warnings
from pathlib import Path
from collections import Counter
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/D主城特效_20261120/01a1f788';E=Path('E:/CompetitorRender/DCityFX_01a1f788_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
candidate=read(A/'default_city_candidate.json');inventory=read(A/'default_cache_inventory.json')
sources={r['name']:Path(r['path']) for r in inventory['existing']}
receipts=read(E/'default_fetch_result/out/receipt.json')
sources.update({r['name']:E/'default_fetch_result/out'/r['name'] for r in receipts if r['accepted']})
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
loaded={};cabmap={};owners={};containers=[]
for name,path in sources.items():
    env=UnityPy.load(path.read_bytes());loaded[name]=env
    for o in env.objects:
        cabmap[o.assets_file.name.lower()]=o.assets_file;owners[o.assets_file.name.lower()]=name
        if o.type.name=='AssetBundle':
            for k,v in o.read_typetree()['m_Container']:
                containers.append(dict(path=k,bundle=name,owner=o,ptr=v['asset']))
def resolve(owner,ptr):
    if not ptr['m_PathID']:return None
    sf=owner.assets_file
    if ptr['m_FileID']:
        external=sf.externals[ptr['m_FileID']-1].path.rsplit('/',1)[-1].lower()
        if external not in cabmap:raise KeyError(('unavailable_external_CAB',external))
        sf=cabmap[external]
    return sf.objects[ptr['m_PathID']]
def objkey(o):return (o.assets_file.name.lower(),o.path_id)
root=next(c for c in containers if c['path'].lower()==candidate['path'] and resolve(c['owner'],c['ptr']).type.name=='GameObject')
go=resolve(root['owner'],root['ptr']);gt=go.read_typetree();transform=next(resolve(go,cp.get('component',cp)) for cp in gt['m_Component'] if resolve(go,cp.get('component',cp)).type.name=='Transform')
todo=[(transform,'',[])];nodes=[];seen=set();gaps=[]
while todo:
    tr,path,ancestors=todo.pop();key=objkey(tr)
    if key in seen:raise ValueError(('cycle_or_duplicate_transform',key))
    seen.add(key);tt=tr.read_typetree();g=resolve(tr,tt['m_GameObject']);gdata=g.read_typetree();name=gdata['m_Name'];full=path+'/'+name if path else name;components=[]
    for cp in gdata['m_Component']:
        o=resolve(g,cp.get('component',cp));entry=dict(type=o.type.name,path_id=str(o.path_id),cab=o.assets_file.name,bundle=owners[o.assets_file.name.lower()])
        if o.type.name=='MonoBehaviour':
            ct=o.read_typetree()
            try:
                s=resolve(o,ct['m_Script']);entry['script']=s.read_typetree() if s else None
            except KeyError as ex:entry['unresolved_script']=str(ex)
        components.append(entry)
    native_paths=[dict(path=c['path'],bundle=c['bundle']) for c in containers if objkey(resolve(c['owner'],c['ptr']))==objkey(g)]
    nodes.append(dict(path=full,name=name,active=gdata['m_IsActive'],source_cab=g.assets_file.name,source_path_id=str(g.path_id),source_bundle=owners[g.assets_file.name.lower()],local_transform={k:tt[k] for k in ['m_LocalPosition','m_LocalRotation','m_LocalScale']},components=components,source_container_paths=native_paths))
    for ptr in reversed(tt['m_Children']):
        try:child=resolve(tr,ptr);todo.append((child,full,ancestors+[key]))
        except KeyError as ex:gaps.append(dict(parent=full,ptr=ptr,error=str(ex)))
report=dict(root=candidate['path'],root_source=str(sources[root['bundle']]),nodes=nodes,unresolved_children=gaps,missing_optional_sources=[r for r in receipts if not r['accepted']],counts=dict(Counter(c['type'] for n in nodes for c in n['components'])))
(A/'LW默认主城_跨包原树.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(dict(nodes=len(nodes),gaps=gaps,counts=report['counts'],visual_candidates=[dict(path=n['path'],bundle=n['source_bundle'],containers=n['source_container_paths'],components=[c.get('script',{}).get('m_ClassName',c['type']) for c in n['components']]) for n in nodes if 'normal' in n['name'].lower() or n['source_container_paths'] or any(c['type'] in ['MeshRenderer','SkinnedMeshRenderer'] for c in n['components'])]),ensure_ascii=False,indent=2))
