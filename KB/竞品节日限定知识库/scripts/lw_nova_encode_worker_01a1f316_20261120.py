"""LW frozen native Nova captures -> review candidates. No resource or clock alterations."""
import hashlib,json,math,os,shutil,subprocess,sys,zipfile
from pathlib import Path
deps=Path('_deps');deps.mkdir(exist_ok=True)
for wheel in Path('wheels').glob('*.whl'):
 with zipfile.ZipFile(wheel) as z:
  assert all(not Path(n).is_absolute() and '..' not in Path(n).parts for n in z.namelist());z.extractall(deps)
sys.path.insert(0,str(deps.resolve()))
import numpy as np
from PIL import Image,ImageDraw,ImageSequence
from original_gif_codec import encode_original_gif
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
N=Path('native/out');O=Path('out');O.mkdir(exist_ok=True)
receipt=read(N/'receipt.json');batch=read(Path('batch.json'));metadata=read(Path('metadata.json'))
assert receipt['uninstall']=='Success' and not receipt['viewer_present_after'] and not receipt['game_client_installed']
rows=batch['runs'];records=[];blocked=[];ffmpeg=str(Path('tools/ffmpeg.exe').resolve())
source_sheet=Image.new('RGB',(1500,260*len(rows)),'#eee');sd=ImageDraw.Draw(source_sheet)
cover_sheet=Image.new('RGB',(1200,280*len(rows)),'#eee');cd=ImageDraw.Draw(cover_sheet)
def thumb(sheet,im,x,y,w,h):
 im=im.copy();im.thumbnail((w,h),Image.Resampling.LANCZOS);sheet.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2))
