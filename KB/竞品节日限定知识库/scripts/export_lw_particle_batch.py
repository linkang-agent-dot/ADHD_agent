"""Produce original-speed GIF covers/details and per-configuration evidence; no invented motion."""
import hashlib,json,math,shutil,subprocess,zipfile,argparse
from pathlib import Path
from datetime import datetime
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageSequence
from original_gif_codec import encode_original_gif
from contact_fonts import contact_font
from original_controller_cycle_validation import validate_original_controller_clock
from original_managed_timeline_validation import validate_original_managed_timeline
ROOT=Path(__file__).resolve().parent.parent
BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119')
ap=argparse.ArgumentParser();ap.add_argument('--source-dir',type=Path,default=Path(r'D:\gamelab_cache\_awm\20261119\lwcity_v6-original-camera-batch'));ap.add_argument('--native-dir',type=Path,default=Path(r'D:\gamelab_cache\_awm\20261119\lwcity_v6_outputs\out'))
ap.add_argument('--dest-name',default='LastWar原DLC_首批10配置6外观');ap.add_argument('--contact-name',default='LW原DLC_首批10配置6外观');ap.add_argument('--contact-date',default=datetime.now().strftime('%Y%m%d'));ap.add_argument('--job',default='20261119-132618-aa92b8');ap.add_argument('--archive-root',type=Path);ap.add_argument('--pixel-diagnostic-candidate',action='store_true');ap.add_argument('--only-ids',nargs='+');ap.add_argument('--source-null-material-diagnostic-candidate',action='store_true');args=ap.parse_args()
assert '/' not in args.dest_name and '\\' not in args.dest_name
SOURCE=args.source_dir;NATIVE=args.native_dir
DEST=ROOT/'美术资产/交付暂存/A主城_20261119'/args.dest_name
assert len(args.contact_date)==8 and args.contact_date.isdigit()
CONTACT=ROOT/'美术资产/审查接触表'/args.contact_date/'A主城_01a1f32a'
assert not DEST.exists(), 'Preserve previous exports; inspect before rerunning'
for name in ['封面','详情','原帧','原证据','逐款JSON']:(DEST/name).mkdir(parents=True)
ARCHIVE=DEST/'原帧'
if args.archive_root:
    assert args.archive_root.resolve().is_relative_to(Path('E:/CompetitorRender/LWFront_01a1f32a_20261119/原帧留档').resolve())
    ARCHIVE=args.archive_root/args.dest_name;assert not ARCHIVE.exists();ARCHIVE.mkdir(parents=True)
CONTACT.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
batch=read(SOURCE/'batch.json');receipt=read(NATIVE/'receipt.json')
if args.only_ids:
    wanted=set(args.only_ids);available={a['id'] for r in batch['runs'] for a in r['aliases']};assert wanted<=available
    selected=[r for r in batch['runs'] if {a['id'] for a in r['aliases']}<=wanted]
    assert {a['id'] for r in selected for a in r['aliases']}==wanted,'Do not split same-appearance alias groups'
    batch={**batch,'runs':selected,'configuration_count':len(wanted),'appearance_count':len(selected)}
assert receipt['uninstall']=='Success' and not receipt['viewer_present_after']
shutil.copyfile(SOURCE/'batch.json',DEST/'原证据/source_batch.json');shutil.copyfile(NATIVE/'receipt.json',DEST/'原证据/device_receipt.json')
font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',18)
small=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',14)
temporal=Image.new('RGB',(768*min(2,len(batch['runs'])),300*math.ceil(len(batch['runs'])/2)),'#f5f5f5');td=ImageDraw.Draw(temporal)
grid=Image.new('RGB',(320*min(5,batch['configuration_count']),380*math.ceil(batch['configuration_count']/5)),'#f5f5f5');gd=ImageDraw.Draw(grid)
records=[];appearances=[];blocked_runs=[];ffmpeg=shutil.which('ffmpeg');assert ffmpeg

def gif(path,frames,fps,max_bytes=None,durations_seconds=None):
    return encode_original_gif(path,frames,fps,max_bytes,durations_seconds)

