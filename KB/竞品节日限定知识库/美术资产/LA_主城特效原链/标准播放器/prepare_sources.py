"""Offline only: prepare three exact standard-aura roots and complete cached dependencies."""
import hashlib
import json
import sys
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy

KB=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库'); HERE=Path(__file__).resolve().parent
SCRIPTS=KB/'scripts/android_original_preview/aura_standard_v1'; SCRIPTS.mkdir(parents=True,exist_ok=True)
rows=json.loads((HERE.parent/'六款原根_原生组件与引用.json').read_text(encoding='utf-8'))
dependency=json.loads((HERE.parent/'Timeline_Spine_Shader依赖核查.json').read_text(encoding='utf-8'))
rows=[r for r in rows if r['skin_id'] in ('2004','2005','2007')]
available={f['bundle']:f for f in dependency['source_files']}
index=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\last_asylum\city_presentation/original_index')
meta=json.loads((index/'bundles_meta.json').read_text(encoding='utf-8-sig'))
required=set(r['source_root']['bundle'] for r in rows); queue=list(required)
while queue:
    bundle=queue.pop(0)
    for child in meta[bundle]['deps_bundle']:
        if child not in required: required.add(child); queue.append(child)
bundles=[];missing=[]
for bundle in sorted(required):
    entry=available.get(bundle); path=Path(entry['path']) if entry else None
    present=path is not None and path.is_file()
    actual=hashlib.sha256(path.read_bytes()).hexdigest() if present else ''
    valid=present and actual==entry['sha256']
    if not valid:missing.append(bundle)
    bundles.append(dict(bundle=bundle,relativePath='bundles/'+bundle,sha256=entry['sha256'] if entry else '',sourcePath=str(path) if path else '',ready=valid,bytes=path.stat().st_size if present else meta[bundle]['size']))