def relative(info):info['path']=Path(info['path']).relative_to(O).as_posix();return info
def crop_box(boxes,w,h):
 nonempty=[b for b in boxes if b];assert nonempty
 x0=min(b[0] for b in nonempty);y0=min(b[1] for b in nonempty);x1=max(b[2] for b in nonempty);y1=max(b[3] for b in nonempty);side=max(x1-x0,y1-y0)+48
 if side<=min(w,h):
  left=max(0,min(w-side,(x0+x1-side)//2));top=max(0,min(h-side,(y0+y1-side)//2));return left,top,left+side,top+side
 return max(0,x0-24),max(0,y0-24),min(w,x1+24),min(h,y1+24)
for row_index,run in enumerate(rows):
 sid=run['id'];rr=next(r for r in receipt['runs'] if r['id']==sid)
 if not rr.get('captured'):blocked.append(rr);continue
 try:
  C=N/sid/'cycle';done=read(C/'done.json');probe=read(C/'probe.json');cfg=read(Path('requests')/(sid+'-cycle.json'));times=[json.loads(line) for line in (C/'frames.jsonl').read_text(encoding='utf-8').splitlines()]
  assert done['capture_complete'] and not done['failed'] and not done['diagnosticOnly'] and probe['phase']=='done'
  assert probe['sourceCountsMatch'] and not probe['loadErrors'] and probe['pipelineShaderTag']=='UniversalPipeline' and probe['graphics']=='OpenGLES3' and probe['colorSpace']=='Linear'
  dual=sid=='16088' and bool(cfg.get('sourcePlaybackTopologyProof'))
  assert probe['particles']==cfg['expectedParticles'] and probe['animators']==cfg['expectedAnimators']+probe.get('requiredAnimatorsAdded',0) and probe['directors']==cfg['expectedDirectors']==(2 if dual else 1)
  assert probe['missingScripts']==cfg['expectedManualLODCount'] and probe['replayedLODObjects']==len(cfg['lods'])
  if not dual:assert probe['novaCounters']==cfg['expectedNovaCounters'] and probe['novaCounterAssembly']=='Nova' and probe['novaApplyShader']=='Hidden/Nova/Particles/ApplyDistortion' and probe['novaCapturedFrames']==done['frames']
  assert probe['timelinePlaying'] and probe['timelineWrap']=='Loop' and 'Unity.Timeline' in probe['timelineAssetType'] and abs(probe['timelineDuration']-done['source_duration_seconds'])<1e-8
  assert len(times)==done['frames'] and abs(sum(t['duration_seconds'] for t in times)-done['source_duration_seconds'])<1e-5
  error=max(abs(t['actual_engine_time']-t['time_seconds']) for t in times);assert error<.015
  director_clock=None
  if dual:
   assert not cfg.get('restoreNovaDistortion') and not cfg['restoreSimpleAnimations'] and cfg['sourcePrimaryDirectorPath']==[1]
   primary_times=[]
   for frame in times:
    states=frame['originalDirectorStates'];assert len(states)==2
    primary=[d for d in states if d['primary']];empty=[d for d in states if not d['primary']];assert len(primary)==len(empty)==1
    d=primary[0];assert d['asset']==cfg['sourcePrimaryDirectorAssetName'] and d['active'] and d['enabled'] and d['playing'] and d['wrap']=='Loop';primary_times.append(d['time'])
    assert empty[0]['asset']=='<missing>' and empty[0]['enabled'] and empty[0]['active'] and not empty[0]['playing'] and empty[0]['time']==0
   assert max(primary_times)-min(primary_times)>=done['source_duration_seconds']-2/done['fps']
   director_clock={'primary_asset':cfg['sourcePrimaryDirectorAssetName'],'min':min(primary_times),'max':max(primary_times),'original_null_root_director_preserved':True,'source_topology_proof':cfg['sourcePlaybackTopologyProof']}
  simple_clock=[]
  if cfg.get('restoreSimpleAnimations'):
   assert probe['simpleAnimations']==cfg['expectedSimpleAnimations'] and times[0]['simpleStates']
   for state in times[0]['simpleStates']:
    values=[s['time'] for t in times for s in t['simpleStates'] if s['path']==state['path']]
    assert max(values)-min(values)>=state['length']-2/done['fps'],('Original Default clock incomplete',state)
    simple_clock.append(dict(state,sampled_min=min(values),sampled_max=max(values)))
  if dual:calibration={'rgb':[85,97,111],'method':'original neutral native pipeline without Nova; exact frame background checked','source_pixels_recolored':False}
  else:
   calibration=read(C/'native_background_calibration.json');assert calibration['uniform_pixels']==64 and calibration['camera_mask_restored'] and not calibration['source_pixels_recolored']
   assert calibration['method']=='original_native_Nova_passes_clear_only_camera_cullingMask_zero'
  bg=tuple(calibration['rgb'])
  files=[C/'frames'/t['file'] for t in times];frames=[Image.open(f).convert('RGB') for f in files];first=np.asarray(frames[0]);boxes=[];areas=[];edge=magenta=motion=0
  for im in frames:
   a=np.asarray(im);mask=np.any(a!=bg,axis=2);ys,xs=np.where(mask);areas.append(int(len(xs)));boxes.append((int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1) if len(xs) else None)
   edge=max(edge,int(mask[0].sum()+mask[-1].sum()+mask[:,0].sum()+mask[:,-1].sum()));magenta=max(magenta,int(np.all(a==[255,0,255],axis=2).sum()));motion=max(motion,int(np.any(a!=first,axis=2).sum()))
  rare_rgb_diagnostic=sid=='16079' and os.environ.get('LW_RARE_RGB_DIAGNOSTIC')=='16079'
  assert edge==0 and (magenta==0 or rare_rgb_diagnostic and 0<magenta<=2) and motion>0,('Native pixels require source/visual review',edge,magenta,motion)
  w,h=frames[0].size;box=crop_box(boxes,w,h);cropped=[im.crop(box) for im in frames];dest=O/sid;dest.mkdir();holds=[t['duration_seconds'] for t in times]
  detail=relative(encode_original_gif(dest/'detail.gif',cropped,done['fps'],durations_seconds=holds))
  count=min(len(frames),done['fps']*6);start=max(range(len(frames)-count+1),key=lambda s:sum(areas[s:s+count]));cb=crop_box(boxes[start:start+count],w,h)
  cover=relative(encode_original_gif(dest/'cover.gif',[im.crop(cb) for im in frames[start:start+count]],done['fps'],3*2**20,holds[start:start+count]));assert cover['duration_ms']<=6000
  video=dest/'detail.mp4';subprocess.run([ffmpeg,'-hide_banner','-loglevel','error','-n','-framerate',str(done['fps']),'-i',str(C/'frames/frame_%06d.png'),'-frames:v',str(len(times)),'-c:v','libx264','-threads','2','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(video)],check=True,capture_output=True,encoding='utf-8',errors='replace')
  archive_path=dest/'native_frames.zip'
  with zipfile.ZipFile(archive_path,'w',compression=zipfile.ZIP_STORED) as archive:
   for f in files:archive.write(f,'frames/'+f.name)
   for name in ['probe.json','frames.jsonl','done.json','native_background_calibration.json']:
    if (C/name).exists():archive.write(C/name,name)
   archive.write(Path('requests')/(sid+'-cycle.json'),'capture_request.json')
  for name in ['probe.json','frames.jsonl','done.json','native_background_calibration.json']:
   if (C/name).exists():shutil.copyfile(C/name,dest/name)
  record={'id':sid,'game':'Last War','category':'A','name':run['name'],'key':metadata[sid]['key'],'configured_root':metadata[sid]['configured_root'],'source_root_sha256':run['source_root_sha256'],'source_root_path_id':run['source_root_path_id'],'original_source':metadata[sid]['original_source'],'cover':cover,'details':detail,'original_render_frames_mp4':{'path':video.relative_to(O).as_posix(),'sha256':sha(video),'bytes':video.stat().st_size},'original_frames':{'path':archive_path.relative_to(O).as_posix(),'sha256':sha(archive_path),'bytes':archive_path.stat().st_size},'source_counts':{k:probe[k] for k in ['particles','animators','directors','missingScripts','replayedLODObjects','novaCounters','novaCounterAssembly','novaCapturedFrames']},'timeline_source_duration_seconds':done['source_duration_seconds'],'native_frames':len(times),'native_fps':done['fps'],'native_background_RGB':list(bg),'background_calibration':calibration,'source_engine_clock_max_error_s':error,'original_simple_clock_validation':simple_clock,'crop_union_all_native_frames':box,'cover_crop_union_all_window_frames':cb,'max_foreground_edge_pixels':edge,'max_exact_magenta_pixels':magenta,'motion_changed_pixels':motion,'sparse_original_transition_frames':sum(x<=1000 for x in areas),'minimum_foreground_pixels':min(areas),'cover_excerpt_start_seconds':start/done['fps'],'cover_selection':'highest mean native foreground 6s candidate; actual visual review required','cover_label':'原速高光节选；完整原Timeline见详情' if done['source_duration_seconds']>6 else '原速完整Timeline区间','render_scope':'Original Nova assembly identity and original UV/apply Shader unchanged; original native Timeline/Animator/PS, neutral preview lighting; original full game environment not reproduced','camera':dict(batch['camera'],output_width=w,output_height=h,position=probe['cameraPosition']),'qualified':False,'self_visual_review':'pending','leader_verdict':'pending','ready_for_gallery':False,'source_job':os.environ.get('LW_SOURCE_JOB'),'game_client_recording':False,'website_modified':False}
  if dual:record.update(original_director_clock_validation=director_clock,render_scope='Original null root Director retained and original automatic child Timeline, original native Animator/PS; neutral preview lighting, no invented binding/playback, full game environment not reproduced')
  if magenta:record.update(pixel_diagnostic_only=True,self_visual_review='pending G5 rare original RGB pixel review; not qualified',gap='原生RGB255/0/255最大1像素旗标；原材质逐帧支持门禁通过，未抹像素；待leader判定，不计合格')
  record['maximum_foreground_native_frame_index']=int(np.argmax(areas))
  (dest/'record.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8');records.append(record)
  sd.text((8,row_index*260+3),sid+' | native 0 /25 /50 /75 /max foreground /last',fill='black')
  for col,i in enumerate([0,len(frames)//4,len(frames)//2,3*len(frames)//4,int(np.argmax(areas)),len(frames)-1]):thumb(source_sheet,frames[i],col*250,row_index*260+20,250,235)
  cd.text((8,row_index*280+3),sid+' | decoded cover '+str(round(start/done['fps'],3))+'s',fill='black')
  with Image.open(dest/'cover.gif') as decoded:
   decoded_frames=[];pos=0
   for fr in ImageSequence.Iterator(decoded):decoded_frames.append((pos,fr.convert('RGB').copy()));pos+=fr.info.get('duration',0)
   for col,t in enumerate([0,pos/3,2*pos/3,max(0,pos-10)]):thumb(cover_sheet,max((x for x in decoded_frames if x[0]<=t),key=lambda x:x[0])[1],col*300,row_index*280+20,300,255)
  print(json.dumps({'id':sid,'cover_bytes':cover['bytes'],'cover_ms':cover['duration_ms'],'native_frames':len(times),'qualified':False}),flush=True)
 except Exception as exc:blocked.append({'id':sid,'error':repr(exc)});print(json.dumps({'id':sid,'blocked':repr(exc)}),flush=True)
source_sheet.save(O/'native_contact.png');cover_sheet.save(O/'cover_decoded_contact.png');shutil.copyfile(N/'receipt.json',O/'device_receipt.json')
(O/'manifest.json').write_text(json.dumps({'records':records,'blocked':blocked,'candidate_count':len(records),'qualified_count':0,'ready_for_gallery':False,'source_job':os.environ.get('LW_SOURCE_JOB'),'source_contact':'native_contact.png','decoded_cover_contact':'cover_decoded_contact.png'},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'candidates':len(records),'blocked':len(blocked),'qualified':0}),flush=True)
