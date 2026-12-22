"""Export source-native Timeline captures to this window's isolated city delivery."""
import argparse,json,hashlib,math,subprocess,shutil,zipfile
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageSequence
from lw_half_gif_codec_01a1f316_20261119 import encode_timeline_gif
R=Path(__file__).resolve().parent.parent;ROOT=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316'
ap=argparse.ArgumentParser();ap.add_argument('--input',required=True,type=Path);ap.add_argument('--native',required=True,type=Path);ap.add_argument('--name',required=True);ap.add_argument('--job',required=True);ap.add_argument('--exclude-ids',nargs='*',default=[]);ap.add_argument('--exclude-reason',default='');ap.add_argument('--e-output',action='store_true');ap.add_argument('--front-transfer',action='store_true');args=ap.parse_args()
if args.front_transfer:
 assert args.e_output,'Delegated capture media stays in owned E storage'
 ROOT=R/'美术资产/交付暂存/A主城_20261119/LW_前半让渡_01a1f316'
assert not args.exclude_ids or args.exclude_reason,'Excluded native runs require an explicit documented reason'
assert '/' not in args.name and '\\' not in args.name
OUT=(Path('E:/CompetitorRender/LWFrontTransfer_01a1f316_20261120/交付' if args.front_transfer else 'E:/CompetitorRender/LWHalf_01a1f316_20261120/交付') if args.e_output else ROOT)/args.name;assert not OUT.exists(),'Keep previous exports immutable'
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
batch=read(args.input/'batch.json');receipt=read(args.native/'receipt.json');scope={r['id']:r for r in read(ROOT/'范围与避撞.json')['records']}
assert {r['id'] for r in batch['runs']}<=set(scope),'Capture must belong to the assigned exact scope'
if args.front_transfer:
 frozen=read(ROOT/'原宿主_V14/manifest.json');apk_sha=sha(args.input/'LwCityOriginal.apk')
 own_apk=Path('D:/CompetitorRender/LWCityHalf_01a1f316_20261119/outputs/LwCityOriginal.apk')
 mixed=read(ROOT/'原宿主_V15/manifest.json') if (ROOT/'原宿主_V15/manifest.json').is_file() else None
 assert apk_sha in (frozen['apk_sha256'],sha(own_apk),mixed['apk_sha256'] if mixed else ''),'Only archived V14/V15 or our unchanged native R8 APK'
assert receipt['uninstall']=='Success' and not receipt['viewer_present_after'] and receipt['job']==args.job
for name in ['封面','详情','逐款JSON','原证据','原帧']:(OUT/name).mkdir(parents=True)
shutil.copyfile(args.input/'batch.json',OUT/'原证据/source_batch.json');shutil.copyfile(args.native/'receipt.json',OUT/'原证据/device_receipt.json')
font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',17);records=[];appearances=[]
captured_ids={r['id'] for r in receipt['runs'] if r.get('captured')};valid_runs=[r for r in batch['runs'] if r['id'] in captured_ids and r['id'] not in args.exclude_ids]
if args.exclude_ids:
 assert set(args.exclude_ids)<=set(r['id'] for r in batch['runs'])
 (OUT/'原证据/excluded_runs.json').write_text(json.dumps({'ids':args.exclude_ids,'reason':args.exclude_reason,'native_receipt':str(args.native/'receipt.json'),'qualified':False},ensure_ascii=False,indent=2),encoding='utf-8')
for r in receipt['runs']:
 if not r.get('captured'):print('BLOCKED_SOURCE_RUN',r['id'],r.get('error','capture incomplete'),flush=True)
