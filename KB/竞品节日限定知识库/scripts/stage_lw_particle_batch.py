"""Stage six original roots / ten mapped configurations, without downloading a game APK."""
import argparse,hashlib,json,struct,shutil,zlib,os
from pathlib import Path
BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119')
PROJECT=Path(r'D:\CompetitorRender\LWCity_20261119')
ROOT=Path(__file__).resolve().parent.parent
ap=argparse.ArgumentParser();ap.add_argument('--attach-apk',action='store_true');ap.add_argument('--revision',default='v6-original-camera-batch');ap.add_argument('--skin-ids',nargs='+');ap.add_argument('--restore-simple-animation',action='store_true');ap.add_argument('--restore-world-effect',action='store_true');ap.add_argument('--restore-original-adjusters',action='store_true');ap.add_argument('--timeline',action='store_true');ap.add_argument('--camera-padding',type=float,default=1.25);ap.add_argument('--width',type=int,default=0);ap.add_argument('--height',type=int,default=0);ap.add_argument('--output-root',type=Path);ap.add_argument('--controller-cycle',action='store_true');ap.add_argument('--restore-look-at-y',action='store_true');ap.add_argument('--original-named-state');ap.add_argument('--restore-shadow-lod',action='store_true');ap.add_argument('--source-legacy-animation',action='store_true');ap.add_argument('--restore-nova-distortion',action='store_true');ap.add_argument('--source-root-camera-distance',type=float,default=0);ap.add_argument('--source-authored-playback',action='store_true');ap.add_argument('--source-managed-timeline',action='store_true');ap.add_argument('--source-null-material-diagnostic',action='store_true');args=ap.parse_args()
native_host=args.timeline or args.controller_cycle
assert not(args.timeline and args.controller_cycle)
assert not args.restore_nova_distortion or args.timeline
assert not args.source_root_camera_distance or (not native_host and 20<=args.source_root_camera_distance<=10000)
assert not args.source_authored_playback or (args.timeline and args.restore_simple_animation)
assert not args.source_managed_timeline or (args.timeline and args.restore_simple_animation and args.restore_shadow_lod and not args.source_authored_playback)
assert not args.source_null_material_diagnostic or (args.timeline and not args.source_managed_timeline and not args.source_authored_playback)
assert not args.restore_look_at_y or args.timeline
assert not args.original_named_state or (args.restore_simple_animation and not native_host)
assert not(args.restore_shadow_lod or args.source_legacy_animation) or (args.restore_simple_animation and (not native_host or args.source_managed_timeline))
assert args.revision.replace('-','').isalnum()
output_root=args.output_root or Path(r'D:\gamelab_cache\_awm\20261119')
if args.output_root:
    assert output_root.resolve().is_relative_to((ROOT/'美术资产/交付暂存/A主城_20261119/原AWM输入').resolve()) or output_root.resolve().is_relative_to(Path('E:/CompetitorRender/LWFront_01a1f32a_20261119/原AWM输入').resolve())
    output_root.mkdir(parents=True,exist_ok=True)
OUT=output_root/('lwcity_'+args.revision)
sha=lambda b:hashlib.sha256(b).hexdigest()
def write_runtime_copy(dest,raw):
    if not args.output_root:
        dest.write_bytes(raw);return
    # New owned C inputs share immutable hash-keyed bytes; existing inputs are untouched.
    cache=output_root/'_immutable_objects';cache.mkdir(exist_ok=True)
    canonical=cache/sha(raw)
    try:
        with canonical.open('xb') as handle:handle.write(raw)
    except FileExistsError:assert canonical.read_bytes()==raw,'Immutable object changed'
    assert not dest.exists() and canonical.stat().st_dev==dest.parent.stat().st_dev
    os.link(canonical,dest)
    assert sha(dest.read_bytes())==canonical.name
