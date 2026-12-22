"""Stage immutable original-world FX + exact default visual-host requests for native evidence."""
import argparse,hashlib,json,os,shutil,struct,sys,warnings,zlib
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/D主城特效_20261120/01a1f788';E=Path('E:/CompetitorRender/DCityFX_01a1f788_20261120');B=Path('D:/gamelab_cache/last_war/city_dlc_20261119')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--ids',nargs='+',required=True);ap.add_argument('--input-revision',type=int,default=1);ap.add_argument('--host-camera',type=Path);args=ap.parse_args()
scope=read(A/'scope.json');audit={r['id']:r for r in read(A/'LW原根审计.json')['records']};rows={r['skin_id']:r for r in scope['records'] if r['game']=='Last War'}
Q=E/'UnityProjectR1';assert read(Q/'outputs/build-result.json')=={'result':'Succeeded','errors':0} and read(Q/'outputs/android-process-result.json')['exitCode']==0
hostproof=read(A/'host_preparation_R1.json');assert all(sha(Q/p)==s for p,s in hostproof['source_files'].items())
host=read(A/'default_city_candidate.json');tree=read(A/'LW默认主城_跨包原树.json');assert not tree['unresolved_children']
body=[n for n in tree['nodes'] if n['path'].startswith('building_10100035_world/ModelGo/Normal')]
assert body and all(c['type'] in ['Transform','MeshFilter','MeshRenderer'] for n in body for c in n['components'])
cache=E/'native_immutable_objects';cache.mkdir(exist_ok=True)
roots=[E/'root_fetch_result/out',E/'closure_fetch_result/out',E/'default_fetch_result/out',E/'default_retry_fetch_result/out',B/'original_cdn',B/'half_01a1f316/original_cdn']
allproof=[]
for sid in args.ids:
    row=rows[sid];aud=audit[sid];assert aud['counts'].get('PlayableDirector')==1,'R1 stages native Timeline roots only'
    input_id='R'+str(args.input_revision)+'-'+sid
    target=E/'native_inputs'/input_id;assert not target.exists();(target/'original-bundles').mkdir(parents=True);(target/'requests').mkdir()
    selected={b['name']:b for b in row['closure']+host['closure']};sources=[];specs=[];missing=[]
    for b in selected.values():
        source=next((p/b['name'] for p in roots if (p/b['name']).is_file() and (p/b['name']).stat().st_size==b['size'] and zlib.crc32((p/b['name']).read_bytes())==b['crc']),None)
        if source is None:missing.append(b);continue
        raw=source.read_bytes();assert raw.startswith(b'UnityFS\0');pos=8;version=struct.unpack_from('>I',raw,pos)[0];pos+=4;assert version==7
        strings=[]
        for _ in range(2):end=raw.index(0,pos);strings.append(raw[pos:end]);pos=end+1
        size,csize,usize,flags=struct.unpack_from('>QIII',raw,pos);assert size==len(raw);old_start=(pos+20+15)//16*16
        head=b'UnityFS\0'+struct.pack('>I',7)+strings[0]+b'\0'+b'2019.4.41f1\0';new_start=(len(head)+20+15)//16*16
        data=head+struct.pack('>QIII',len(raw)+new_start-old_start,csize,usize,flags);data+=b'\0'*(new_start-len(data));data+=raw[old_start:];assert data[new_start:]==raw[old_start:]
        digest=hashlib.sha256(data).hexdigest();canonical=cache/digest
        if canonical.exists():assert sha(canonical)==digest
        else:canonical.write_bytes(data)
        os.link(canonical,target/'original-bundles'/b['name']);specs.append(dict(name=b['name'],file=b['name'],sha256=digest,originalSha256=hashlib.sha256(raw).hexdigest()));sources.append(dict(name=b['name'],source=str(source),original_sha256=hashlib.sha256(raw).hexdigest(),native_sha256=digest,payload_unchanged=True))
    assert len(missing)<=1 and all('gameres_art_effect_prefab_ui_maincity_' in b['name'] for b in missing),missing
    # This missing bundle is retained as an explicit diagnostic limitation; no qualification is inferred from it.
    cfg=dict(bundles=specs,rootBundle=row['root_bundles'][0]['name'],rootPath=row['official_world_paths'][0],skinId=sid,fps=12,resolution=768,width=768,height=768,expectedParticles=aud['counts'].get('ParticleSystem',0),expectedAnimators=aud['counts'].get('Animator',0),expectedDirectors=1,expectedManualLODCount=aud['scripts'].count('SceneLODEffect'),expectedNativeEmptySignalReceivers=0,originalScripts=aud['scripts'],fitVisiblePixels=True,fitParticleBounds=False,hostRootBundle=host['root_bundles'][0]['name'],hostRootPath=host['path'],hostVisualChildPath='ModelGo/Normal',lods=[],originalNullMainMaterials=[],originalOrphanPSRenderers=[])
    # Read the exact local FX tree again for original LOD references and renderer exceptions.
    sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
    UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
    src=next(s for s in sources if s['name']==cfg['rootBundle']);env=UnityPy.load(Path(src['source']).read_bytes());ab=next(o for o in env.objects if o.type.name=='AssetBundle');objects=ab.assets_file.objects
    gos={pid:o.read_typetree() for pid,o in objects.items() if o.type.name=='GameObject'};trs={pid:o.read_typetree() for pid,o in objects.items() if o.type.name=='Transform'}
    tid=next(pid for pid,t in trs.items() if str(t['m_GameObject']['m_PathID'])==aud['root_path_id']);todo=[(tid,[])];paths={}
    while todo:
        t,p=todo.pop();tt=trs[t];paths[tt['m_GameObject']['m_PathID']]=p;todo.extend((c['m_PathID'],p+[i]) for i,c in enumerate(tt['m_Children']))
    def refpath(ptr):
        if not ptr['m_PathID']:return None
        assert not ptr['m_FileID'];o=objects[ptr['m_PathID']];g=o.path_id if o.type.name=='GameObject' else o.read_typetree()['m_GameObject']['m_PathID'];return paths[g]
    for c in aud['components']:
        if c['type']=='MonoBehaviour' and c['script']['m_ClassName']=='SceneLODEffect':
            for item in c['fields']['objects']:
                renderer=item['renderer'];mn=item['range']['x'];mx=item['range']['y'];cfg['lods'].append(dict(objectPath=refpath(item['gameObject']),minLOD=mn,maxLOD=mx,isMain=mn<=0 and mx>=999,particlePath=refpath(item['particle']),hasParticle=bool(item['particle']['m_PathID']),rendererPath=refpath(renderer),hasRenderer=bool(renderer['m_PathID']),rendererType=objects[renderer['m_PathID']].type.name if renderer['m_PathID'] else None))
    if args.host_camera:
        cam=read(args.host_camera);cfg.update(fitVisiblePixels=False,fitParticleBounds=False,fixedComparisonCamera=True,comparisonCameraPosition=cam['camera'],comparisonCameraEuler=dict(x=45,y=0,z=0),comparisonCameraFOV=10,width=cam['width'],height=cam['height'])
    for capture,label in [(False,'diagnostic'),(True,'cycle')]:
        request=dict(cfg,capture=capture,runId=sid+'-'+label);(target/'requests'/(sid+'-'+label+'.json')).write_text(json.dumps(request,ensure_ascii=False,indent=2),encoding='utf-8')
    apk=Q/'outputs/LwCityOriginal.apk';apk_digest=sha(apk);apk_object=cache/apk_digest
    if not apk_object.exists():shutil.copyfile(apk,apk_object)
    assert sha(apk_object)==apk_digest;os.link(apk_object,target/'LwCityOriginal.apk')
    (target/'input.json').write_text(json.dumps(dict(package='com.tap4fun.dcityfx01a1f788',revision=input_id,native_runtime_revision='R1',sha256=sha(target/'LwCityOriginal.apk')),indent=2),encoding='utf-8')
    (target/'batch.json').write_text(json.dumps(dict(runs=[dict(id=sid,name=row['name'])],configuration_count=1,appearance_count=1,mode='timeline'),ensure_ascii=False,indent=2),encoding='utf-8')
    worker=(R/'scripts/lw_timeline_front_01a1f32a/device_batch_internal.py').read_text(encoding='utf-8-sig').replace('com.tap4fun.lwcityoriginal','com.tap4fun.dcityfx01a1f788');(target/'device_batch.py').write_text(worker,encoding='utf-8');shutil.copyfile(R/'scripts/lw_timeline_front_01a1f32a/png_probe.py',target/'png_probe.py')
    proof=dict(id=sid,name=row['name'],input=str(target),source_bundles=sources,unavailable_default_UI_dependencies=missing,host_source_tree=str(A/'LW默认主城_跨包原树.json'),host_subtree='ModelGo/Normal',host_ancestor_transforms_identity=True,composition='Original FX and original default-world visual subtree instantiated at their authored origin; native in-game equipment mount logic not yet independently bound.',ready_for_gallery=False,qualified=False,apk_sha256=sha(target/'LwCityOriginal.apk'),pipeline_sha256=hostproof['pipeline_sha256'])
    (A/('stage_'+input_id+'.json')).write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');allproof.append(dict(id=sid,input=str(target),bundles=len(specs),missing=len(missing)))
print(json.dumps(allproof,ensure_ascii=False))
