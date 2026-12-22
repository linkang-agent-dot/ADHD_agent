"""Native LW original timing, same-frame comparisons, unmodified RGB media candidates."""
import sys,subprocess,json,hashlib,zipfile,math,io,shutil
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8');deps=Path('_deps');deps.mkdir(exist_ok=True)
for wheel in Path('wheels').glob('*.whl'):
 with zipfile.ZipFile(wheel) as z:
  assert all(not Path(n).is_absolute() and '..' not in Path(n).parts for n in z.namelist());z.extractall(deps)
sys.path.insert(0,str(deps.resolve()))
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageSequence
from lw_codec import encode_timeline_gif
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=read(Path('metadata.json'));sid=m['id'];old=m['old'];N=Path('native/out');receipt=read(N/'receipt.json');assert receipt['uninstall']=='Success' and receipt['viewer_present_after'] is False and not receipt['game_client_installed'];rr=next(r for r in receipt['runs'] if r['id']==sid);assert rr['captured']
native=N/sid/'cycle';probe=read(native/'probe.json');done=read(native/'done.json');request=read(Path('capture_request.json'));times=[json.loads(x) for x in (native/'frames.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()];old_times=[json.loads(x) for x in Path('old_frames.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
assert done.get('capture_complete') and not done.get('failed') and probe['sourceCountsMatch'] and probe['fixedComparisonCameraUsed'] and probe['nativeVisibleLights']>=1 and 'LightData|OcclusionProbe' in probe['perObjectLightFlags']
expected_missing=m.get('expected_missing_scripts',request.get('expectedManualLODCount'));assert expected_missing is not None
assert probe['missingScripts']==expected_missing and len(times)==len(old_times)==m['frame_count']==done['frames']
assert abs(done['source_duration_seconds']-m['duration'])<1e-7
assert max(abs(probe['cameraPosition'][k]-old['camera']['position'][k]) for k in ('x','y','z'))<1e-5
assert request['comparisonCameraEuler']==dict(zip(['x','y','z'],old['camera']['euler']))
assert request['comparisonCameraFOV']==old['camera'].get('FOV',old['camera'].get('field_of_view',10))
simple_pairs=0
for a,b in zip(times,old_times):
 for k in ['file','time_seconds','duration_seconds']:assert a[k]==b[k],(sid,k,a[k],b[k])
 if b.get('simpleStates'):
  assert len(a.get('simpleStates',[]))==len(b['simpleStates'])
  for new_state,old_state in zip(a['simpleStates'],b['simpleStates']):
   for k in ['path','clip','wrapMode','playing','loop']:assert new_state[k]==old_state[k],(sid,k,new_state,old_state)
   for k in ['time','length','speed']:assert abs(new_state[k]-old_state[k])<.02,(sid,k,new_state,old_state)
   simple_pairs+=1
clock=max(abs(x['actual_engine_time']-x['time_seconds']) for x in times);assert clock<.015
files=[native/'frames'/x['file'] for x in times];frames=[Image.open(p).convert('RGB') for p in files];durations=[x['duration_seconds'] for x in times];bg=np.asarray(frames[0])[0,0];edge=magenta=motion=0;boxes=[];first=np.asarray(frames[0]);unmatched_magenta=0;boundary=None
if Path('source_pixel_boundary.json').is_file():
 boundary=read(Path('source_pixel_boundary.json'));source_review=read(Path('source_pixel_review.json'));assert sha(Path('source_pixel_review.json'))==boundary['source_visual_review_sha256'] and source_review['id']==sid and source_review['source_job']==boundary['source_job']
 assert source_review['qualified'] and source_review['source_pixels_changed'] is False and source_review['native_material_gate_completed_whole_interval'] is True
 assert boundary['old_archive_sha256']==old['original_frames']['sha256'] and boundary['source_job']==old['original_frames']['recovered_from_original_job'] and len(boundary['per_frame_coordinates'])==len(frames) and 0<boundary['max_old_exact_magenta_pixels']<=2
for frame_index,im in enumerate(frames):
 a=np.asarray(im);fg=np.any(a!=bg,axis=2);y,x=np.where(fg);assert len(x)>0
 boxes.append((int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)));edge=max(edge,int(fg[0].sum()+fg[-1].sum()+fg[:,0].sum()+fg[:,-1].sum()));magenta=max(magenta,int(np.all(a==[255,0,255],axis=2).sum()));motion=max(motion,int(np.any(a!=first,axis=2).sum()))
 yy,xx=np.where(np.all(a==[255,0,255],axis=2));coordinates=set(zip(xx.tolist(),yy.tolist()));allowed={tuple(p) for p in boundary['per_frame_coordinates'][frame_index]} if boundary else set();unmatched_magenta=max(unmatched_magenta,len(coordinates-allowed))
assert edge==unmatched_magenta==0 and motion>0,(sid,edge,magenta,unmatched_magenta,motion)
out=Path('out');out.mkdir(exist_ok=True);dest=out/sid;dest.mkdir();font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',22);small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
W,H=frames[0].size;assert all(f.size==(W,H) for f in frames);layout={'width_per_side':W,'height_per_side':H,'top':50,'row_stride':H+40}
sheet=Image.new('RGB',(2*W,3*(H+40)+50),'#25282e');draw=ImageDraw.Draw(sheet);draw.text((12,10),sid+' '+m['name']+' 旧 / V28（同机位同原帧）',font=font,fill='white');stats=[]
def metric(im):
 a=np.asarray(im);h,w=a.shape[:2];part=a[int(h*.2):int(h*.85),int(w*.2):int(w*.8)];p=part[np.max(np.abs(part.astype(int)-bg.astype(int)),axis=2)>12];lum=p@np.array([.2126,.7152,.0722]);return {'mean_luma':float(lum.mean()),'white_clip_fraction_all_RGB_ge250':float((p.min(axis=1)>=250).mean())}
for j,i in enumerate(m['selected_frames']):
 old_im=Image.open(Path('old_reference')/files[i].name).convert('RGB');assert old_im.size==frames[i].size==(W,H);y=50+j*(H+40);sheet.paste(old_im,(0,y));sheet.paste(frames[i],(W,y));draw.text((12,y+H+2),f'old frame {i}, {times[i]["time_seconds"]:.3f}s',font=small,fill='white');draw.text((W+12,y+H+2),'V28 native white light / no tint',font=small,fill='white');stats.append({'frame':i,'old':metric(old_im),'new':metric(frames[i])})
comparison=dest/'old_new.png';sheet.save(comparison)
def cropbox(indices):
 b=[boxes[i] for i in indices];return (max(0,min(x[0] for x in b)-24),max(0,min(x[1] for x in b)-24),min(W,max(x[2] for x in b)+24),min(H,max(x[3] for x in b)+24))
start=m['cover_start'];indices=[i for i,t in enumerate(times) if start-1e-7<=t['time_seconds']<start+6-1e-7];assert len(indices)==72 and abs(sum(durations[i] for i in indices)-6)<1e-6
cb=cropbox(indices);cover=encode_timeline_gif(dest/'cover.gif',[frames[i].crop(cb) for i in indices],[durations[i] for i in indices],done['fps'],3*2**20);assert cover['duration_ms']==6000
db=cropbox(range(len(frames)));detail=encode_timeline_gif(dest/'detail.gif',[f.crop(db) for f in frames],durations,done['fps'])
video=dest/'detail.mp4';subprocess.run([str(Path('tools/ffmpeg.exe').resolve()),'-hide_banner','-loglevel','error','-n','-framerate',str(done['fps']),'-i',str(native/'frames/frame_%06d.png'),'-frames:v',str(len(frames)),'-c:v','libx264','-threads','2','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(video)],check=True,capture_output=True,encoding='utf-8',errors='replace')
archive=dest/'native_frames.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED) as z:
 for p in files:z.write(p,'frames/'+p.name)
 for name in ['probe.json','done.json','frames.jsonl']:z.write(native/name,name)
 z.write(Path('capture_request.json'),'capture_request.json')
for name in ['probe.json','done.json','frames.jsonl']:shutil.copyfile(native/name,dest/name)
shutil.copyfile(N/'receipt.json',out/'device_receipt.json')
decoded=Image.new('RGB',(1280,340),'#25282e');dd=ImageDraw.Draw(decoded);dd.text((10,5),sid+' GIF实际解码 0 / 1.5 / 3 / 4.5s',font=font,fill='white')
with Image.open(dest/'cover.gif') as im:
 timed=[];t=0
 for frame in ImageSequence.Iterator(im):timed.append((t,frame.convert('RGB').copy()));t+=frame.info['duration']
 assert t==6000
 for c,at in enumerate([0,1500,3000,4500]):
  f=next(f for st,f in reversed(timed) if st<=at);f.thumbnail((310,290));decoded.paste(f,(c*320+(320-f.width)//2,42+(290-f.height)//2))
decoded.save(dest/'cover_decoded.png')
def file(p):return {'path':p.relative_to(out).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size}
for info in [cover,detail]:info['path']=Path(info['path']).relative_to(out).as_posix()
record={'id':sid,'name':m['name'],'game':'Last War','key':old['key'],'cover':cover,'detail':detail,'mp4':file(video),'original_frames':file(archive),'comparison':file(comparison),'cover_decoded':file(dest/'cover_decoded.png'),'old_cover':old['cover'],'old_original_frames':old['original_frames'],'old_approved_manifest':m['old_manifest'],'source_job':m['source_job'],'source_apk_sha256':m['apk_sha256'],'source_bundles_match_old_native_SHA':True,'source_shader_material_texture_changes':False,'same_frame_timing_pairs':len(times),'camera':old['camera'],'frames':len(frames),'fps':done['fps'],'source_duration_seconds':done['source_duration_seconds'],'native_clock_error_max_seconds':clock,'per_object_flags':probe['perObjectLightFlags'],'native_visible_lights':probe['nativeVisibleLights'],'max_foreground_edge_pixels':edge,'max_error_magenta_pixels':magenta,'photometry_proxy':stats,'cover_excerpt_start_seconds':start,'cover_crop_all_window_frames':cb,'full_crop_all_frames':db,'new_A_B_C':[0,0,0],'qualified':False,'self_visual_review':'pending','leader_verdict':'pending','ready_for_gallery':False,'delivery_type':'same-ID media replacement candidate, old media retained','lighting_method_approved':True}
record.update(native_frame_size=[W,H],comparison_layout=layout,original_simple_state_pairs_checked=simple_pairs,expected_missing_scripts_from_accepted_probe=expected_missing)
if boundary:record.update(max_exact_magenta_pixels_preserved=magenta,max_error_magenta_pixels=unmatched_magenta,max_unmatched_exact_magenta_pixels=unmatched_magenta,source_pixel_boundary=boundary,source_pixel_review=source_review)
(out/'manifest.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8');print('ENCODED',sid,len(times),cover['bytes'],flush=True)