if args.attach_apk:
    result=json.loads((PROJECT/'outputs/android-process-result.json').read_text(encoding='utf-8-sig'))
    build=json.loads((PROJECT/'outputs/build-result.json').read_text(encoding='utf-8-sig'))
    assert result['exitCode']==0 and build=={'result':'Succeeded','errors':0}
    apk=PROJECT/'outputs/LwCityOriginal.apk'
    code=[*PROJECT.glob('Assets/OriginalPreview/*.cs'),*PROJECT.glob('Assets/OriginalRuntime/*.cs'),*PROJECT.glob('Assets/OriginalNova/*.cs'),*PROJECT.glob('Assets/OriginalNova/*.asmdef')]
    assert code and apk.stat().st_mtime>=max(p.stat().st_mtime for p in code),'APK predates current runtime sources; successful old build cannot substitute for a new blocked/unfinished build'
    assert OUT.is_dir() and not (OUT/'LwCityOriginal.apk').exists()
    write_runtime_copy(OUT/'LwCityOriginal.apk',(PROJECT/'outputs/LwCityOriginal.apk').read_bytes())
    mode=json.loads((OUT/'batch.json').read_text(encoding='utf-8')).get('mode')
    if mode=='timeline':
        folder=ROOT/'scripts/lw_timeline_front_01a1f32a'
        shutil.copyfile(folder/'device_batch_internal.py',OUT/'device_batch.py');shutil.copyfile(folder/'png_probe.py',OUT/'png_probe.py')
    else:
        for f in ['device_batch.py','png_probe.py']:shutil.copyfile(ROOT/'scripts/lw_city_original_preview'/f,OUT/f)
    identity={'package':'com.tap4fun.lwcityoriginal','revision':args.revision,'sha256':sha((OUT/'LwCityOriginal.apk').read_bytes())}
    (OUT/'input.json').write_text(json.dumps(identity),encoding='utf-8');print(json.dumps(identity));raise SystemExit
assert not OUT.exists(),OUT
assert shutil.disk_usage(OUT.parent).free>=5*1024**3
assert shutil.disk_usage(BASE).free>=5*1024**3,'D below5GiB; authorized cleanup must run before rendering'
(OUT/'original-bundles').mkdir(parents=True);(OUT/'requests').mkdir()
mapping=json.loads((BASE/'city_root_dlc_map.json').read_text(encoding='utf-8'));index=mapping['bundle_index']
shortlist=json.loads((BASE/'night/particle_only_candidates.json').read_text(encoding='utf-8'))['records']
wanted=set(args.skin_ids) if args.skin_ids else {r['id'] for r in shortlist};records=[r for r in mapping['records'] if r['id'] in wanted]
if args.skin_ids:
    scope=json.loads((ROOT/'美术资产/交付暂存/A主城_20261119/LW_前半_范围与进度.json').read_text(encoding='utf-8'))
    assert wanted<={r['id'] for r in scope['records']},'Outside our front172 scope'
    assert not wanted.intersection(scope.get('delegation',{}).get('ids',[])),'Transferred execution scope; do not restage'