assert valid_runs,'No captured native interval in this batch'
sheet=Image.new('RGB',(4*256,len(valid_runs)*288),(85,97,111));draw=ImageDraw.Draw(sheet)
for k,run in enumerate(valid_runs):
 native_run=next(r for r in receipt['runs'] if r['id']==run['id'])
 if not native_run.get('captured'):
  print('BLOCKED_SOURCE_RUN',run['id'],native_run.get('error','capture incomplete'),flush=True);continue
 sid=run['id'];assert sid in scope;expected=scope[sid]['component_counts'];folder=args.native/sid/'cycle';done=read(folder/'done.json');probe=read(folder/'probe.json');cfg=read(args.input/'requests'/(sid+'-cycle.json'))
 assert done['capture_complete'] and not done['failed'] and probe['sourceCountsMatch'] and not probe['loadErrors']
 added=probe.get('requiredAnimatorsAdded',0)
 assert not added or (args.front_transfer and cfg.get('restoreSimpleAnimations') and mixed and apk_sha==mixed['apk_sha256'])
 assert probe['particles']==expected['ParticleSystem'] and probe['animators']==expected['Animator']+added and probe['directors']==expected['PlayableDirector']
 assert probe['missingScripts']==cfg['expectedManualLODCount'] and probe['replayedLODObjects']==len(cfg['lods'])
 if cfg.get('expectedNativeEmptySignalReceivers',0):assert probe.get('nativeEmptySignalsVerified') and probe.get('nativeEmptySignalReceiversBound')==cfg['expectedNativeEmptySignalReceivers']
 assert probe['timelinePlaying'] and probe['timelinePlaybackState']=='Playing' and probe['timelineWrap']=='Loop' and 'Unity.Timeline' in probe['timelineAssetType']
 assert probe['pipelineShaderTag']=='UniversalPipeline' and done['mode']=='one_original_timeline_interval_with_native_animation_and_particles'
 timeline=[json.loads(s) for s in (folder/'frames.jsonl').read_text(encoding='utf-8').splitlines()];assert len(timeline)==done['frames'] and abs(sum(t['duration_seconds'] for t in timeline)-done['source_duration_seconds'])<1e-5
 simple_clock=[]
 if cfg.get('restoreSimpleAnimations'):
  assert args.front_transfer and mixed and apk_sha==mixed['apk_sha256'] and probe.get('simpleAnimations')==cfg['expectedSimpleAnimations']
  assert timeline[0].get('simpleStates'),'Original Default state clock evidence required'
  for state in timeline[0]['simpleStates']:
   times=[s['time'] for frame in timeline for s in frame['simpleStates'] if s['path']==state['path']]
   if args.front_transfer and args.job=='20261119-205253-e06037':
    original=next(r for r in read(ROOT/'源审计/Simple五根_原Default时钟.json')['records'] if r['id']==sid)
    assert original['source_job']==args.job and original['source_sha256']==scope[sid]['source']['sha256'] and original['frames_jsonl_sha256']==sha(folder/'frames.jsonl')
    proof=next(s for s in original['states'] if s['path']==state['path'])
    assert proof['source_state_gate_pass']
    if not proof['original_enabled']:
     assert min(times)==max(times)==0 and not any(s['playing'] for frame in timeline for s in frame['simpleStates'] if s['path']==state['path'])
     simple_clock.append(dict(proof,original_source_proof=str(ROOT/'源审计/Simple五根_原Default时钟.json')))
     continue
   assert max(times)-min(times)>=state['length']-2/done['fps'],('Original Default clock incomplete',sid,state)
   simple_clock.append({'path':state['path'],'clip':state['clip'],'source_length':state['length'],'sampled_min':min(times),'sampled_max':max(times),'gate':'original Default clock traverses source interval; no invented playback'})
 error=max(abs(t['actual_engine_time']-t['time_seconds']) for t in timeline);assert error<.015,error
 frames=[];boxes=[];edge=0;magenta=0;movement=0;bg=(85,97,111)
 for t in timeline:
  with Image.open(folder/'frames'/t['file']) as im:frame=im.convert('RGB')
  a=np.asarray(frame);assert tuple(a[0,0])==bg
  mask=np.any(a!=bg,axis=2);ys,xs=np.where(mask);assert len(xs)>1000,(sid,t['file'],len(xs),'native foreground below acceptance threshold')
  boxes.append((int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)));edge=max(edge,int(mask[0].sum()+mask[-1].sum()+mask[:,0].sum()+mask[:,-1].sum()));magenta=max(magenta,int(np.all(a==[255,0,255],axis=2).sum()))
  if frames:movement=max(movement,int(np.any(a!=np.asarray(frames[0]),axis=2).sum()))
  frames.append(frame)
 assert edge==0 and magenta==0 and movement>0,(sid,edge,magenta,movement)
 width,height=frames[0].size;x0=min(b[0] for b in boxes);y0=min(b[1] for b in boxes);x1=max(b[2] for b in boxes);y1=max(b[3] for b in boxes);side=max(x1-x0,y1-y0)+48
 if side<=min(width,height):
  left=max(0,min(width-side,(x0+x1-side)//2));top=max(0,min(height-side,(y0+y1-side)//2));crop=(left,top,left+side,top+side)
 else:crop=(max(0,x0-24),max(0,y0-24),min(width,x1+24),min(height,y1+24))
 holds=[t['duration_seconds'] for t in timeline]
 cropped=[im.crop(crop) for im in frames];detail=encode_timeline_gif(OUT/'详情'/(sid+'_原Timeline完整区间.gif'),cropped,holds,done['fps'])
 count=min(len(cropped),6*done['fps']);cover_start=max(0,min(len(cropped)-count,round((done['source_duration_seconds']-6)*done['fps']/2)))
 cover=encode_timeline_gif(OUT/'封面'/(sid+'.gif'),cropped[cover_start:cover_start+count],holds[cover_start:cover_start+count],done['fps'],3*2**20)
 assert cover['duration_ms']<=6000 and cover['background_rgb']==[85,97,111]
 # The codec is inherited from the accepted first-half native pipeline; preserve exact background.
 for item in [cover,detail]:
  with Image.open(item['path']) as decoded:
   for im in ImageSequence.Iterator(decoded):
    a=np.asarray(im.convert('RGB'));assert tuple(a[0,0])==bg
    assert not np.any(a[0]!=bg) and not np.any(a[-1]!=bg) and not np.any(a[:,0]!=bg) and not np.any(a[:,-1]!=bg)
 video=OUT/'详情'/(sid+'_原生渲染帧.mp4');ffmpeg=shutil.which('ffmpeg');assert ffmpeg
 subprocess.run([ffmpeg,'-hide_banner','-loglevel','error','-n','-framerate',str(done['fps']),'-i',str(folder/'frames/frame_%06d.png'),'-frames:v',str(len(frames)),'-c:v','libx264','-threads','2','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(video)],check=True,capture_output=True,encoding='utf-8',errors='replace')
 rawzip=OUT/'原帧'/(sid+'_原PNG帧.zip')
 with zipfile.ZipFile(rawzip,'w',compression=zipfile.ZIP_STORED) as z:
  for t in timeline:z.write(folder/'frames'/t['file'],'frames/'+t['file'])
  for f in ['done.json','probe.json','frames.jsonl']:z.write(folder/f,f)
 evidence=OUT/'原证据'/sid;evidence.mkdir()
 for f in ['done.json','probe.json','frames.jsonl']:shutil.copyfile(folder/f,evidence/f)
 shutil.copyfile(args.input/'requests'/(sid+'-cycle.json'),evidence/'capture_request.json')
 for n,label in [(0,'首帧'),(len(cropped)//2,'中帧'),(len(cropped)-1,'末帧')]:cropped[n].save(evidence/(label+'.png'))
 for j,n in enumerate([0,len(cropped)//3,2*len(cropped)//3,len(cropped)-1]):
  thumb=cropped[n].copy();thumb.thumbnail((256,256));x=j*256;y=k*288;sheet.paste(thumb,(x+(256-thumb.width)//2,y));draw.text((x+4,y+260),f'{sid} / {n/done["fps"]:.2f}s',font=font,fill='white')
 record={'id':sid,'key':scope[sid]['key'],'name':run['name'],'game':'Last War','category':'A','ledger_ordinal':scope[sid]['ordinal'],'configured_root':scope[sid]['configured_root'],'original_source':scope[sid]['source'],'source_root_path_id':scope[sid]['root_path_id'],'source_job':args.job,'render_source':'original DLC world root with original Timeline2019 runtime DLL/native Animator and PS on AWM Android','game_client_recording':False,'cover':cover,'details':detail,'cover_label':'节选，完整周期见详情' if done['source_duration_seconds']>6 else '原Timeline完整区间，原速','cover_excerpt_start_seconds':0,'timeline_source_duration_seconds':done['source_duration_seconds'],'cycle_basis':'one full original auto-looping Timeline interval; native attached animations/particles; no strict random-pixel/independent-emitter LCM return assertion','source_counts':{'animators':probe['animators'],'directors':probe['directors'],'particles':probe['particles'],'missing_SceneLODEffect_manually_replayed':probe['missingScripts'],'source_LOD0_objects_replayed':probe['replayedLODObjects']},'camera':{'euler':[45,0,0],'FOV':10,'native_output_size':[width,height],'position':probe['cameraPosition'],'native_bounds_preroll_frames':probe['preflightFrames']},'original_render_frames_mp4':{'path':str(video),'sha256':sha(video),'source':'native render frames; not a game-client recording'},'original_frames':{'path':str(rawzip),'sha256':sha(rawzip)},'crop_union_all_frames':crop,'max_foreground_edge_pixels':edge,'exact_error_magenta_pixels':magenta,'motion_changed_pixels':movement,'engine_time_error_max_seconds':error,'background_rgb':[85,97,111],'scope':'original shaders, native UniversalForward/SRPDefaultUnlit, neutral preview illumination; original complete URP scene/postprocessing not recreated','has_dynamic':'是','self_visual_review':'pending','qualified':False,'ready_for_gallery':False,'leader_verdict':'pending','website_modified':False,'source_snapshot_verified':True}
 record['camera']['framing']='fixed camera distance estimated from full native Timeline visible-pixel union; Euler/FOV unchanged' if cfg.get('fitVisiblePixels') else 'native renderer/particle bounds fixed framing'
 record['camera']['initial_fit']='source model bounds; PS AABB omitted as seed' if cfg.get('fitVisiblePixels') and probe['preflightFrames']==0 else 'source model plus native PS renderer bounds'
 record['cover_excerpt_start_seconds']=cover_start/done['fps'];record['cover_selection']='centered original-speed6s window; full native Timeline and original frames retained'
 if args.front_transfer:
  is_mixed=bool(mixed and apk_sha==mixed['apk_sha256']);record['host_provenance']={'APK_sha256':apk_sha,'host':'handed-over V14' if apk_sha==frozen['apk_sha256'] else 'frozen V15 original Simple+Timeline' if is_mixed else 'own previously validated R8','archive':str(ROOT/'原宿主_V15/manifest.json') if is_mixed else str(ROOT/'原宿主_V14/manifest.json') if apk_sha==frozen['apk_sha256'] else str(R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316/源审计/R8_原生Signal门禁构建.json'),'source_code_not_replaced_for_old_capture':True}
  if simple_clock:record.update(original_simple_clock_validation=simple_clock,runtime_added_required_animators=added,original_source_animators=expected['Animator'])
 if cfg.get('expectedNativeEmptySignalReceivers',0):record['original_native_empty_signal_receiver']={'assembly':'original Unity.Timeline.dll','expected_count':cfg['expectedNativeEmptySignalReceivers'],'bound_count':probe['nativeEmptySignalReceiversBound'],'registered_signals_empty':True,'source_empty_event_proof':str(ROOT/'源审计/16199_SignalReceiver原绑定.json'),'original_component_preserved':True}
 if cfg.get('originalOrphanPSRenderers'):
  record['source_orphan_particle_renderers']=cfg['originalOrphanPSRenderers'];record['source_configuration_caveat']='原源含无ParticleSystem的独立ParticleSystemRenderer；组件保留，仅宿主测界及材质验空值按逐对象原件证据处理，不泛化忽略运行时丢失PS'
 (OUT/'逐款JSON'/(sid+'.json')).write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8');records.append(record)
 print('EXPORTED',json.dumps({'id':sid,'cover_bytes':cover['bytes'],'cover_ms':cover['duration_ms'],'detail_ms':detail['duration_ms'],'crop':crop,'edge':edge,'motion':movement},ensure_ascii=False),flush=True)
sheet.save(OUT/'首中末接触表.png');manifest={'at':__import__('datetime').datetime.now().astimezone().isoformat(),'configuration_count':len(records),'appearance_count':len(records),'records':records,'source_job':args.job,'ready_for_gallery':False,'self_review':'pending','leader_verdict':'pending','contact_sheet':str(OUT/'首中末接触表.png'),'website_modified':False}
(OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8');print('MANIFEST',OUT/'manifest.json',flush=True)
