"""Generate only the independent DW player's exact two-root table and full requests."""
import json
from pathlib import Path

KB = Path(r'C:\ADHD_agent\KB\竞品节日限定知识库')
HERE = Path(__file__).resolve().parent
SCRIPTS = KB/'scripts/dw_android_original_preview'
SCRIPTS.mkdir(parents=True, exist_ok=True)
native = json.loads(Path(r'D:\gamelab_cache\dw_native_20261117\selected_original_prefabs.json').read_text(encoding='utf-8-sig'))
manifest = json.loads((HERE.parent/'原资源播放清单.json').read_text(encoding='utf-8-sig'))
detail = json.loads((HERE.parent/'动作投放与原材质核查.json').read_text(encoding='utf-8-sig'))
objects = {o['path_id']: o for o in manifest['objects']}
scripts = {o['path_id']: o['data']['m_ClassName'] for o in manifest['objects'] if o['type']=='MonoScript'}
root_specs = []
clip_paths = {
    '40001':'Assets/_Art/Models/Vehicle/A_vehicle_Dve_02/animation/A_vehicle@Dva02_walk.fbx',
    '40002':'Assets/_Art/Models/Vehicle/A_vehicle_JingChe_02/animation/A_vehicle@jingche02_walk.fbx',
}
assert len(manifest['files']) == 18
bundle_specs = [dict(bundle=f['bundle'], relativePath='bundles/'+f['bundle'], sha256=f['sha256'], sourcePath=f['path']) for f in manifest['files']]
for root in detail['roots']:
    key = root['key'].rsplit('-',1)[1]
    raw = next(r for r in native['roots'] if r['key']==root['key'])
    missing = []
    for node in raw['nodes']:
        for index,c in enumerate(node['components']):
            if c['type'] != 'MonoBehaviour': continue
            ob = objects[str(c['id'])]
            script = next(scripts[r['m_PathID']] for r in ob['references'] if r['m_PathID'] in scripts)
            assert script in ('SimpleAnimation','TouchObjectEventTrigger','AutoAdjustLod','AutoAdjustScale')
            missing.append(dict(path=node['path'], componentIndex=index, className=script, sourcePathId=str(c['id'])))
    assert len(missing)==7
    run = next(s for s in root['simple_animation'][0]['states'] if s['alias']=='run')
    clip = objects[run['clip']['m_PathID']]
    legacy = []
    for entry in root['legacy_animation']:
        data=entry['data']; clipid=data['m_Animation']['m_PathID']; clipob=objects[str(clipid)]
        legacy.append(dict(path=entry['path'], defaultClipName=clipob['name'], defaultClipPathId=str(clipid), playAutomatically=data['m_PlayAutomatically'], enabled=bool(data['m_Enabled'])))
    spec=dict(key=key, name=root['name'], rootBundle=root['prefab']['bundle'], prefabPath=root['prefab']['path'], rootPathId=root['prefab']['pathId'], rootName=raw['nodes'][0]['path'],
              actorPath=next(m['path'] for m in missing if m['className']=='SimpleAnimation'), walkBundle=clip['bundle'], walkAssetPath=clip_paths[key], walkClipName=clip['name'], walkPathId=clip['path_id'], walkDuration=.6 if key=='40001' else .4,
              nodes=root['node_count'], particles=root['component_counts']['ParticleSystem'], particleRenderers=root['component_counts']['ParticleSystemRenderer'], animators=1, skinnedMeshes=1, legacyCount=len(legacy), missingScripts=missing, legacy=legacy)
    root_specs.append(spec)
    config=dict(bundles=bundle_specs, rootKey=key, prefabPath=spec['prefabPath'], rootPathId=spec['rootPathId'], captureRequested=True, captureMode='cycle', fps=30, resolution=2048, captureSeconds=2.4,
                observationCameraDirection=dict(x=1.25,y=1.05,z=-1.7), observationPadding=1.8, sourceColorSpace='Linear')
    (HERE/f'{key}_原walk与特效.json').write_text(json.dumps(config,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    if key=='40001':
        config['captureRequested']=False
        (HERE/'default_probe.json').write_text(json.dumps(config,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
table=json.dumps(dict(roots=root_specs),ensure_ascii=False,indent=2)
source='using UnityEngine;\nnamespace DarkWarOriginalPreview\n{\n    public static class DwVerifiedSources\n    {\n        public static RootSpec[] Roots() { return JsonUtility.FromJson<RootList>(@"'+table.replace('"','""')+'").roots; }\n    }\n}\n'
(SCRIPTS/'DwVerifiedSources.cs').write_text(source,encoding='utf-8',newline='')
(HERE/'精确两根与已知缺失.json').write_text(table+'\n',encoding='utf-8')
print('Generated 2 exact roots, each 7 known custom script slots; full 18-bundle requests. No Unity/device execution.')