groups={}
for r in records:groups.setdefault(r['configured_root'],[]).append(r)
all_ids=set();runs=[];proof=[]
for root,aliases in groups.items():
    r=aliases[0];support=json.loads((BASE/('night/'+r['id']+'_runtime_support.json')).read_text(encoding='utf-8'))
    audit=json.loads((ROOT/('美术资产/主城皮肤_批次_20261119/LastWar/DLC原根判定/'+r['id']+'.json')).read_text(encoding='utf-8'))
    playback=None;primary_director=None
    if args.source_authored_playback:
        p=BASE/'night'/(r['id']+'_playback_topology.json');playback=json.loads(p.read_text(encoding='utf-8'))
        assert playback['source']['sha256']==audit['source']['sha256'] and playback['root_path_id']==audit['root_path_id']
        assert len(playback['directors'])==audit['component_counts']['PlayableDirector']
        assert len(playback['source_empty_default_specs'])==support['scripts'].count('SimpleAnimation')>0
        assert all(x['all_source_clips_empty'] and not x['source_m_Clip']['m_PathID'] and all(not s['clip']['m_PathID'] for s in x['source_states']) for x in playback['source_empty_default_specs'])
        active=[d for d in playback['directors'] if d['source_active_in_hierarchy'] and d['fields']['m_Enabled'] and d['fields']['m_InitialState']==1 and d['fields']['m_WrapMode']==1]
        assert len(active)==1 and active[0]['playable_asset_name'];primary_director=active[0]
        playback_proof={'path':str(p),'sha256':sha(p.read_bytes()),'source_root_sha256':audit['source']['sha256'],'scope':'Exact original empty clips remain empty; select the single source-authored active automatic primary director without activating other directors.'}
    allowed={'SceneLODEffect','SimpleAnimation'} if args.restore_simple_animation else {'SceneLODEffect'}
    if args.timeline:
        assert audit['component_counts'].get('PlayableDirector')==1 or (args.source_authored_playback and primary_director) or args.source_managed_timeline
        allowed={'SceneLODEffect','ParticleRenderAdjuster','TrailRenderAdjuster'}
        if args.restore_simple_animation:allowed.add('SimpleAnimation')
        if args.restore_look_at_y:allowed.add('LookAtY')
        if args.source_managed_timeline:
            p=BASE/'night'/(r['id']+'_original_managed_timeline.json');managed=json.loads(p.read_text(encoding='utf-8'))
            assert managed['source']['sha256']==audit['source']['sha256'] and managed['source_manager_fields']['playOnAwake'] and managed['source_manager_fields']['m_Enabled']==1
            allowed.update(['SimpleTimelinePlayer','SimpleAnimationVisibleChecker'])
    cycle_proof=None
    if args.controller_cycle:
        assert not args.restore_simple_animation and audit['component_counts'].get('PlayableDirector',0)==0 and audit['component_counts'].get('Animator')==1
        cycle_proof=json.loads((BASE/'night'/(r['id']+'_controller_cycle.json')).read_text(encoding='utf-8'))
        assert cycle_proof['id']==r['id'] and sha(Path(cycle_proof['controller_inventory']).read_bytes())==cycle_proof['controller_inventory_sha256']
    if args.restore_world_effect:
        assert args.restore_simple_animation
        allowed.add('WorldBuildingAniEffect')
    if args.restore_original_adjusters:
        assert args.restore_simple_animation
        allowed.update(['WorldBuildingAniEffectAni','TrailRenderAdjuster','ParticleRenderAdjuster'])
    if args.restore_shadow_lod:allowed.add('ShadowLODComponent')
    if args.restore_nova_distortion:
        allowed.add('NovaDistortionCounter')
        p=BASE/'night'/(r['id']+'_nova_counter_material_audit.json');nova= json.loads(p.read_text(encoding='utf-8'))
        assert not nova['missing_dependencies'] and not any('unresolved' in x for x in nova['records'])
        assert len(nova['records'])==support['scripts'].count('NovaDistortionCounter')>0
    manual_state_proof=None
    if args.original_named_state:
        p=BASE/'night'/(r['id']+'_original_simple_fields.json');source_fields=json.loads(p.read_text(encoding='utf-8'));assert source_fields['source']['sha256']==audit['source']['sha256'] and len(source_fields['scripts'])==1
        fields=source_fields['scripts'][0]['fields'];names=[s['name'] for s in fields['m_States'] if s['clip']['m_PathID']]
        preferred=next((n for n in ['idle','show'] if n in names),next((n for n in names if n.startswith('act')),None));assert preferred==args.original_named_state
        authority=Path('C:/ADHD_agent/CodexDispatch/delivered/01a1f32a-4bea-7b42-981d-5548556a8442__1120-052527__queued1120-0525.md');message=authority.read_text(encoding='utf-8-sig');assert '允许' in message and '非地图默认自动循环' in message
        manual_state_proof={'selected_state':preferred,'source_fields':str(p),'source_fields_sha256':sha(p.read_bytes()),'source_clip_reference':next(s['clip'] for s in fields['m_States'] if s['name']==preferred),'authority':str(authority),'authority_sha256':sha(authority.read_bytes()),'display_label':'原片段手动触发展示·非地图默认自动循环','priority':'idle > show > first source-defined act only when both absent'}
    if args.source_legacy_animation:
        p=BASE/'night'/(r['id']+'_original_legacy_animation.json');legacy_proof=json.loads(p.read_text(encoding='utf-8'));assert legacy_proof['source']['sha256']==audit['source']['sha256'] and len(legacy_proof['legacy_animations'])==audit['component_counts']['Animation']
    else:assert not audit['component_counts'].get('Animation'), 'Source legacy Animation needs its own inventory and native clock evidence'
    assert all(s in allowed for s in support['scripts'])
    if args.restore_simple_animation:assert support['scripts'].count('SimpleAnimation')>0
    eligible=[p for p in support['particles'] if p['loop'] and p['activeSelf'] and p['emissionEnabled']]
    if (args.restore_simple_animation or native_host) and not eligible:eligible=list(support['particles'])
    primary=sorted(eligible,key=lambda p:(-p['length'],len(p['path']),p['path']))[0]
    assert primary['length']>0
    if not args.restore_simple_animation and not native_host:assert primary['length']<=120
    controller_specs=[]
    if args.restore_simple_animation and not args.timeline:
        inventory=json.loads((ROOT/'美术资产/主城皮肤_批次_20261119/LastWar/前10款_原控制器与Timeline周期核查.json').read_text(encoding='utf-8'))
        timing=next((x for x in inventory['records'] if x['id']==r['id']),None)
        if timing is None:
            simple_plan={'records':[]}
            for plan in [BASE/'night/front_simple_candidates.json',BASE/'night/front_simple_extension_candidates.json']:
                if plan.exists():simple_plan['records'].extend(json.loads(plan.read_text(encoding='utf-8'))['records'])
            source_proof=next(x for x in simple_plan['records'] if x['id']==r['id'])
            assert source_proof['no_aux_controllers_proven'] and source_proof['aux_controller_count']==0
            assert source_proof['source']['sha256']==audit['source']['sha256']
            timing={'controllers':[]}
        for c in timing['controllers']:
            graph=c['controller_graph'];machines=graph['m_StateMachineArray'];assert len(graph['m_LayerArray'])==len(machines)==1
            machine=machines[0]['data'];states=machine['m_StateConstantArray'];assert len(states)==1 and not machine['m_AnyStateTransitionConstantArray']
            state=states[0]['data'];assert not state['m_TransitionConstantArray'] and state['m_Loop'] and state['m_Speed']==1
            assert len(c['clips'])==1
            clip=c['clips'][0];value=state['m_FullPathID'];value=value if value<2**31 else value-2**32
            controller_specs.append({'name':c['name'],'clip':clip['name'],'stateHash':value,'duration':clip['stop']-clip['start'],'source':c['source'],'source_proof':'original single-layer/single-state/no-transition loop, one original clip, speed1'})
    todo=[b['id'] for b in r['bundles']];ids=set()
    while todo:
        bid=todo.pop()
        if bid in ids:continue
        ids.add(bid);todo.extend(index[str(bid)]['dependencies'])
    all_ids.update(ids)
    run={'id':r['id'],'name':r['name'],'aliases':[{k:a[k] for k in ['id','key','name','configured_root']} for a in aliases],
         'bundle_ids':sorted(ids),'primary':primary,'source_root_path_id':support['rootPathId'],'source_root_sha256':sha((BASE/'original_cdn'/r['bundles'][0]['name']).read_bytes()),
         'config':{'bundles':[],'rootBundle':r['bundles'][0]['name'],'rootPath':r['manifest_paths'][0],'skinId':r['id'],'fps':12,'resolution':768,
                   'expectedParticles':len(support['particles']),'lods':support['lods'],'primaryParticlePath':primary['path'],'originalScripts':support['scripts'],'originalNullMainMaterials':support.get('originalNullMainMaterials',[]),'originalZeroCapacityMaterials':support.get('originalZeroCapacityMaterials',[]),'originalOrphanPSRenderers':support.get('originalOrphanPSRenderers',[]),'width':args.width,'height':args.height,
                   'restoreSimpleAnimations':args.restore_simple_animation,'expectedSimpleAnimations':support['scripts'].count('SimpleAnimation') if args.restore_simple_animation else 0,
                   'manualOriginalState':bool(args.original_named_state),'originalStateName':args.original_named_state,'manualOriginalStateProof':manual_state_proof,'restoreShadowLOD':args.restore_shadow_lod,'expectedShadowLOD':support['scripts'].count('ShadowLODComponent') if args.restore_shadow_lod else 0,'expectedLegacyAnimations':audit['component_counts'].get('Animation',0) if args.source_legacy_animation else 0,
                   'expectedAnimators':audit['component_counts'].get('Animator',0),'originalControllers':controller_specs,'expectedWorldEffects':support['scripts'].count('WorldBuildingAniEffect') if args.restore_world_effect else 0,'expectedRestoredScripts':sum(s!='SceneLODEffect' for s in support['scripts']),'cameraPadding':args.camera_padding,'sourceRootCameraDistance':args.source_root_camera_distance,
                   'timelineMode':native_host,'controllerCycleMode':args.controller_cycle,'originalControllerCycle':cycle_proof,'restoreLookAtY':args.restore_look_at_y,'expectedLookAtY':support['scripts'].count('LookAtY') if args.restore_look_at_y else 0,
                   'expectedDirectors':audit['component_counts'].get('PlayableDirector',0),'expectedManualLODCount':support['scripts'].count('SceneLODEffect'),'fitParticleBounds':False,'fitVisiblePixels':native_host}}
    runs.append(run)
