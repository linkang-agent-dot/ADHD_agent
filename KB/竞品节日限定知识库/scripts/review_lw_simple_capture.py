"""Record actual manual review and archive original runtime provenance for one capture."""
import argparse, hashlib, json, shutil
from datetime import datetime
from pathlib import Path
from PIL import Image, ImageSequence

ap=argparse.ArgumentParser()
ap.add_argument('--directory',required=True,type=Path)
ap.add_argument('--review',required=True)
ap.add_argument('--warning',default='')
ap.add_argument('--id',help='Required when a manifest has multiple appearances')
args=ap.parse_args()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
write=lambda p,v:p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
dest=args.directory; manifest=read(dest/'manifest.json')
assert args.id or manifest['appearance_count']==1
appearance=next(a for a in manifest['appearances'] if a['id']==args.id) if args.id else manifest['appearances'][0]; sid=appearance['id']
selected=[r for r in manifest['records'] if r['appearance_id']==sid]
assert not appearance.get('source_unassigned_material_diagnostic_only'),'Original null-slot diagnostic is not automatically qualified by normal visual review'
assert selected and not appearance.get('ready_for_gallery'),'Never reset approved media'
request=read(dest/'原证据'/sid/'capture_request.json');is_timeline=request.get('timelineMode',False)
assert appearance['max_exact_magenta_pixels']==0 and appearance['max_motion_pixels']>0
assert appearance['cover']['bytes']<=3*1024**2 and appearance['cover']['duration_ms']<=6000
checks=[]
for key in ['cover','detail','mp4','original_frames']:
    media=appearance[key]; p=Path(media['path']); assert sha(p)==media['sha256']
    if key in ['cover','detail']:
        with Image.open(p) as im:
            duration=0; count=0
            for frame in ImageSequence.Iterator(im):
                frame.load(); duration+=frame.info['duration']; count+=1
            assert duration==media['duration_ms'] and count==media['frames']
    checks.append({'media':key,'path':str(p),'sha256':media['sha256']})
base=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119\night')
project=Path(r'D:\CompetitorRender\LWCity_20261119')
proof=read(base/'simple_animation_source_restore.json')
archive=dest/'原证据/original_runtime'; archive.mkdir(exist_ok=True)
for row in proof['files']:
    source=project/'Assets/OriginalRuntime'/row['runtime_name']
    assert sha(source)==row['sha256']==sha(Path(row['type_source']))
    target=archive/source.name
    if target.exists(): assert sha(target)==sha(source)
    else: shutil.copyfile(source,target)
worldproof=read(base/'world_effect_source_restore.json') if (base/'world_effect_source_restore.json').exists() else None
if worldproof:
    source=project/'Assets/OriginalRuntime'/worldproof['runtime_name']
    assert sha(source)==worldproof['sha256']==sha(Path(worldproof['source']))
    target=archive/source.name
    if target.exists(): assert sha(target)==sha(source)
    else: shutil.copyfile(source,target)
    write(archive/'world_effect_source_restore.json',worldproof)
adjusterproof=read(base/'adjuster_source_restore.json') if (base/'adjuster_source_restore.json').exists() else None
if adjusterproof:
    for row in adjusterproof['files']:
        source=project/'Assets/OriginalRuntime'/row['runtime_name'];assert sha(source)==row['sha256']==sha(Path(row['type_source']))
        target=archive/source.name
        if target.exists(): assert sha(target)==sha(source)
        else: shutil.copyfile(source,target)
    write(archive/'adjuster_source_restore.json',adjusterproof)
for source in [project/'Assets/OriginalPreview/LwCityPlayer.cs',project/'Assets/OriginalPreview/LwNativePipelineAsset.cs',project/'Assets/Editor/LwCityBuild.cs',base/'original_managed/origin.json',project/'outputs/android-process-result.json',project/'outputs/build-result.json']:
    target=archive/source.name
    if target.exists(): assert sha(target)==sha(source)
    else: shutil.copyfile(source,target)
if is_timeline:
    for source in [project/'Assets/OriginalPreview/LwTimelinePlayer.cs',project/'Assets/OriginalPreview/LwModeRouter.cs',project/'Assets/Plugins/Unity.Timeline.dll']:
        target=archive/source.name
        if target.exists(): assert sha(target)==sha(source)
        else: shutil.copyfile(source,target)
    assert sha(archive/'Unity.Timeline.dll')=='8adadcd12e74ed92b768ebda0839af6b838369910ab70c220825fb769787830d'
