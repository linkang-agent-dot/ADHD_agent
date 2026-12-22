"""Stage the four source-proven non-Timeline FX using R2; reuse only immutable bundle bytes."""
import hashlib,json,os,shutil,sys,warnings
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/D主城特效_20261120/01a1f788';E=Path('E:/CompetitorRender/DCityFX_01a1f788_20261120');Q=E/'UnityProjectR1'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert read(Q/'outputs/R2/build-result.json')=={'result':'Succeeded','errors':0} and read(Q/'outputs/R2/android-process-result.json')['exitCode']==0
host=read(A/'host_preparation_R2.json');assert all(sha(Q/p)==s for p,s in host['source_files'].items())
P=E/'native_inputs/R5-40006';base=read(P/'requests/40006-cycle.json');scope={r['skin_id']:r for r in read(A/'scope.json')['records'] if r['game']=='Last War'};audit={r['id']:r for r in read(A/'LW原根审计.json')['records']};plans=read(A/'LW非Timeline_原周期方案.json')['records']
apk=Q/'outputs/R2/LwCityOriginal.apk';digest=sha(apk);canonical=E/'native_immutable_objects'/digest
if not canonical.exists():shutil.copyfile(apk,canonical)
assert sha(canonical)==digest
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
source=next(s for s in read(A/'stage_R1-40004.json')['source_bundles'] if s['name']==base['rootBundle']);assert sha(Path(source['source']))==source['original_sha256'];env=UnityPy.load(Path(source['source']).read_bytes());objects=next(o for o in env.objects if o.type.name=='AssetBundle').assets_file.objects
gos={pid:o.read_typetree() for pid,o in objects.items() if o.type.name=='GameObject'};trs={pid:o.read_typetree() for pid,o in objects.items() if o.type.name=='Transform'}
results=[]
for plan in plans:
    sid=plan['id'];row=scope[sid];aud=audit[sid];target=E/'native_inputs'/('R7-'+sid);assert not target.exists();target.mkdir()
    for p in P.rglob('*'):
        q=target/p.relative_to(P)
        if p.is_dir():q.mkdir(exist_ok=True)
        elif p.parent.name!='requests' and p.name not in ['input.json','batch.json','LwCityOriginal.apk']:os.link(p,q)
    os.link(canonical,target/'LwCityOriginal.apk')
    cfg=dict(base,rootPath=row['official_world_paths'][0],skinId=sid,expectedParticles=aud['counts'].get('ParticleSystem',0),expectedAnimators=aud['counts'].get('Animator',0),expectedDirectors=0,expectedManualLODCount=aud['scripts'].count('SceneLODEffect'),originalScripts=aud['scripts'],lods=[])
    tid=next(pid for pid,t in trs.items() if str(t['m_GameObject']['m_PathID'])==aud['root_path_id']);todo=[(tid,[])];paths={}
    while todo:
        tid,path=todo.pop();t=trs[tid];paths[t['m_GameObject']['m_PathID']]=path;todo.extend((c['m_PathID'],path+[i]) for i,c in enumerate(t['m_Children']))
    def refpath(ptr):
        if not ptr['m_PathID']:return None
        assert not ptr['m_FileID'];o=objects[ptr['m_PathID']];gid=o.path_id if o.type.name=='GameObject' else o.read_typetree()['m_GameObject']['m_PathID'];return paths[gid]
    for c in aud['components']:
        if c['type']=='MonoBehaviour' and c['script']['m_ClassName']=='SceneLODEffect':
            for item in c['fields']['objects']:
                renderer=item['renderer'];mn=item['range']['x'];mx=item['range']['y'];cfg['lods'].append(dict(objectPath=refpath(item['gameObject']),minLOD=mn,maxLOD=mx,isMain=mn<=0 and mx>=999,particlePath=refpath(item['particle']),hasParticle=bool(item['particle']['m_PathID']),rendererPath=refpath(renderer),hasRenderer=bool(renderer['m_PathID']),rendererType=objects[renderer['m_PathID']].type.name if renderer['m_PathID'] else None))
    if plan['kind']=='particles':
        assert not plan['unsupported'];cfg.update(captureParticleCycle=True,captureAnimatorCycle=False,particleCycleSeconds=plan['seconds'],primaryParticlePath=plan['primary']['path'],primaryParticleSourceDuration=plan['primary']['duration'])
    else:
        graph=plan['controller']['m_Controller'];state=graph['m_StateMachineArray'][0]['data']['m_StateConstantArray'][0]['data'];h=state['m_FullPathID'];h=h if h<2**31 else h-2**32
        clip=plan['clips'][0];length=clip['duration']['m_StopTime']-clip['duration']['m_StartTime'];assert not clip['events'] and state['m_Loop']
        cfg.update(captureParticleCycle=False,captureAnimatorCycle=True,originalAnimatorClipName=clip['name'],originalAnimatorClipDuration=length,originalAnimatorStateHash=h)
    for capture,label in [(False,'diagnostic'),(True,'cycle')]:
        (target/'requests'/(sid+'-'+label+'.json')).write_text(json.dumps(dict(cfg,capture=capture,runId=sid+'-'+label),ensure_ascii=False,indent=2),encoding='utf-8')
    (target/'input.json').write_text(json.dumps(dict(package='com.tap4fun.dcityfx01a1f788',revision='R7-'+sid,native_runtime_revision='R2',sha256=digest),indent=2),encoding='utf-8')
    (target/'batch.json').write_text(json.dumps(dict(runs=[dict(id=sid,name=row['name'])],configuration_count=1,appearance_count=1,mode=plan['kind']),ensure_ascii=False,indent=2),encoding='utf-8')
    proof=dict(id=sid,input=str(target),native_runtime_revision='R2',APK_sha256=digest,source_cycle_plan=str(A/'LW非Timeline_原周期方案.json'),source_kind=plan['kind'],native_config=cfg,source_components_mutated=False,qualified=False,ready_for_gallery=False)
    (A/('stage_R7-'+sid+'.json')).write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');results.append(dict(id=sid,kind=plan['kind'],input=str(target)))
print(json.dumps(results,ensure_ascii=False))