specs={}
for bid in sorted(all_ids):
    b=index[str(bid)];source=BASE/'original_cdn'/b['name'];raw=source.read_bytes();receipt=json.loads(source.with_suffix('.bundle.receipt.json').read_text(encoding='utf-8'))
    assert receipt['accepted'] and len(raw)==b['size'] and zlib.crc32(raw)==b['crc'] and sha(raw)==receipt['sha256']
    magic=b'UnityFS\0';assert raw.startswith(magic);pos=len(magic);version=struct.unpack_from('>I',raw,pos)[0];pos+=4;strings=[]
    assert version==7,('Unreviewed runtime header version',version)
    for _ in range(2):end=raw.index(0,pos);strings.append(raw[pos:end]);pos=end+1
    size,compressed,uncompressed,flags=struct.unpack_from('>QIII',raw,pos);assert size==len(raw)
    old_start=(pos+20+15)//16*16;head=magic+struct.pack('>I',version)+strings[0]+b'\0'+b'2019.4.41f1\0';new_start=(len(head)+20+15)//16*16
    normalized=head+struct.pack('>QIII',len(raw)+new_start-old_start,compressed,uncompressed,flags);normalized+=b'\0'*(new_start-len(normalized));normalized+=raw[old_start:]
    assert normalized[new_start:]==raw[old_start:]
    dest=OUT/'original-bundles'/b['name'];write_runtime_copy(dest,normalized)
    specs[bid]={'name':b['name'],'file':b['name'],'sha256':sha(dest.read_bytes()),'originalSha256':sha(raw)}
    proof.append({'source':str(source),'source_sha256':sha(raw),'runtime_sha256':specs[bid]['sha256'],'compressed_payload_unchanged':True})
