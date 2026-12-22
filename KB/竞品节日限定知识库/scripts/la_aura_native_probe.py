"""Inspect six small observed original aura bundles, not converted player outputs."""
import concurrent.futures
import hashlib
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path
from la_aura_probe import fetch,BASE

sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
KB=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库')
OUT=KB/'美术资产/LA_主城特效原链'
INDEX=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\last_asylum\city_presentation')
containers=json.loads((INDEX/'original_index/containers.json').read_text(encoding='utf-8-sig'))
meta=json.loads((INDEX/'original_index/bundles_meta.json').read_text(encoding='utf-8-sig'))
directory=json.loads((INDEX/'rawdir_8803c3cc0718.json').read_text(encoding='utf-8-sig'))
urls={x['name']:x['url'] for x in directory['items']}
records=json.loads((KB/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8-sig'))['records']
records=[r for r in records if r.get('project')=='last_asylum' and r.get('skin_id') in ['2004','2005','2006','2007','2008','2009']]
jobs=[]
for r in records:
    path=('assets/resourcesdata/'+r['resource_keys']['model']).lower()
    source=containers[path]; bundle=source['bundle']; info=meta[bundle]
    assert info['size'] < 2_000_000
    url=urls[bundle.split('/')[-1]]
    jobs.append((r,path,source,info,url))
assert sum(j[3]['size'] for j in jobs)<7_000_000
def download(job):
    r,path,source,info,url=job
    file=BASE/'native'/source['bundle'].split('/')[-1]
    if not file.exists(): fetch('download','native/'+file.name,parse=False,url=url)
    assert file.exists() and file.stat().st_size==info['size']
    return file
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool: files=list(pool.map(download,jobs))
def normalized(value):
    if isinstance(value,dict): return {k:normalized(v) for k,v in value.items()}
    if isinstance(value,list): return [normalized(v) for v in value]
    if isinstance(value,int) and abs(value)>2**53-1:return str(value)
    if isinstance(value,float) and not math.isfinite(value):return 'NaN' if math.isnan(value) else ('Infinity' if value>0 else '-Infinity')
    if isinstance(value,str):return value.encode('utf-8','backslashreplace').decode('utf-8')
    return value
rows=[]
for (r,path,source,info,url),file in zip(jobs,files):
    raw=file.read_bytes(); payload=raw[8:] if raw.startswith(b'UnityRawUnityFS') else raw
    env=UnityPy.load(payload); objects={o.path_id:o for o in env.objects}; trees={}; errors=[]
    asset_bundle=next(o for o in env.objects if o.type.name=='AssetBundle').read_typetree()
    root_candidates=[v['asset']['m_PathID'] for k,v in asset_bundle['m_Container'] if k==path and v['asset']['m_FileID']==0 and objects[v['asset']['m_PathID']].type.name=='GameObject']
    assert len(set(root_candidates))==1,(path,root_candidates)
    actual_root_id=root_candidates[0]
    for o in env.objects:
        if o.type.name in ['GameObject','Transform','RectTransform','MonoScript','MonoBehaviour','PlayableDirector','Material','TextAsset']:
            try:trees[o.path_id]=o.read_typetree()
            except Exception as ex:errors.append(dict(path_id=str(o.path_id),type=o.type.name,error=str(ex)))
    scripts={pid:t for pid,t in trees.items() if objects[pid].type.name=='MonoScript'}
    monos=[]; text_assets=[]; materials=[]; directors=[]
    for pid,t in trees.items():
        typ=objects[pid].type.name
        if typ=='MonoBehaviour':
            pointer=t.get('m_Script',{}); script=scripts.get(pointer.get('m_PathID'),{})
            monos.append(dict(path_id=str(pid),name=t.get('m_Name'),class_name=script.get('m_ClassName'),namespace=script.get('m_Namespace'),assembly=script.get('m_AssemblyName'),data=t))
        elif typ=='TextAsset':
            content=t.get('m_Script',''); content=content if isinstance(content,str) else bytes(content).decode('utf-8','replace')
            versions=re.findall(r'"spine"\s*:\s*"([^"]+)"|(?<!\d)([34]\.[0-9]+\.[0-9]+)',content[:800])
            skeleton_summary={}
            if content.lstrip().startswith('{'):
                try:
                    skel=json.loads(content); skeleton_summary=dict(skeleton=skel.get('skeleton'),animations=list(skel.get('animations',{})),bones=len(skel.get('bones',[])),skins_type=type(skel.get('skins')).__name__)
                except Exception:pass
            text_assets.append(dict(path_id=str(pid),name=t.get('m_Name'),byte_count=len(content.encode('utf-8','replace')),header=content[:180],version_candidates=versions,skeleton_summary=skeleton_summary))
        elif typ=='Material':materials.append(dict(path_id=str(pid),name=t.get('m_Name'),shader=t.get('m_Shader'),saved_properties=t.get('m_SavedProperties')))
        elif typ=='PlayableDirector':directors.append(dict(path_id=str(pid),data=t))
    selected=[]; external_children=[]
    transforms={pid:t for pid,t in trees.items() if objects[pid].type.name in ['Transform','RectTransform']}
    by_go={t['m_GameObject']['m_PathID']:pid for pid,t in transforms.items()}
    queue=[by_go[actual_root_id]]; seen=set()
    while queue:
        pid=queue.pop(0)
        if pid in seen:continue
        seen.add(pid); tr=transforms[pid]; go=trees[tr['m_GameObject']['m_PathID']]
        selected.append(dict(path_id=str(tr['m_GameObject']['m_PathID']),name=go.get('m_Name'),components=[dict(path_id=str(c['component']['m_PathID']),type=objects[c['component']['m_PathID']].type.name) for c in go['m_Component'] if c['component']['m_FileID']==0 and c['component']['m_PathID'] in objects]))
        for child in tr.get('m_Children',[]):
            if child['m_FileID']==0 and child['m_PathID'] in transforms:queue.append(child['m_PathID'])
            else:external_children.append(child)
    row=dict(skin_id=r['skin_id'],name=r['name'],configured_world_path=path,source_root=dict(bundle=source['bundle'],cab=source['cab'],path_id=str(actual_root_id),index_path_id=str(source['pathId']),index_target_type=objects[source['pathId']].type.name),original_file=str(file),observed_url=url,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),engine=str(next(iter(env.files.values())).version) if hasattr(next(iter(env.files.values())),'version') else 'see metadata',
        bundle_type_counts=dict(Counter(o.type.name for o in env.objects)),selected_nodes=selected,selected_component_counts=dict(Counter(c['type'] for n in selected for c in n['components'])),external_children=external_children,directors=directors,monobehaviours=monos,text_assets=text_assets,materials=materials,scripts=[dict(path_id=str(pid),data=t) for pid,t in scripts.items()],deps_bundle=[dict(bundle=b,bytes=meta.get(b,{}).get('size'),types=meta.get(b,{}).get('types')) for b in info['deps_bundle']],parse_errors=errors)
    row['bundle_format_version']=row['engine']
    row['engine']=next(iter(objects.values())).assets_file.unity_version
    rows.append(normalized(row))
    print(r['skin_id'],r['name'],'PS',row['selected_component_counts'].get('ParticleSystem'),[(m['namespace'],m['class_name'],m['name']) for m in monos],'TEXT',[(t['name'],t['version_candidates']) for t in text_assets],flush=True)
OUT.mkdir(parents=True,exist_ok=True)
(OUT/'六款原根_原生组件与引用.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
print('NEW_BYTES_TOTAL',sum(p.stat().st_size for p in BASE.rglob('*') if p.is_file()))
