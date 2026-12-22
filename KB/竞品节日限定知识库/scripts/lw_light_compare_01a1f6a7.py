"""Create auditable old/new native comparisons; no exposure, tint, Shader or material editing."""
import hashlib,io,json,math,re,shutil,subprocess,sys,zipfile
from pathlib import Path
from datetime import datetime
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from lw_half_gif_codec_01a1f316_20261119 import encode_timeline_gif
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120');D=E/'三款对照';D.mkdir(exist_ok=True);read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();stage=read(E/'sample_stage.json');jobs=read(E/'jobs.json')['jobs'];font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',24);small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18);records=[]
def metrics(im):
    a=np.asarray(im);h,w=a.shape[:2];bg=a[0,0];fg=np.max(np.abs(a.astype(int)-bg),axis=2)>12;yy,xx=np.indices(fg.shape);mask=fg&(xx>=w*.2)&(xx<w*.8)&(yy>=h*.2)&(yy<h*.85);p=a[mask];lum=p@np.array([.2126,.7152,.0722]);v=p.max(axis=1).astype(float);mn=p.min(axis=1).astype(float)
    return {'mean_luma':round(float(lum.mean()),3),'mean_saturation':round(float(((v-mn)/np.maximum(v,1)).mean()),4),'white_clip_fraction_all_RGB_ge250':round(float((p.min(axis=1)>=250).mean()),5),'dark_fraction_luma_lt45':round(float((lum<45).mean()),5),'scope':'Central foreground proxy includes effects/shadow; visual/albedo review required.'}
