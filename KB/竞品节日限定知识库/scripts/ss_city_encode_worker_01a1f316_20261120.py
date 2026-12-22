"""Encode SS native frames on a worker. Produce review candidates only, never auto-qualify."""
import sys,subprocess,os,json,hashlib,math,zipfile,shutil
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
deps=Path('_deps');deps.mkdir(exist_ok=True)
for wheel in Path('wheels').glob('*.whl'):
 with zipfile.ZipFile(wheel) as archive:
  for name in archive.namelist():assert not Path(name).is_absolute() and '..' not in Path(name).parts
  archive.extractall(deps)
sys.path.insert(0,str(deps.resolve()))
import numpy as np
from PIL import Image,ImageDraw,ImageSequence
from original_gif_codec import encode_original_gif
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
N=Path('native/out');out=Path('out');out.mkdir(exist_ok=True);receipt=read(N/'receipt.json');assert receipt['uninstall']=='Success' and not receipt['viewer_present_after'] and not receipt['game_client_installed']
meta=read(Path('metadata.json'));batch=read(Path('batch.json'));assert len(batch['runs'])==10
ffmpeg=str(Path('tools/ffmpeg.exe').resolve());assert Path(ffmpeg).is_file();records=[];blocked=[]
source_sheet=Image.new('RGB',(1250,10*225),'#f3f4f5');sd=ImageDraw.Draw(source_sheet);cover_sheet=Image.new('RGB',(1200,10*270),'#f3f4f5');cd=ImageDraw.Draw(cover_sheet)
def relative(info):
 info['path']=Path(info['path']).relative_to(out).as_posix();return info