extension_proof=None
if is_timeline and request.get('restoreNovaDistortion'):
    origins=read(Path(__file__).resolve().parent/'lw_timeline_front_01a1f32a/source_origins.json')
    version=next(v for v in origins['upstream_revisions'] if v['revision']==origins['current_revision'])
    assert sha(archive/'LwNativePipelineAsset.cs')==version['our_pipeline_sha256'] and sha(archive/'LwTimelinePlayer.cs')==version['our_timeline_sha256']
    for item in version['original_types']:
        source=Path(item['runtime_path']);assert sha(source)==item['source_sha256']==sha(Path(item['source']))
        target=archive/source.name
        if target.exists():assert sha(target)==sha(source)
        else:shutil.copyfile(source,target)
        if item.get('binding_assembly_definition'):
            source=Path(item['binding_assembly_definition']);assert sha(source)==item['binding_assembly_definition_sha256'];target=archive/source.name
            if target.exists():assert sha(target)==sha(source)
            else:shutil.copyfile(source,target)
    for item in version['original_nova_pass_sources']:
        source=Path(item['source']);assert sha(source)==item['sha256'];target=archive/source.name
        if target.exists():assert sha(target)==sha(source)
        else:shutil.copyfile(source,target)
    shader_proof=read(Path(version['original_nova_shader_proof']));assert shader_proof==request['originalNovaShaderProof'] and sha(Path(shader_proof['path']))==shader_proof['sha256']
    write(archive/'original_nova_shader_proof.json',shader_proof)
if not is_timeline and (request.get('manualOriginalState') or request.get('restoreShadowLOD') or request.get('expectedLegacyAnimations',0)):
    extension_path=Path(__file__).resolve().parent/'lw_timeline_front_01a1f32a/source_origins.json'
    extension_proof=read(extension_path)
    revision=extension_proof['current_revision']
    version=next(r for r in extension_proof['upstream_revisions'] if r['revision']==revision)
    assert sha(archive/'LwCityPlayer.cs')==version['our_simple_host_sha256']
    for item in version.get('original_types',[]):
        source=Path(item['runtime_path']);assert sha(source)==item['source_sha256']==sha(Path(item['source']))
        target=archive/source.name
        if target.exists():assert sha(target)==sha(source)
        else:shutil.copyfile(source,target)
    write(archive/'simple_extension_host_origins.json',extension_proof)
manual_label='原片段手动触发展示·非地图默认自动循环' if request.get('manualOriginalState') else ''
review={'at':datetime.now().astimezone().isoformat(),'source_job':manifest['source_job'],'id':sid,'manual_review':args.review,'warning':args.warning,'media_checks':checks,'leader_verdict':'pending','ready_for_gallery':False}
for row in selected+[appearance]:
    row.update(qualified=True,self_visual_review=args.review,visual_warning=args.warning,leader_verdict='pending',ready_for_gallery=False)
for row in selected:
    row['render_source']='original_DLC_native_named_SimpleAnimation_manual_display_on_AWM_Android' if manual_label else 'original_DLC_native_automatic_Animator_controller_and_particles_on_AWM_Android' if request.get('controllerCycleMode') else 'original_DLC_native_Timeline_Animator_and_particles_on_AWM_Android' if is_timeline else 'original_DLC_native_SimpleAnimation_aux_controller_and_particles_on_AWM_Android'
    empty_note='原Default全部为空，保持原空绑定和启用状态；动态来自原自动主Timeline/PS，不宣称空Default已播放。' if request.get('originalEmptySimpleDefaults') else ''
    if request.get('originalManagedTimelineSpec'):
        row['render_source']='original_DLC_original_automatic_SimpleTimelinePlayer_on_AWM_Android'
        empty_note+='原SimpleTimelinePlayer自动首条idle；原命名动画按原裁切时段运行，原生Director的None模式保持，不宣称原生Director自动Loop。'
    row['gap']=(manual_label+'；' if manual_label else '')+empty_note+'原URP全场景/后处理未重建；待leader审查。'+args.warning
    if appearance.get('sparse_original_transition_frame_count'):
        assert '稀疏' in args.review or '过渡' in args.review,'Sparse-frame flag needs an explicit whole-interval visual explanation'
        row.update(sparse_original_transition_frame_count=appearance['sparse_original_transition_frame_count'],sparse_frame_visual_review=args.review)
    write(dest/'逐款JSON'/(row['id']+'.json'),row)
if manual_label:
    for row in selected+[appearance]:
        assert manual_label in row['cover_label']
        assert row['card_display_note']==row['detail_display_note']==manual_label
