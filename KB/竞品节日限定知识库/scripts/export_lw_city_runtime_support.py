"""Export exact source LOD references and original emitter periods for first-ten roots."""
import json,sys,warnings,hashlib,argparse
from pathlib import Path
from collections import Counter
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119');OUT=BASE/'night';mapping=json.loads((BASE/'city_root_dlc_map.json').read_text(encoding='utf-8'));reports=[]
ap=argparse.ArgumentParser();ap.add_argument('--skin-ids',nargs='+');ap.add_argument('--output-root',type=Path);args=ap.parse_args()
if args.output_root:
    allowed=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/LW_前半让渡_01a1f316/源审计/runtime_support'
    assert args.output_root.resolve()==allowed.resolve() and args.skin_ids
    scope=json.loads((allowed.parent.parent/'范围与避撞.json').read_text(encoding='utf-8'));assert set(args.skin_ids)<=set(scope['ids'])
    OUT=args.output_root;OUT.mkdir(parents=True,exist_ok=True)
selected=[r for r in mapping['records'] if r['id'] in args.skin_ids] if args.skin_ids else mapping['records'][:10]
for r in selected:
    env=UnityPy.load((BASE/'original_cdn'/r['bundles'][0]['name']).read_bytes());ab=next(o for o in env.objects if o.type.name=='AssetBundle');container=ab.read_typetree()['m_Container'];ptr=next(v['asset'] for k,v in container if k.lower()==r['manifest_paths'][0]);objects=ab.assets_file.objects
    gos={pid:o.read_typetree() for pid,o in objects.items() if o.type.name=='GameObject'};trs={pid:o.read_typetree() for pid,o in objects.items() if o.type.name=='Transform'}
    root=next(pid for pid,t in trs.items() if t['m_GameObject']['m_PathID']==ptr['m_PathID']);paths={};todo=[(root,[])]
    while todo:
        tid,path=todo.pop();t=trs[tid];paths[t['m_GameObject']['m_PathID']]=path
        todo.extend((c['m_PathID'],path+[i]) for i,c in enumerate(t['m_Children']))
    lods=[];particles=[];scripts=[];null_main=[];zero_capacity=[];orphan_renderers=[]
    for o in objects.values():
        if o.type.name!='ParticleSystemRenderer':continue
        t=o.read_typetree();gid=t['m_GameObject']['m_PathID']
        if gid not in paths:continue
        particle=[]
        for cp in gos[gid]['m_Component']:
            cp=cp.get('component',cp);co=objects[cp['m_PathID']]
            if co.type.name=='ParticleSystem':particle.append(co)
        if not particle:orphan_renderers.append({'path':paths[gid],'sourceRendererPathId':str(o.path_id)})
    for o in objects.values():
        if o.type.name!='ParticleSystemRenderer':continue
        t=o.read_typetree();gid=t['m_GameObject']['m_PathID'];materials=t['m_Materials']
        if gid not in paths or (materials and materials[0]['m_PathID']):continue
        particle=[]
        for cp in gos[gid]['m_Component']:
            cp=cp.get('component',cp);co=objects[cp['m_PathID']]
            if co.type.name=='ParticleSystem':particle.append(co.read_typetree())
        if len(particle)==1 and particle[0].get('InitialModule',{}).get('maxNumParticles')==0 and not particle[0].get('TrailModule',{}).get('enabled'):
            zero_capacity.append({'path':paths[gid],'sourceRendererPathId':str(o.path_id),'originalMaxParticles':0,'originalTrailEnabled':False,'originalMaterials':materials})
    # Reuse the source-proven trail-only case established by the independent Timeline window.
    for o in objects.values():
        if o.type.name!='ParticleSystemRenderer':continue
        t=o.read_typetree();gid=t['m_GameObject']['m_PathID'];materials=t['m_Materials']
        if gid not in paths or len(materials)<2 or materials[0]['m_PathID'] or not materials[1]['m_PathID']:continue
        particle=[]
        for cp in gos[gid]['m_Component']:
            cp=cp.get('component',cp);co=objects[cp['m_PathID']]
            if co.type.name=='ParticleSystem':particle.append(co.read_typetree())
        if len(particle)==1 and particle[0].get('TrailModule',{}).get('enabled'):
            null_main.append({'path':paths[gid],'sourceRendererPathId':str(o.path_id),'sourceTrailMaterialPathId':str(materials[1]['m_PathID'])})
    def ref_path(p):
        if not p['m_PathID']:return None
        assert p['m_FileID']==0
        o=objects[p['m_PathID']];go=o.path_id if o.type.name=='GameObject' else o.read_typetree()['m_GameObject']['m_PathID'];return paths[go]
    for o in objects.values():
        if o.type.name=='ParticleSystem':
            t=o.read_typetree();gid=t['m_GameObject']['m_PathID']
            if gid in paths:particles.append({'path':paths[gid],'name':gos[gid]['m_Name'],'pathId':str(o.path_id),'length':t.get('lengthInSec'),'loop':t.get('looping'),'playOnAwake':t.get('playOnAwake'),'emissionEnabled':t.get('EmissionModule',{}).get('enabled'),'activeSelf':gos[gid]['m_IsActive']})
        if o.type.name!='MonoBehaviour':continue
        t=o.read_typetree()
        if t['m_GameObject']['m_PathID'] not in paths:continue
        sp=t['m_Script'];st=objects[sp['m_PathID']].read_typetree() if not sp['m_FileID'] else {'m_ClassName':'external script'};scripts.append(st['m_ClassName'])
        if st['m_ClassName']=='SceneLODEffect':
            for item in t['objects']:
                mn=item['range']['x'];mx=item['range']['y'];renderer=item['renderer'];ro=objects.get(renderer['m_PathID'])
                lods.append({'objectPath':ref_path(item['gameObject']),'minLOD':mn,'maxLOD':mx,'isMain':mn<=0 and mx>=999,'particlePath':ref_path(item['particle']),'hasParticle':bool(item['particle']['m_PathID']),
                    'rendererPath':ref_path(renderer),'hasRenderer':bool(renderer['m_PathID']),'rendererType':ro.type.name if ro else None})
    result={'id':r['id'],'name':r['name'],'rootPathId':str(ptr['m_PathID']),'rootPath':r['manifest_paths'][0],'lods':lods,'scripts':scripts,'particles':particles,'originalNullMainMaterials':null_main,'originalZeroCapacityMaterials':zero_capacity,'originalOrphanPSRenderers':orphan_renderers,
            'LOD_replay_source':'SceneLODEffect.OnLODLevelChanged and LODEffectObject original IL, full-detail level0; runtime adaptive LOD manager not asserted'}
    (OUT/(r['id']+'_runtime_support.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');reports.append(result)
print(json.dumps({'rows':[{'id':r['id'],'scripts':dict(Counter(r['scripts'])),'lods':len(r['lods']),'particles':r['particles'] if r['id']=='10007' else len(r['particles'])} for r in reports]},ensure_ascii=False))
