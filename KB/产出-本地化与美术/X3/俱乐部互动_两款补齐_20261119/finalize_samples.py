import json,subprocess,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
R=Path(__file__).parent;S=Path(r'C:\Users\linkang\.agents\skills\x3-media\state\tasks');O=R/'review';O.mkdir(exist_ok=True)
def probe(p):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
def frame(p,w,h,rgba=False,t=0):
 args=['ffmpeg','-v','error','-ss',str(t)]
 if rgba:args+=['-c:v','libvpx-vp9']
 args+=['-i',str(p),'-frames:v','1','-vf',f'scale={w}:{h}:flags=lanczos','-f','rawvideo','-pix_fmt','rgba' if rgba else 'rgb24','-']
 return np.frombuffer(subprocess.check_output(args),np.uint8).reshape(h,w,4 if rgba else 3)
report=[]
for rec in json.loads((R/'sbs_tasks.json').read_text(encoding='utf-8')):
 j=json.loads((S/(rec['task_id']+'.json')).read_text(encoding='utf-8'));sid=rec['skin']
 if j['status']!='success':print(sid,j['status']);continue
 native=Path(j['result']['saved_to'][0]);p=probe(native);sv=next(x for x in p['streams'] if x['codec_type']=='video');assert sv['width']>sv['height']
 # Normalize only this sample, never source/client paths.
 out=O/f'RoleF{1036 if sid=="103603" else 1017}_{sid}_idle_sbs_SAMPLE.mp4'
 subprocess.run(['ffmpeg','-y','-v','error','-i',str(native),'-vf','scale=1620:1080:flags=lanczos,fps=24','-an','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],check=True)
 alpha_source=R/'samples'/sid/f'{sid}_idle_alpha.webm';fg=frame(alpha_source,810,1080,True).astype(float);sample=frame(out,1620,1080).astype(float);a=fg[:,:,3]/255;edge=(a>.15)&(a<.85);straight=float(np.abs(sample[:,:810]-fg[:,:,:3])[edge].mean());premul=float(np.abs(sample[:,:810]-fg[:,:,:3]*a[:,:,None])[edge].mean());mode='straight' if straight<premul else 'premultiplied'
 # The existing GRFal alpha exporter can vary: do not blindly unpremultiply an already-straight output.
 if mode=='premultiplied':
  straightout=O/(out.stem+'_straight.mp4');subprocess.run(['python',r'C:\ADHD_agent\KB\方法论\tools\x3_sbs_finalize.py',str(out),str(straightout),'810','1080','24','black'],check=True);out=straightout
 q=probe(out);vid=[x for x in q['streams'] if x['codec_type']=='video'];assert len(vid)==1 and not any(x['codec_type']=='audio' for x in q['streams']);assert (vid[0]['width'],vid[0]['height'],vid[0]['pix_fmt'],vid[0]['r_frame_rate'])==(1620,1080,'yuv420p','24/1')
 decode=subprocess.run(['ffmpeg','-v','error','-i',str(out),'-f','null','-'],capture_output=True);assert decode.returncode==0 and not decode.stderr
 times=[0,1.25,2.5,3.75,4.9];stats=[]
 for t in times:
  im=frame(out,1620,1080,t=t);left=im[:,:810].astype(float);mask=im[:,810:,0].astype(float)/255;occupied=mask>.1;source_alpha=frame(alpha_source,810,1080,True,t=t)[:,:,3].astype(float)/255;alpha_diff=float(np.abs(mask-source_alpha).mean());assert alpha_diff<.025
  stats.append({'t':t,'alpha_source_mean_absolute_difference':alpha_diff,'alpha_min':float(mask.min()),'alpha_max':float(mask.max()),'transparent_fraction':float((mask<.04).mean()),'solid_fraction':float((mask>.96).mean()),'alpha_bbox':[int(np.where(occupied)[1].min()),int(np.where(occupied)[0].min()),int(np.where(occupied)[1].max()),int(np.where(occupied)[0].max())]})
  Image.fromarray(im).save(O/f'{sid}_sbs_{t:.2f}.png')
  for color,name in [([0,0,0],'black'),([255,255,255],'white'),([185,154,120],'warm')]:
   comp=np.clip(left*mask[:,:,None]+np.array(color)*(1-mask[:,:,None]),0,255).astype(np.uint8);Image.fromarray(comp).save(O/f'{sid}_{name}_{t:.2f}.png')
 assert all(x['alpha_min']<.01 and x['alpha_max']>.99 and .2<x['transparent_fraction']<.95 for x in stats)
 report.append({'skin':sid,'sample_only':True,'source_native':str(native),'path':str(out),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'size':out.stat().st_size,'spec':{'width':1620,'height':1080,'fps':24,'audio':False,'duration':q['format']['duration']},'decode':'passed','alpha_mode_detected':mode,'straight_edge_mae':straight,'premultiplied_edge_mae':premul,'frames':stats,'leader_approval':'pending','client_changed':False})
(R/'sample_validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False)[:1500])