if extension_proof:
    extension_entry={**{'id':sid,'job':manifest['source_job'],'review':str(dest/('视觉核验.json' if manifest['appearance_count']==1 else '视觉核验_'+sid+'.json'))},'revision':revision,'archived_simple_host_sha256':sha(archive/'LwCityPlayer.cs')}
    captures=extension_proof.setdefault('current_revision_verified_captures',[])
    if extension_entry not in captures:captures.append(extension_entry)
    version.setdefault('verified_feature_flags',{}).update({k:True for k in ['manualOriginalState','restoreShadowLOD'] if request.get(k)})
    if request.get('expectedLegacyAnimations',0):version['verified_feature_flags']['originalLegacyAnimation']=True
    extension_proof['current_revision_render_verified']=True
    write(extension_path,extension_proof);write(archive/'simple_extension_host_origins.json',extension_proof)
manifest.update(self_review=('pass' if all(a['qualified'] for a in manifest['appearances']) else 'partial'),leader_verdict='partial' if any(r.get('ready_for_gallery') for r in manifest['records']) else 'pending',ready_for_gallery=False)
reviewpath=dest/('视觉核验.json' if manifest['appearance_count']==1 else '视觉核验_'+sid+'.json')
write(dest/'manifest.json',manifest);write(reviewpath,review)
entry={'id':sid,'job':manifest['source_job'],'review':str(reviewpath)}
if not is_timeline:
    proof['render_verified']=True
    verified=proof.setdefault('verified_captures',[])
    if entry not in verified:verified.append(entry)
    write(base/'simple_animation_source_restore.json',proof);write(archive/'source_restore_proof.json',proof)
else:
    timelineproofpath=Path(__file__).resolve().parent/'lw_timeline_front_01a1f32a/source_origins.json'
    timelineproof=read(timelineproofpath);timelineproof['render_verified']=True
    revision=timelineproof.get('current_revision')
    if revision:
        version=next(r for r in timelineproof['upstream_revisions'] if r['revision']==revision)
        host_sha=sha(archive/'LwTimelinePlayer.cs');assert host_sha==version['our_timeline_sha256']
        for item in version.get('original_types',[]):
            source=Path(item['runtime_path']);assert sha(source)==item['source_sha256']==sha(Path(item['source']))
            target=archive/source.name
            if target.exists():assert sha(target)==sha(source)
            else:shutil.copyfile(source,target)
        version.setdefault('verified_feature_flags',{}).update({k:True for k in ['controllerCycleMode','restoreLookAtY','restoreSimpleAnimations','restoreNovaDistortion'] if request.get(k)})
        if request.get('originalManagedTimelineSpec'):version.setdefault('verified_feature_flags',{})['originalManagedTimelineSpec']=True
        version['render_verified']=True
        timelineproof['current_revision_render_verified']=True
        current=timelineproof.setdefault('current_revision_verified_captures',[])
        version_entry={**entry,'revision':revision,'archived_host_sha256':host_sha}
        if version_entry not in current:current.append(version_entry)
    verified=timelineproof.setdefault('verified_captures',[])
    if entry not in verified:verified.append(entry)
    write(timelineproofpath,timelineproof);write(archive/'timeline_host_origins.json',timelineproof)
if worldproof and read(dest/'原证据'/sid/'capture_request.json').get('expectedWorldEffects',0)>0:
    worldproof['render_verified']=True
    verified=worldproof.setdefault('verified_captures',[])
    if entry not in verified:verified.append(entry)
    write(base/'world_effect_source_restore.json',worldproof);write(archive/'world_effect_source_restore.json',worldproof)
if adjusterproof:
    types=set(read(dest/'原证据'/sid/'source_support.json')['scripts'])&{'TrailRenderAdjuster','ParticleRenderAdjuster','WorldBuildingAniEffectAni'}
    if types:
        if types&{'TrailRenderAdjuster','ParticleRenderAdjuster'}:types.add('MonoBehaviourWrapped')
        adjusterproof['verified_runtime_types']=sorted(set(adjusterproof.get('verified_runtime_types',[]))|types)
        adjusterproof['all_types_verified']=set(adjusterproof['verified_runtime_types'])=={'TrailRenderAdjuster','ParticleRenderAdjuster','WorldBuildingAniEffectAni','MonoBehaviourWrapped'}
        verified=adjusterproof.setdefault('verified_captures',[])
        if entry not in verified:verified.append(entry)
        write(base/'adjuster_source_restore.json',adjusterproof);write(archive/'adjuster_source_restore.json',adjusterproof)
print(json.dumps({'id':sid,'self_review':manifest['self_review'],'leader':'pending','ready_for_gallery':False,'manifest':str(dest/'manifest.json')},ensure_ascii=False))