def thumb(sheet,im,box):
 im=im.copy();im.thumbnail((box[2],box[3]),Image.Resampling.LANCZOS);sheet.paste(im,(box[0]+(box[2]-im.width)//2,box[1]+(box[3]-im.height)//2))
for row_index,run in enumerate(batch['runs']):
 sid=run['id'];rr=next(r for r in receipt['runs'] if r['id']==sid)
 if not rr['captured']:blocked.append(rr);continue
 folder=N/sid/'cycle';probe=read(folder/'probe.json');done=read(folder/'done.json');cfg=read(Path('requests')/(sid+'-cycle.json'));times=[json.loads(x) for x in (folder/'frames.jsonl').read_text(encoding='utf-8').splitlines()]
 try:
  assert done['done'] and not done['failed'] and not done['diagnosticOnly'];assert probe['phase']=='done' and probe['missingScripts']==0 and probe['graphics']=='OpenGLES3' and probe['colorSpace']=='Gamma'
  expected_frames=math.ceil(float(np.float32(cfg['seconds'])*np.float32(cfg['fps'])))
  assert len(times)==probe['frames']==expected_frames,('Native frame count differs from Unity float32 formula',len(times),probe['frames'],expected_frames,cfg['seconds'],cfg['fps']);assert probe['particles']==cfg['expectedParticles'] and probe['animators']==cfg['expectedAnimators'] and probe['sprites']==cfg['expectedSprites']
  error=max(abs(t['engineTime']-t['time']) for t in times);assert error<.015
  files=[folder/'frames'/t['file'] for t in times];frames=[Image.open(p).convert('RGB') for p in files];bg=frames[0].getpixel((0,0));boxes=[];areas=[];edge=magenta=motion=0
  first=np.asarray(frames[0]);animator_clocks=[]
  for i,im in enumerate(frames):
   a=np.asarray(im);assert im.getpixel((0,0))==bg and im.getpixel((im.width-1,im.height-1))==bg;mask=np.any(a!=bg,axis=2);ys,xs=np.where(mask);areas.append(int(len(xs)));assert len(xs)>0
   boxes.append((int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1));edge=max(edge,int(mask[0].sum()+mask[-1].sum()+mask[:,0].sum()+mask[:,-1].sum()));magenta=max(magenta,int(np.all(a==[255,0,255],axis=2).sum()));motion=max(motion,int(np.any(a!=first,axis=2).sum()))
  assert edge==0 and magenta==0 and motion>0,('Native pixel gate',edge,magenta,motion)
  for state in times[0]['animators']:
   values=[s['normalizedTime'] for t in times for s in t['animators'] if s['path']==state['path'] and s['state']==state['state']];delta=max(values)-min(values);animator_clocks.append({'path':state['path'],'controller':state['controller'],'length':state['length'],'enabled':state['enabled'],'normalized_time_span':delta})
   if state['enabled'] and state['speed']>0 and state['length']>0:assert delta>=min(1,(len(times)-2)/cfg['fps']/state['length'])-.02,('Original Animator clock incomplete',state['path'],delta)
  x0=min(b[0] for b in boxes);y0=min(b[1] for b in boxes);x1=max(b[2] for b in boxes);y1=max(b[3] for b in boxes);side=max(x1-x0,y1-y0)+48;w,h=frames[0].size
  if side<=min(w,h):left=max(0,min(w-side,int((x0+x1-side)/2)));top=max(0,min(h-side,int((y0+y1-side)/2)));crop=(left,top,left+side,top+side)
  else:crop=(max(0,x0-24),max(0,y0-24),min(w,x1+24),min(h,y1+24))
  cropped=[im.crop(crop) for im in frames];dest=out/sid;dest.mkdir();durations=[min(1/cfg['fps'],cfg['seconds']-i/cfg['fps']) for i in range(len(times))];assert min(durations)>0
  detail=relative(encode_original_gif(dest/'detail.gif',cropped,cfg['fps'],durations_seconds=durations))
  count=min(len(frames),cfg['fps']*6);choices=range(0,len(frames)-count+1);start=max(choices,key=lambda s:sum(areas[s:s+count]));window=boxes[start:start+count];cx0=min(b[0] for b in window);cy0=min(b[1] for b in window);cx1=max(b[2] for b in window);cy1=max(b[3] for b in window);cs=max(cx1-cx0,cy1-cy0)+48
  if cs<=min(w,h):cl=max(0,min(w-cs,int((cx0+cx1-cs)/2)));ct=max(0,min(h-cs,int((cy0+cy1-cs)/2)));cover_crop=(cl,ct,cl+cs,ct+cs)
  else:cover_crop=(max(0,cx0-24),max(0,cy0-24),min(w,cx1+24),min(h,cy1+24))
  cover_frames=[im.crop(cover_crop) for im in frames[start:start+count]];cover=relative(encode_original_gif(dest/'cover.gif',cover_frames,cfg['fps'],3*2**20,durations[start:start+count]));assert cover['duration_ms']<=6000
  video=dest/'detail.mp4';subprocess.run([ffmpeg,'-hide_banner','-loglevel','error','-n','-framerate',str(cfg['fps']),'-i',str(folder/'frames/frame_%06d.png'),'-frames:v',str(len(times)),'-c:v','libx264','-threads','2','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(video)],check=True,capture_output=True,encoding='utf-8',errors='replace')
  archive_path=dest/'native_frames.zip'
  with zipfile.ZipFile(archive_path,'w',compression=zipfile.ZIP_STORED) as archive:
   for f in files:archive.write(f,'frames/'+f.name)
   for name in ('frames.jsonl','done.json','probe.json'):archive.write(folder/name,name)
   archive.write(Path('requests')/(sid+'-cycle.json'),'capture_request.json')
  for filename in ('probe.json','frames.jsonl','done.json'):shutil.copyfile(folder/filename,dest/filename)
  d=meta[sid];record={'id':sid,'key':d['key'],'name':d['name'],'game':'SS','version':'1.27.200 /5155','category':'A主城','source_world_key':cfg['rootPath'],'cover':cover,'detail':detail,'mp4':{'path':video.relative_to(out).as_posix(),'sha256':sha(video),'bytes':video.stat().st_size,'source':'Native original resource frames, not a game-client screen recording'},'original_frames':{'path':archive_path.relative_to(out).as_posix(),'sha256':sha(archive_path),'bytes':archive_path.stat().st_size},'frames':len(times),'source_fps':cfg['fps'],'native_interval_seconds':cfg['seconds'],'capture_request_sha256':sha(Path('requests')/(sid+'-cycle.json')),'native_engine_time_max_error_s':error,'Animator_clocks':animator_clocks,'native_background_RGB':list(bg),'crop_union_all_native_frames':crop,'max_foreground_edge_pixels':edge,'max_exact_magenta_pixels':magenta,'max_motion_pixels':motion,'minimum_foreground_pixels':min(areas),'cover_start_native_frame':start,'cover_selection':'automatic highest mean original foreground candidate; requires visual selection/review','cover_label':'原速节选，完整原生记录见详情' if cfg['seconds']>6 else '原速完整区间','display_note':'原资源原生播放·中性正面正交预览；非原客户端全环境等价；不宣称全部随机粒子严格回相','configuration_evidence':d['configuration'],'qualified':False,'self_visual_review':'pending','leader_verdict':'pending','ready_for_gallery':False}
  record.update(cover_crop_union_all_window_frames=cover_crop,preview_camera_euler=probe.get('cameraEuler'),display_note='原资源原生播放·原Sprite平面朝向45/45正交预览；非已证原客户端机位/全环境等价；不宣称全部随机粒子严格回相')
  record.update(preview_camera_fit_mode='original_full_interval_rendered_pixels' if probe.get('pixelFit') else 'original_renderer_bounds',preview_camera_fit_evidence=probe.get('pixelFitEvidence',[]),original_native_probe_sha256=sha(folder/'probe.json'))
  (dest/'record.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8');records.append(record)
  sd.text((8,row_index*225+3),sid+' | native start /25% /50% /75% /end',fill='black')
  for col,i in enumerate((0,len(frames)//4,len(frames)//2,len(frames)*3//4,len(frames)-1)):thumb(source_sheet,frames[i],(col*250,row_index*225+20,250,200))
  cd.text((8,row_index*270+3),sid+' | cover '+str(round(start/cfg['fps'],3))+'s + '+str(cover['duration_ms']/1000)+'s',fill='black')
  with Image.open(dest/'cover.gif') as decoded:
   total=cover['duration_ms'];frames_with_times=[];pos=0
   for fr in ImageSequence.Iterator(decoded):frames_with_times.append((pos,fr.convert('RGB').copy()));pos+=fr.info.get('duration',0)
   for col,wanted in enumerate((0,total/3,total*2/3,max(0,total-10))):im=max((r for r in frames_with_times if r[0]<=wanted),key=lambda r:r[0])[1];thumb(cover_sheet,im,(col*300,row_index*270+20,300,240))
  print(json.dumps({'id':sid,'native_frames':len(frames),'cover_bytes':cover['bytes'],'detail_bytes':detail['bytes'],'cover_start_seconds':start/cfg['fps'],'qualified':False}),flush=True)
 except Exception as exc:blocked.append({'id':sid,'error':str(exc)});print(json.dumps({'id':sid,'blocked':str(exc)}),flush=True)
source_sheet.save(out/'native_contact.png');cover_sheet.save(out/'cover_decoded_contact.png');shutil.copyfile(N/'receipt.json',out/'device_receipt.json')
report={'records':records,'blocked':blocked,'candidate_count':len(records),'qualified_count':0,'ready_for_gallery':False,'device_receipt':'device_receipt.json','source_contact':'native_contact.png','decoded_cover_contact':'cover_decoded_contact.png','source_job':os.environ.get('SS_SOURCE_JOB'),'no_game_APK':True};(out/'manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'candidate_count':len(records),'blocked_count':len(blocked),'qualified_count':0}),flush=True)