for run in runs:
    cfg=run.pop('config');cfg['bundles']=[specs[bid] for bid in run.pop('bundle_ids')]
    if args.source_null_material_diagnostic:
        p=BASE/'night'/(run['id']+'_original_unassigned_materials.json');nullable=json.loads(p.read_text(encoding='utf-8'))
        assert nullable['source']['sha256']==run['source_root_sha256'] and nullable['records'] and nullable['root_path_id']==run['source_root_path_id']
        assert all(x['nullSlots'] and len(x['source_materials'])==x['slots'] and all(not x['source_materials'][i]['m_PathID'] for i in x['nullSlots']) for x in nullable['records'])
        cfg.update(originalUnassignedMaterialDiagnostics=[{k:x[k] for k in ['path','rendererType','sourceRendererPathId','slots','nullSlots']} for x in nullable['records']],sourceUnassignedMaterialDiagnosticOnly=True,sourceUnassignedMaterialProof={'path':str(p),'sha256':sha(p.read_bytes()),'source_root_sha256':nullable['source']['sha256']})
    if args.source_managed_timeline:
        p=BASE/'night'/(run['id']+'_original_managed_timeline.json');managed=json.loads(p.read_text(encoding='utf-8'))
        cfg.update(originalManagedTimelineSpec=managed['native_spec'],originalManagedTimelineProof={'path':str(p),'sha256':sha(p.read_bytes()),'source_root_sha256':managed['source']['sha256']})
    if args.source_authored_playback:
        # Re-read per root; loop-local source proof must never leak from another run.
        p=BASE/'night'/(run['id']+'_playback_topology.json');topology=json.loads(p.read_text(encoding='utf-8'));primary=next(d for d in topology['directors'] if d['source_active_in_hierarchy'] and d['fields']['m_Enabled'] and d['fields']['m_InitialState']==1 and d['fields']['m_WrapMode']==1)
        cfg.update(originalEmptySimpleDefaults=topology['source_empty_default_specs'],sourcePrimaryDirectorPath=primary['path'],sourcePrimaryDirectorAssetName=primary['playable_asset_name'],sourcePlaybackTopologyProof={'path':str(p),'sha256':sha(p.read_bytes()),'source_root_sha256':topology['source']['sha256']})
    if args.restore_nova_distortion:
        p=Path('E:/CompetitorRender/LWFront_01a1f32a_20261119/原APKShader/原Shader宿主容器_R2.json');nova_shader=json.loads(p.read_text(encoding='utf-8'));source=Path(nova_shader['path']);raw=source.read_bytes();assert sha(raw)==nova_shader['sha256'] and nova_shader['shader_bytes_unchanged']
        filename='original_nova_apply_host_container.bundle';target=OUT/'original-bundles'/filename
        if target.exists():assert sha(target.read_bytes())==sha(raw)
        else:write_runtime_copy(target,raw)
        cfg['bundles'].append({'name':'lw_original_nova_apply_host_container','file':filename,'sha256':sha(raw),'originalSha256':nova_shader['original_serialized_file_sha256']})
        cfg.update(restoreNovaDistortion=True,expectedNovaCounters=cfg['originalScripts'].count('NovaDistortionCounter'),originalNovaShaderProof=nova_shader)
    for capture,label in [(False,'diagnostic'),(True,'cycle')]:
        name=run['id']+'-'+label;request=dict(cfg,capture=capture,runId=name)
        (OUT/'requests'/(name+'.json')).write_text(json.dumps(request,ensure_ascii=False,indent=2),encoding='utf-8')
    run['scope']='longest source looping-emitter interval; native attached particles; no strict random-pixel phase-return assertion'
manifest={'runs':runs,'mode':'timeline' if native_host else 'particles_or_original_Simple','configuration_count':len(records),'appearance_count':len(runs),'qualified':False,'ready_for_gallery':False,
          'camera_evidence':[str(BASE/'night/WorldCamera_original_il.json'),str(BASE/'night/MobileTouchCamera_rotation_il.json')],
          'camera':{'euler':[45,0,0],'field_of_view':10,'projection':'perspective','fit':'whole original non-particle renderer bounds plus padding'},'source_proof':proof}
(OUT/'batch.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
if args.source_root_camera_distance:
    manifest['camera'].update(source_root_camera_distance=args.source_root_camera_distance,fit='original actor root-relative preview camera; complete native interval frame-edge visual gate required')
    (OUT/'batch.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'out':str(OUT),'bundles':len(specs),'configuration_count':len(records),'appearance_count':len(runs),
                  'runs':[{'id':r['id'],'name':r['name'],'seconds':r['primary']['length'],'aliases':len(r['aliases'])} for r in runs]},ensure_ascii=False))