for n,run in enumerate(batch['runs']):
    native_receipt=next(r for r in receipt['runs'] if r['id']==run['id'])
    if not native_receipt['captured']:
        blocked_runs.append(native_receipt);continue
    sid=run['id'];folder=NATIVE/sid;cycle=folder/'cycle';done=read(cycle/'done.json');probe=read(cycle/'probe.json');diagnostic=read(folder/'diagnostic/probe.json')
    native_receipt=next(r for r in receipt['runs'] if r['id']==sid)
    assert native_receipt['captured'] and done['capture_complete'] and probe['sourceCountsMatch'] and not probe['loadErrors']
    assert probe['pipelineShaderTag']=='UniversalPipeline'
    support=read(BASE/('night/'+sid+'_runtime_support.json'));assert probe['particles']==len(support['particles'])
    restored=probe.get('simpleAnimations',0);request=read(SOURCE/'requests'/(sid+'-cycle.json'))
    is_timeline=request.get('timelineMode',False)
    is_controller=request.get('controllerCycleMode',False)
    is_manual=request.get('manualOriginalState',False)
    is_managed=bool(request.get('originalManagedTimelineSpec'))
    is_source_null=bool(request.get('sourceUnassignedMaterialDiagnosticOnly'))
    assert is_source_null==args.source_null_material_diagnostic_candidate,'Original null slots require an explicit unqualified diagnostic export'
    if is_source_null:
        assert probe['diagnosticOnly'] and done['diagnosticOnly'] and request['originalUnassignedMaterialDiagnostics']
        source_null_proof=request['sourceUnassignedMaterialProof'];p=Path(source_null_proof['path']);assert sha(p)==source_null_proof['sha256']
        assert read(p)['source']['sha256']==run['source_root_sha256']
    if request.get('restoreNovaDistortion'):
        assert probe['novaCounters']==request['expectedNovaCounters'] and probe['novaCounterAssembly']=='Nova'
        assert probe['novaApplyShader']=='Hidden/Nova/Particles/ApplyDistortion' and probe['novaCapturedFrames']==done['frames']
    manual_label='原片段手动触发展示·非地图默认自动循环'
    if is_manual:assert probe['manualOriginalStateTriggered'] and probe['originalStateName']==request['originalStateName'] and request['manualOriginalStateProof']['display_label']==manual_label
    assert probe.get('legacyAnimations',0)==request.get('expectedLegacyAnimations',0)
    if not is_managed:assert probe.get('shadowLOD',0)==request.get('expectedShadowLOD',0)
    assert probe['replayedLODObjects']==len(support['lods'])
    if is_controller:
        assert is_timeline and probe['directors']==request['expectedDirectors']==0 and probe['animators']==request['expectedAnimators']==1
        assert probe['missingScripts']==request['expectedManualLODCount']==support['scripts'].count('SceneLODEffect')
        assert abs(request['originalControllerCycle']['period']-done['source_duration_seconds'])<1e-8
    elif is_timeline:
        assert probe['directors']==request['expectedDirectors'] and (probe['directors']==1 or request.get('sourcePrimaryDirectorAssetName') or is_managed) and probe['animators']==request['expectedAnimators']+probe.get('requiredAnimatorsAdded',0)
        assert probe['missingScripts']==request['expectedManualLODCount']==support['scripts'].count('SceneLODEffect')
        assert 'Unity.Timeline' in probe['timelineAssetType']
        if is_managed:assert probe['timelineWrap']=='OriginalManagedLoop'
        else:assert probe['timelinePlaying'] and probe['timelineWrap']=='Loop'
        assert abs(probe['timelineDuration']-done['source_duration_seconds'])<1e-8
    else:
        assert probe['directors']==0
        assert probe['missingScripts']==len(support['scripts'])-probe.get('restoredScripts',restored+probe.get('worldEffects',0))
    assert probe.get('worldEffects',0)==request.get('expectedWorldEffects',0)
    if restored:assert restored==request['expectedSimpleAnimations'] and probe['animators']==request['expectedAnimators']+probe['requiredAnimatorsAdded']
    elif not is_timeline:assert probe['animators']==0
    timeline=[json.loads(line) for line in (cycle/'frames.jsonl').read_text(encoding='utf-8').splitlines()]
    assert len(timeline)==done['frames'] and abs(sum(r['duration_seconds'] for r in timeline)-done['source_duration_seconds'])<1e-5
    timing_error=max(abs(r['actual_engine_time']-r['time_seconds']) for r in timeline);assert timing_error<.015
    if is_source_null:
        for frame in timeline:
            states=frame['originalUnassignedMaterialStates'];assert len(states)==len(request['originalUnassignedMaterialDiagnostics'])
            assert all(s['material']=='<original source PPtr0; retained diagnostic>' and s['shader']=='<none>' and not s['supported'] for s in states)
    if request.get('sourcePlaybackTopologyProof'):
        p=Path(request['sourcePlaybackTopologyProof']['path']);assert sha(p)==request['sourcePlaybackTopologyProof']['sha256']
        topology=read(p);assert topology['source']['sha256']==run['source_root_sha256'] and topology['source_empty_default_specs']==request['originalEmptySimpleDefaults']
        primary_samples=[]
        for frame in timeline:
            states=frame['originalDirectorStates'];assert len(states)==request['expectedDirectors']
            primary=[s for s in states if s['primary']];assert len(primary)==1;state=primary[0]
            assert state['asset']==request['sourcePrimaryDirectorAssetName'] and state['active'] and state['enabled'] and state['playing'] and state['wrap']=='Loop';primary_samples.append(state['time'])
        assert max(primary_samples)-min(primary_samples)>=done['source_duration_seconds']-2/done['fps']
    controller_clock=validate_original_controller_clock(timeline,request['originalControllerCycle'],done['fps']) if is_controller else None
    managed_clock=validate_original_managed_timeline(timeline,request,done,run['source_root_sha256']) if is_managed else None
    clock_gaps=[]
    if restored and not is_managed:
        for state in timeline[0]['simpleStates']:
            if state.get('sourceDefaultEmpty'):
                assert request.get('originalEmptySimpleDefaults') and 'clock not applicable' in state['clip'] and not state['playing']
                continue
            if is_manual:assert state['stateName']==request['originalStateName']
            samples=[x['time'] for r in timeline for x in r['simpleStates'] if x['path']==state['path']]
            if max(samples)-min(samples)<state['length']-2/done['fps']:
                clock_gaps.append({'path':state['path'],'clip':state['clip'],'source_length':state['length'],'sampled_min':min(samples),'sampled_max':max(samples),'first_state':state})
    for state in timeline[0].get('originalLegacyStates',[]):
        if not state['playing']:continue
        samples=[x['time'] for r in timeline for x in r.get('originalLegacyStates',[]) if x['path']==state['path'] and x['name']==state['name']]
        if max(samples)-min(samples)<state['length']-2/done['fps']:clock_gaps.append({'path':state['path'],'clip':state['clip'],'source_length':state['length'],'sampled_min':min(samples),'sampled_max':max(samples),'first_state':state,'kind':'original_legacy_Animation'})
    if clock_gaps:
        blocked_runs.append({'id':sid,'captured':True,'postprocess_blocked':'Original Default clip clock did not traverse the source interval','clock_evidence':clock_gaps,'native_frames':str(cycle/'frames.jsonl')})
        print(json.dumps({'id':sid,'postprocess_blocked':'Original Default clock incomplete','states':len(clock_gaps)}),flush=True)
        continue
    n=len(appearances)
    files=[cycle/'frames'/r['file'] for r in timeline];frames=[Image.open(p).convert('RGB') for p in files];bg=frames[0].getpixel((0,0))
    if request.get('restoreNovaDistortion'):
        calibration=read(cycle/'native_background_calibration.json')
        assert calibration['uniform_pixels']==64 and calibration['camera_mask_restored'] and not calibration['source_pixels_recolored']
        assert calibration['method']=='original_native_Nova_passes_clear_only_camera_cullingMask_zero' and tuple(calibration['rgb'])==bg
    boxes=[];magenta=0;edge=0;motion=0;low_foreground=[]
    for frame_index,frame in enumerate(frames):
        a=np.asarray(frame);mask=np.any(a!=bg,axis=2);ys,xs=np.where(mask)
        if len(xs)<=1000:low_foreground.append({'index':frame_index,'foreground_pixels':int(len(xs)),'path':str(files[frame_index])})
        boxes.append((int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)) if len(xs) else (0,0,0,0))
        magenta=max(magenta,int(np.all(a==[255,0,255],axis=2).sum()));edge=max(edge,int(mask[0].sum()+mask[-1].sum()+mask[:,0].sum()+mask[:,-1].sum()))
        motion=max(motion,int(np.any(a!=np.asarray(frames[0]),axis=2).sum()))
    # The user explicitly allows empty/sparse transition frames in a complete cycle.
    # Preserve them and require visual review; only a motionless result blocks here.
    if low_foreground:print(json.dumps({'id':sid,'review_flag':'sparse original transition frames; full subject and full presentation must be visually checked','frames':len(low_foreground),'samples':low_foreground[:4]},ensure_ascii=False),flush=True)
    if magenta>0 or motion<=0:
        issue={'id':sid,'captured':True,'postprocess_blocked':'Native pixel/visibility gate requires source/frame review; exact color or a sparse transition is not by itself an engine-error diagnosis','max_exact_magenta_pixels':magenta,'max_motion_pixels':motion,'low_foreground_frame_count':len(low_foreground),'low_foreground_samples':low_foreground[:12],'native_frames':str(cycle/'frames')}
        blocked_runs.append(issue);print(json.dumps(issue,ensure_ascii=False),flush=True)
        if not((args.pixel_diagnostic_candidate and 0<magenta<=2 or is_source_null) and motion>0 and edge==0):continue
    nonempty_boxes=[b for b in boxes if b[2]>b[0] and b[3]>b[1]];assert nonempty_boxes
    x0=min(b[0] for b in nonempty_boxes);y0=min(b[1] for b in nonempty_boxes);x1=max(b[2] for b in nonempty_boxes);y1=max(b[3] for b in nonempty_boxes)
    width,height=frames[0].size;side=max(x1-x0,y1-y0)+48
    if side<=min(width,height):
        left=max(0,min(width-side,int((x0+x1-side)/2)));top=max(0,min(height-side,int((y0+y1-side)/2)));box=(left,top,left+side,top+side)
    else:box=(max(0,x0-24),max(0,y0-24),min(width,x1+24),min(height,y1+24))
    durations=[r['duration_seconds'] for r in timeline]
    detail_suffix='_原命名片段与特效完整记录.gif' if is_manual else '_原Timeline完整区间.gif' if is_timeline else '_原Default与特效完整区间.gif' if restored else '_原发射器完整区间.gif'
    cropped=[frame.crop(box) for frame in frames];full=gif(DEST/'详情'/(sid+detail_suffix),cropped,done['fps'],durations_seconds=durations)
    count=min(len(frames),6*done['fps']);cover=gif(DEST/'封面'/(sid+'.gif'),cropped[:count],done['fps'],3*1024**2,durations[:count]);assert cover['duration_ms']<=6000
    video=DEST/'详情'/(sid+'_原渲染帧.mp4')
    command=[ffmpeg,'-hide_banner','-loglevel','error','-n','-framerate',str(done['fps']),'-i',str(cycle/'frames/frame_%06d.png'),'-frames:v',str(len(frames)),'-c:v','libx264','-threads','2','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(video)]
    subprocess.run(command,check=True,capture_output=True,encoding='utf-8',errors='replace')
    rawzip=ARCHIVE/(sid+'_原PNG帧.zip')
    with zipfile.ZipFile(rawzip,'w',compression=zipfile.ZIP_STORED) as archive:
        for p in files:archive.write(p,'frames/'+p.name)
        for name in ['frames.jsonl','done.json','probe.json']:archive.write(cycle/name,name)
        for name in ['native_background_calibration.json','source_root_framing_seed.json','neutral_light_probe.json']:
            if (cycle/name).exists():archive.write(cycle/name,name)
    evidence=DEST/'原证据'/sid;evidence.mkdir()
    for name,path in [('source_support.json',BASE/('night/'+sid+'_runtime_support.json')),('capture_request.json',SOURCE/'requests'/(sid+'-cycle.json')),('diagnostic_probe.json',folder/'diagnostic/probe.json')]:shutil.copyfile(path,evidence/name)
    for name in ['native_background_calibration.json','source_root_framing_seed.json','neutral_light_probe.json']:
        if (cycle/name).exists():shutil.copyfile(cycle/name,evidence/name)
    image=cropped[len(cropped)//2];image.save(evidence/'中帧.png')
    if is_source_null:shutil.copyfile(Path(request['sourceUnassignedMaterialProof']['path']),evidence/'original_unassigned_materials.json')
    for j,index in enumerate([0,len(cropped)//2,len(cropped)-1]):
        thumb=cropped[index].copy();thumb.thumbnail((256,256));x=(n%2)*768+j*256;y=(n//2)*300+40;temporal.paste(thumb,(x+(256-thumb.width)//2,y))
    title=sid+' '+run['name']+(' [未合格诊断]' if is_source_null else '')
    td.text(((n%2)*768+8,(n//2)*300+4),title,font=contact_font(title,18),fill='#151515')
    td.text(((n%2)*768+8,(n//2)*300+24),f"原周期 {done['source_duration_seconds']:g}s / {len(frames)}帧 | 首/中/末",font=small,fill='#333333')
    visual={'id':sid,'name':run['name'],'aliases':[a['id'] for a in run['aliases']],'cover':cover,'detail':full,'mp4':{'path':str(video),'sha256':sha(video),'source':'original rendered frames at native12fps; not a game-client screen recording'},
            'original_frames':{'path':str(rawzip),'sha256':sha(rawzip)},'crop_union_all_frames':box,'max_exact_magenta_pixels':magenta,'max_foreground_edge_pixels':edge,'max_motion_pixels':motion,'engine_time_max_error_s':timing_error,
            'source_primary':run['primary'],'source_shader_environment':'original shaders, native UniversalForward passes, neutral preview illumination; original full URP scene/postprocess not reproduced',
            'pixel_diagnostic_only':bool(args.pixel_diagnostic_candidate and magenta),'original_controller_cycle_validation':controller_clock,'qualified':False,'self_visual_review':'pending','leader_verdict':'pending','ready_for_gallery':False}
    if is_manual:visual.update(manual_original_state_display=True,original_state_name=request['originalStateName'],display_mode_label=manual_label,card_display_note=manual_label,detail_display_note=manual_label,cover_label=manual_label+('；节选，完整记录见详情' if done['source_duration_seconds']>6 else '；原速完整记录'))
    visual.update(sparse_original_transition_frame_count=len(low_foreground),sparse_original_transition_samples=low_foreground[:12],complete_subject_visual_review_required=bool(low_foreground))
    if is_source_null:visual.update(source_unassigned_material_diagnostic_only=True,source_unassigned_material_proof=request['sourceUnassignedMaterialProof'],self_visual_review='未合格诊断：原空材质槽保留，等待G5判定')
    appearances.append(visual)
    for alias in run['aliases']:
        original=read(ROOT/('美术资产/主城皮肤_批次_20261119/LastWar/DLC原根判定/'+alias['id']+'.json'))
        assert original['source']['sha256']==run['source_root_sha256']
        record={'game':'Last War',**alias,'appearance_id':sid,'same_appearance_as':None if alias['id']==sid else 'last_war-skin-'+sid,'has_dynamic':'是','has_dynamic_evidence':original['dynamic_evidence'],
                'original_source':original['source'],'source_world_root_path_id':original['root_path_id'],'render_source':'original_DLC_native_automatic_Animator_controller_and_particles_on_AWM_Android' if is_controller else 'original_DLC_native_Timeline_Animator_and_particles_on_AWM_Android' if is_timeline else 'original_DLC_native_particles_on_AWM_Android','game_client_recording':False,
                'camera':dict(batch['camera'],native_output_size=[width,height],native_particle_bounds_preroll_frames=probe.get('preflightFrames',0),position=probe['cameraPosition']),'cover':cover,'details':full,'original_frames':visual['original_frames'],'original_render_frames_mp4':visual['mp4'],
                'cycle_basis':{'captured_original_interval_seconds':done['source_duration_seconds'],'source_timing_mode':done['mode'],'source_emitter_duration':run['primary']['length'],'restored_original_SimpleAnimation_count':restored,'original_default_clips':probe.get('originalSimpleStates',timeline[0].get('simpleStates',[])),'original_aux_controller_specs':request.get('originalControllers',[]),'original_controller_cycle':request.get('originalControllerCycle'),'original_controller_cycle_validation':controller_clock,'all_original_native_particles':probe['particles'],'native_preroll_frames':probe.get('preflightFrames',0),'strict_random_pixel_phase_return_asserted':False},
                'cover_label':'节选，完整周期见详情' if done['source_duration_seconds']>6 else ('原Default与有限发射器区间，原速' if restored else '最长原发射器完整区间，原速'),
                'pixel_diagnostic_only':bool(args.pixel_diagnostic_candidate and magenta),'qualified':False,'self_visual_review':'pending','leader_verdict':'pending','ready_for_gallery':False,'gap':('像素旗标诊断候选，不计合格：需人工复核原RGB色值点是否为粉材质。' if args.pixel_diagnostic_candidate and magenta else '')+'待逐款视觉核验；原URP全场景/后处理未重建，保留为原资源中性预览宿主'}
        record['cycle_basis']['original_legacy_animation_count']=probe.get('legacyAnimations',0);record['cycle_basis']['original_legacy_states']=timeline[0].get('originalLegacyStates',[])
        if is_source_null:
            record.update(source_unassigned_material_diagnostic_only=True,source_unassigned_material_proof=request['sourceUnassignedMaterialProof'],self_visual_review='未合格诊断：原空材质槽保留，等待G5判定')
            record['gap']='未合格诊断：原PPtr0空材质槽全程保留，未填补、未隐藏对象，等待G5判定。'+record['gap']
        if is_managed:
            record.update(render_source='original_DLC_original_automatic_SimpleTimelinePlayer_on_AWM_Android',original_managed_timeline_proof=request['originalManagedTimelineProof'])
            record['cycle_basis'].update(original_managed_timeline_validation=managed_clock,original_managed_named_clips=record['cycle_basis']['original_default_clips'],original_default_clips=[])
            source_proof=Path(request['originalManagedTimelineProof']['path']);shutil.copyfile(source_proof,evidence/'original_managed_timeline_source.json')
        if request.get('sourcePlaybackTopologyProof'):
            record.update(source_playback_topology_proof=request['sourcePlaybackTopologyProof'],original_empty_default_clips_preserved=True)
            record['cycle_basis']['original_source_empty_defaults']=request['originalEmptySimpleDefaults'];record['cycle_basis']['original_default_clips']=[s for s in record['cycle_basis']['original_default_clips'] if not s.get('sourceDefaultEmpty')]
            record['gap']='原Default全部为空，保持原空绑定和启用状态；动态来自原自动主Timeline/PS，不宣称空Default已播放。'+record['gap']
        if is_manual:
            record.update(render_source='original_DLC_named_SimpleAnimation_manual_segment_and_native_particles_on_AWM_Android',manual_original_state_display=True,original_state_name=request['originalStateName'],display_mode_label=manual_label,card_display_note=manual_label,detail_display_note=manual_label,cover_label=visual['cover_label'],manual_original_state_proof=request['manualOriginalStateProof'])
            record['cycle_basis']['original_named_clips']=record['cycle_basis']['original_default_clips'];record['cycle_basis']['original_default_clips']=[];record['gap']=manual_label+'；'+record['gap']
        records.append(record);(DEST/'逐款JSON'/(alias['id']+'.json')).write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
        i=len(records)-1;thumb=image.copy();thumb.thumbnail((300,300));x=(i%5)*320;y=(i//5)*380+60;grid.paste(thumb,(x+(320-thumb.width)//2,y));title=alias['id']+' '+alias['name'];gd.text((x+8,(i//5)*380+6),title,font=contact_font(title,14),fill='#111111');gd.text((x+8,(i//5)*380+29),'原根 '+sid+('（同外观）' if alias['id']!=sid else ''),font=small,fill='#333333')
    if is_source_null:
        for i in range(len(records)-len(run['aliases']),len(records)):gd.text(((i%5)*320+8,(i//5)*380+47),'原空槽诊断·未合格',font=small,fill='#a12020')
    print(json.dumps({'id':sid,'cover_bytes':cover['bytes'],'cover_ms':cover['duration_ms'],'full_ms':full['duration_ms'],'crop':box,'edge_pixels':edge,'motion_pixels':motion},ensure_ascii=False),flush=True)

if records:grid=grid.crop((0,0,320*min(5,len(records)),380*math.ceil(len(records)/5)))
if appearances:temporal=temporal.crop((0,0,768*min(2,len(appearances)),300*math.ceil(len(appearances)/2)))
contact=CONTACT/(args.contact_name+'.png');grid.save(contact);temporal_contact=CONTACT/(args.contact_name+'_首中末.png');temporal.save(temporal_contact)
manifest={'game':'Last War','configuration_count':len(records),'appearance_count':len(appearances),'blocked_runs':blocked_runs,'source_job':args.job,'snapshot_matches':True,'self_review':'pending','leader_verdict':'pending','ready_for_gallery':False,
          'records':records,'appearances':appearances,'contact_sheet':str(contact),'temporal_contact_sheet':str(temporal_contact),'scope':'A主城原资源预览。原机位Euler45/0/0 FOV10；原PS与原Shader运行；中性原通道宿主，未声称原游戏全环境等价。'}
(DEST/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'manifest':str(DEST/'manifest.json'),'contact':str(contact),'temporal_contact':str(temporal_contact)},ensure_ascii=False))