specs=[];evidence=[]
for row in rows:
    root_bundle=row['source_root']['bundle']; path=Path(available[root_bundle]['path']); raw=path.read_bytes()
    env=UnityPy.load(raw[8:] if raw.startswith(b'UnityRawUnityFS') else raw)
    objects={o.path_id:o for o in env.objects}; selected={int(c['path_id']) for n in row['selected_nodes'] for c in n['components']}
    ps=[];animators=[];reasons=[]
    for pid in selected:
        obj=objects[pid]
        if obj.type.name=='ParticleSystem':
            tree=obj.read_typetree(); module=tree.get('SubModule')
            verified=module is not None and not module.get('enabled',False)
            ps.append(dict(path_id=str(pid),subemitters_source_disabled=verified,play_on_awake=tree.get('playOnAwake'),looping=tree.get('looping')))
            if not verified:reasons.append('Unverified/enabled source sub-emitter: '+str(pid))
        elif obj.type.name=='Animator':
            tree=obj.read_typetree(); controller=tree.get('m_Controller',{}); avatar=tree.get('m_Avatar',{})
            animators.append(dict(path_id=str(pid),controller={k:str(v) if k=='m_PathID' else v for k,v in controller.items()},avatar={k:str(v) if k=='m_PathID' else v for k,v in avatar.items()},enabled=tree.get('m_Enabled')))
            if controller.get('m_PathID',0):reasons.append('Animator controller requires independent source-state contract: '+str(pid))
    counts=row['selected_component_counts']; names={m['class_name'] for m in row['monobehaviours']}
    expected_names={'TimelineAsset','ControlTrack','ControlPlayableAsset'} if row['skin_id']!='2007' else set()
    if names!=expected_names:reasons.append('Unexpected native asset Mono classes: '+str(names))
    if counts.get('MonoBehaviour',0):reasons.append('Attached original custom MonoBehaviour requires source implementation')
    go_ids={n['path_id'] for n in row['selected_nodes']}
    for director in row['directors']:
        refs=dict(director['data']['m_ExposedReferences']['m_References'])
        for m in row['monobehaviours']:
            if m['class_name']!='ControlPlayableAsset':continue
            data=m['data']; objref=refs.get(data['sourceGameObject']['exposedName'])
            if int(data['prefabGameObject']['m_PathID'])!=0 or objref is None or objref['m_FileID']!=0 or str(objref['m_PathID']) not in go_ids: reasons.append('Unverified spawning/external Control target: '+m['path_id'])
    root_required={root_bundle}; root_queue=[root_bundle]
    while root_queue:
        current=root_queue.pop(0)
        for child in meta[current]['deps_bundle']:
            if child not in root_required:root_required.add(child);root_queue.append(child)
    relevant_missing=[b for b in missing if b in root_required]
    package_reasons=['Missing cached original dependency: '+b for b in relevant_missing]
    timeline=next((m for m in row['monobehaviours'] if m['class_name']=='TimelineAsset'),None)
    spec=dict(skinId=row['skin_id'],assetKey=row['selected_nodes'][0]['name'],assetPath=row['configured_world_path'],rootBundle=root_bundle,rootPathId=row['source_root']['path_id'],
              nodes=len(row['selected_nodes']),particles=counts.get('ParticleSystem',0),particleRenderers=counts.get('ParticleSystemRenderer',0),animators=counts.get('Animator',0),directors=counts.get('PlayableDirector',0),monos=counts.get('MonoBehaviour',0),meshes=counts.get('MeshRenderer',0),skinnedMeshes=counts.get('SkinnedMeshRenderer',0),
              timelineName=timeline['name'] if timeline else '',controlTracks=sum(m['class_name']=='ControlTrack' for m in row['monobehaviours']),controlClips=sum(m['class_name']=='ControlPlayableAsset' for m in row['monobehaviours']),
              sourceReady=not reasons,readinessReasons=reasons,packageReady=not package_reasons,packageReadinessReasons=package_reasons,requiredBundles=sorted(root_required))
    specs.append(spec); evidence.append(dict(skinId=row['skin_id'],sourceReady=not reasons,reasons=reasons,packageReady=not package_reasons,packageReadinessReasons=package_reasons,source_particle_modules=ps,source_animators=animators,source_root=dict(row['source_root']),selected_counts=counts))
    print(row['skin_id'],'ready',not reasons,'PS',len(ps),'Animator',animators,'reasons',reasons)
requests=[]
for spec in specs:
    config=dict(bundles=bundles,prefabPath=spec['assetPath'],rootPathId=spec['rootPathId'],captureRequested=True,captureMode='cycle',resolution=2048,fps=12,cameraDistance=100,observationSeconds=8)
    file=HERE/(spec['skinId']+'_完整原FX请求.json');file.write_text(json.dumps(config,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');requests.append(file.name)
    if spec['skinId']=='2005':
        config['captureRequested']=False;(HERE/'default_probe.json').write_text(json.dumps(config,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
table=json.dumps(dict(roots=specs,bundles=bundles),ensure_ascii=False,indent=2)
source='using UnityEngine;\nnamespace LAOriginalAuraPreview\n{\n    public static class AuraVerifiedSources\n    {\n        public static SourceSet Get() { return JsonUtility.FromJson<SourceSet>(@"'+table.replace('"','""')+'"); }\n    }\n}\n'
(SCRIPTS/'AuraVerifiedSources.cs').write_text(source,encoding='utf-8',newline='')
(HERE/'原依赖ready状态.json').write_text(json.dumps(dict(scope='SOURCE_ONLY_NOT_COMPILED_OR_RENDERED',ready=not missing and all(s['sourceReady'] for s in specs),bundle_count=len(bundles),original_source_bytes=sum(b['bytes'] for b in bundles),missing_files=missing,bundles=bundles,roots=evidence,requests=requests),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Union',len(bundles),'original bundles; missing',missing,'no downloads/Editor/device/compile')