for staged in stage['records']:
    sid=staged['id'];job=jobs[sid];assert job['released'] and job['matches'] and job['native_captured'];native=Path(job['result'])/'out'/sid/'cycle';probe=read(native/'probe.json');done=read(native/'done.json');request=read(Path(job['input'])/'requests'/(sid+'-cycle.json'));frames_meta=[json.loads(line) for line in (native/'frames.jsonl').read_text(encoding='utf-8').splitlines() if line.strip()]
    old=staged['old_record'];assert probe['sourceCountsMatch'] and probe['fixedComparisonCameraUsed'] and probe['nativeVisibleLights']>=1 and 'LightData|OcclusionProbe' in probe['perObjectLightFlags']
    assert max(abs(probe['cameraPosition'][axis]-old['camera']['position'][axis]) for axis in ('x','y','z'))<1e-5
    assert probe['missingScripts']==request['expectedManualLODCount'];assert done['frames']==len(frames_meta)==old['details']['original_source_frames'] if 'original_source_frames' in old['details'] else done['frames']==old['details']['frames']
    old_duration=old.get('timeline_source_duration_seconds') or old['cycle_basis']['captured_original_interval_seconds'];assert abs(done['source_duration_seconds']-old_duration)<1e-7
    clock=max(abs(r['actual_engine_time']-r['time_seconds']) for r in frames_meta);assert clock<.015
    target=D/sid;target.mkdir(exist_ok=True);files=[native/'frames'/r['file'] for r in frames_meta];images=[Image.open(p).convert('RGB') for p in files];durations=[r['duration_seconds'] for r in frames_meta];bg=np.asarray(images[0])[0,0];bbox=[images[0].width,images[0].height,0,0];edge_max=magenta_max=0
    for im in images:
        rgb=np.asarray(im);fg=np.any(rgb!=bg,axis=2);yy,xx=np.where(fg);edge_max=max(edge_max,int(fg[0].sum()+fg[-1].sum()+fg[:,0].sum()+fg[:,-1].sum()));magenta_max=max(magenta_max,int(np.all(rgb==[255,0,255],axis=2).sum()))
        if len(xx):bbox=[min(bbox[0],int(xx.min())),min(bbox[1],int(yy.min())),max(bbox[2],int(xx.max()+1)),max(bbox[3],int(yy.max()+1))]
    assert edge_max==0 and magenta_max==0,(sid,edge_max,magenta_max)
    archive=Path(old['original_frames']['path']);assert sha(archive)==old['original_frames']['sha256'];selected=[0,len(images)//2,len(images)-1];sheet=Image.new('RGB',(1536,3*826+72),(37,40,46));draw=ImageDraw.Draw(sheet);draw.text((20,12),sid+' '+staged['name']+'   旧版 / V28通用光照（同原周期、同机位）',font=font,fill='white');sample_stats=[]
    with zipfile.ZipFile(archive) as z:
        names={Path(n).name:n for n in z.namelist() if re.search(r'frame_\d+\.png$',n)};assert len(names)==len(images)
        for n,i in enumerate(selected):
            old_im=Image.open(io.BytesIO(z.read(names[files[i].name]))).convert('RGB');new_im=images[i];assert old_im.size==new_im.size==(768,768);y=72+n*826;sheet.paste(old_im,(0,y));sheet.paste(new_im,(768,y));draw.text((18,y+770),'旧原帧 '+str(i)+' / '+str(round(frames_meta[i]['time_seconds'],3))+'s',font=small,fill='white');draw.text((786,y+770),'新原帧 '+str(i)+' / native灯='+str(probe['nativeVisibleLights']),font=small,fill='white');sample_stats.append({'frame':i,'old':metrics(old_im),'new':metrics(new_im)})
    comparison=target/(sid+'_旧新并排.png');sheet.save(comparison)
    old_cover=Path(old['cover']['path']);assert sha(old_cover)==old['cover']['sha256']
    start=float(old.get('cover_excerpt_start_seconds',0));indices=[i for i,r in enumerate(frames_meta) if start-1e-7<=r['time_seconds']<start+6-1e-7];assert indices and len(indices)<=72
    cropped=[images[i].crop(tuple(bbox)) for i in indices];cover=target/(sid+'_V28高光6秒_候选.gif')
    if not cover.exists():cover_info=encode_timeline_gif(cover,cropped,[durations[i] for i in indices],done['fps'],3*2**20)
    else:
        from PIL import ImageSequence
        with Image.open(cover) as im:cover_info={'path':str(cover),'sha256':sha(cover),'bytes':cover.stat().st_size,'duration_ms':sum(f.info['duration'] for f in ImageSequence.Iterator(im)),'frames':im.n_frames,'speed':1.0}
    assert cover_info['bytes']<=3*2**20 and cover_info['duration_ms']<=6000
    video=target/(sid+'_V28完整原区间.mp4')
    if not video.exists():subprocess.run([shutil.which('ffmpeg'),'-hide_banner','-loglevel','error','-n','-framerate',str(done['fps']),'-i',str(native/'frames/frame_%06d.png'),'-frames:v',str(len(images)),'-c:v','libx264','-threads','2','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(video)],check=True,capture_output=True,encoding='utf-8',errors='replace')
    zipout=target/(sid+'_V28完整原PNG.zip')
    if not zipout.exists():
        with zipfile.ZipFile(zipout,'w',compression=zipfile.ZIP_STORED) as z:
            for p in files:z.write(p,'frames/'+p.name)
            for name in ['frames.jsonl','done.json','probe.json']:z.write(native/name,name)
    record={'id':sid,'name':staged['name'],'status':'await_leader_color_review','qualified':False,'ready_for_gallery':False,'new_A_B_C':[0,0,0],'source_job':job['job'],'source_input':job['input'],'same_old_camera_position':probe['cameraPosition'],'same_old_camera_euler':request['comparisonCameraEuler'],'same_old_FOV':request['comparisonCameraFOV'],'same_original_period_seconds':done['source_duration_seconds'],'native_frames':len(images),'native_fps':done['fps'],'clock_error_max':clock,'max_foreground_edge_pixels':edge_max,'exact_error_magenta_pixels':magenta_max,'missing_scripts':probe['missingScripts'],'original_manual_LOD_count':request['expectedManualLODCount'],'native_visible_lights':probe['nativeVisibleLights'],'per_object_flags':probe['perObjectLightFlags'],'source_bundles_match_old_native_SHA':True,'source_shader_material_texture_changes':False,'old_cover':old['cover'],'old_native_png':old['original_frames'],'comparison':{'path':str(comparison),'sha256':sha(comparison)},'new_cover':cover_info,'cover_excerpt_start_seconds':start,'details_mp4':{'path':str(video),'sha256':sha(video),'scope':'All original native frames at original fps; source interval duration and final partial hold in frames.jsonl.'},'details_png':{'path':str(zipout),'sha256':sha(zipout)},'sample_photometry':sample_stats,'notes':['Native white directional light and original URP per-object light flags only; no tint/exposure/albedo editing.','Old assets/media retained; ID unchanged; not an added appearance.','16216 is the flaming black baseball-character candidate; descriptive target identity pending user confirmation.'] if sid=='16216' else ['Old assets/media retained; ID unchanged; not an added appearance.']}
    (target/'manifest.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8');records.append(record);print('COMPARED',sid,[s['new']['mean_luma'] for s in sample_stats],flush=True)
manifest={'at':datetime.now().astimezone().isoformat(),'ids':[r['id'] for r in records],'records':records,'qualified_count':0,'ready_for_gallery':False,'leader_color_approval_before_bulk_required':True,'bulk_started':False,'old_media_modified':False,'website_modified':False,'new_A_B_C':[0,0,0]};(D/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8');print('DONE',str(D/'manifest.json'))
