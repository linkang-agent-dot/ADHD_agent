"""Normalize whole clips with one fixed affine transform; quantify seams/framing and emit review evidence."""
import cv2,numpy as np,json,subprocess,hashlib
from pathlib import Path
from skimage.metrics import structural_similarity
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
R=Path(__file__).parent;S=Path(r'C:\Users\linkang\.agents\skills\x3-media');PAY=R/'payload/client/Assets/Res/Video/HeroClubVideo';PAY.mkdir(parents=True,exist_ok=True);QA=R/'batch_qa';QA.mkdir(exist_ok=True)
FONT=ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf',16)
def clean_bounds(a):
 n,lab,stats,_=cv2.connectedComponentsWithStats((a>32).astype(np.uint8),8);keep=[i for i in range(1,n) if stats[i,cv2.CC_STAT_AREA]>=25];m=np.isin(lab,keep);ys,xs=np.where(m);return [int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
def probe(p):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
def encode(p):return subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1620x1080','-r','24','-i','-','-vf','fps=30','-an','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(p)],stdin=subprocess.PIPE)
def rgb_at(p,k):
 c=cv2.VideoCapture(str(p));c.set(cv2.CAP_PROP_POS_FRAMES,k);ok,f=c.read();c.release();assert ok;return cv2.cvtColor(f,cv2.COLOR_BGR2RGB)
def production(rec):
 sid=rec['skin'];act=rec['action'];native=Path(rec['native_path']);hero='1036' if sid=='103603' else '1017';out=PAY/f'RoleF{hero}_{sid}_{act}_sbs.mp4';qadir=QA/sid/act;qadir.mkdir(parents=True,exist_ok=True)
 cap=cv2.VideoCapture(str(native));fps=cap.get(cv2.CAP_PROP_FPS);assert abs(fps-24)<.1;ok,bgr=cap.read();assert ok;f=cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB);nw=f.shape[1]//2;firstA=cv2.resize(f[:,nw:,0],(810,1080),interpolation=cv2.INTER_LANCZOS4);box=clean_bounds(firstA);height=box[3]-box[1]+1;scale=951/height;M=np.array([[scale,0,405*(1-scale)],[0,scale,1004-scale*box[3]]],np.float32)
 # Track physical shoe texture, not a compression-sensitive lowest alpha pixel.
 cap.set(cv2.CAP_PROP_POS_FRAMES,0);feet_before=[];phase_track=[];ref=None;window=cv2.createHanningWindow((200,105),cv2.CV_32F)
 while True:
  ok,bgr=cap.read()
  if not ok:break
  nw=bgr.shape[1]//2;aa=cv2.resize(bgr[:,nw:,2],(810,1080),interpolation=cv2.INTER_LANCZOS4);aa=cv2.warpAffine(aa,M,(810,1080),flags=cv2.INTER_LANCZOS4,borderValue=0);feet_before.append(clean_bounds(aa)[3]);cc=cv2.resize(bgr[:,:nw],(810,1080),interpolation=cv2.INTER_LANCZOS4);cc=cv2.warpAffine(cc,M,(810,1080),flags=cv2.INTER_LANCZOS4);g=cv2.cvtColor(cc,cv2.COLOR_BGR2GRAY)[915:1020,305:505].astype(np.float32)
  if ref is None:ref=g.copy()
  (dx,dy),response=cv2.phaseCorrelate(ref.copy(),g.copy(),window);phase_track.append([float(dx),float(dy),float(response)])
 assert all(abs(q[0])<15 and abs(q[1])<15 for q in phase_track)
 active=max(abs(q[0]) for q in phase_track)>1.5 or max(abs(q[1]) for q in phase_track)>1.5
 correction=[-round(float(np.median([q[1] for q in phase_track[max(0,k-2):min(len(phase_track),k+3)]]))) for k in range(len(phase_track))] if active else [0]*len(phase_track)
 correction_x=[-round(float(np.median([q[0] for q in phase_track[max(0,k-2):min(len(phase_track),k+3)]]))) for k in range(len(phase_track))] if active else [0]*len(phase_track)
 correction[0]=correction[-1]=0;correction_x[0]=correction_x[-1]=0
 cap.set(cv2.CAP_PROP_POS_FRAMES,0);wr=encode(out);frames=0;stats=[]
 while True:
  ok,bgr=cap.read()
  if not ok:break
  rgb=cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB);nw=rgb.shape[1]//2;L=cv2.resize(rgb[:,:nw],(810,1080),interpolation=cv2.INTER_LANCZOS4);A=cv2.resize(rgb[:,nw:,0],(810,1080),interpolation=cv2.INTER_LANCZOS4);L=cv2.warpAffine(L,M,(810,1080),flags=cv2.INTER_LANCZOS4,borderValue=(0,0,0));A=cv2.warpAffine(A,M,(810,1080),flags=cv2.INTER_LANCZOS4,borderValue=0);dy=correction[frames];dx=correction_x[frames];L0=L.copy();A0=A.copy();L=np.zeros_like(L0);A=np.zeros_like(A0);lo=max(0,dy);hi=min(1080,1080+dy);xl=max(0,dx);xh=min(810,810+dx);L[lo:hi,xl:xh]=L0[lo-dy:hi-dy,xl-dx:xh-dx];A[lo:hi,xl:xh]=A0[lo-dy:hi-dy,xl-dx:xh-dx];assert np.count_nonzero(A>32)==np.count_nonzero(A0>32);outf=np.concatenate([L,np.repeat(A[:,:,None],3,axis=2)],axis=1);wr.stdin.write(outf.tobytes());b=clean_bounds(A);stats.append({'frame':frames,'t':round(frames/24,4),'bounds':b,'height':b[3]-b[1]+1,'foot_y':b[3]});frames+=1
 cap.release();wr.stdin.close();assert wr.wait()==0
 input_frames=frames;frames=0;stats=[];cap=cv2.VideoCapture(str(out))
 while True:
  ok,bgr=cap.read()
  if not ok:break
  rgb=cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB);b=clean_bounds(rgb[:,810:,0]);stats.append({'frame':frames,'t':round(frames/30,4),'bounds':b,'height':b[3]-b[1]+1,'foot_y':b[3]});frames+=1
 cap.release()
 p=probe(out);assert p['streams'][0]['width']==1620 and p['streams'][0]['height']==1080;assert not any(x['codec_type']=='audio' for x in p['streams']);dec=subprocess.run(['ffmpeg','-v','error','-i',str(out),'-f','null','-'],capture_output=True);assert dec.returncode==0 and not dec.stderr
 first=rgb_at(out,0);last=rgb_at(out,frames-1);L0=first[:,:810];L1=last[:,:810];A0=first[:,810:,0];A1=last[:,810:,0];u=(np.maximum(A0,A1)>32);ys,xs=np.where(u);roi=(slice(ys.min(),ys.max()+1),slice(xs.min(),xs.max()+1));g0=cv2.cvtColor(L0,cv2.COLOR_RGB2GRAY);g1=cv2.cvtColor(L1,cv2.COLOR_RGB2GRAY);ssim=float(structural_similarity(g0[roi],g1[roi],data_range=255));mae=float(np.abs(L0.astype(float)-L1.astype(float))[u].mean());alpha_mae=float(np.abs(A0.astype(float)-A1.astype(float)).mean());peakfoot=max(x['foot_y'] for x in stats)-min(x['foot_y'] for x in stats)
 contact=Image.new('RGB',(990,486),'#e9e3d6');d=ImageDraw.Draw(contact);d.text((5,4),f'{sid} {act} / first-middle-last',font=FONT,fill='#222')
 for n,k in enumerate([0,frames//2,frames-1]):
  im=rgb_at(out,k);L=im[:,:810].astype(float);a=im[:,810:,0].astype(float)/255;comp=np.clip(L*a[:,:,None]+np.array([185,154,120])*(1-a[:,:,None]),0,255).astype(np.uint8);Image.fromarray(comp).save(qadir/f'frame_{k:03d}.png');thumb=Image.fromarray(comp).resize((330,440),Image.Resampling.LANCZOS);contact.paste(thumb,(n*330,46));d.text((n*330+5,25),f'{k/30:.2f}s',font=FONT,fill='#222')
 contact.save(qadir/'first_middle_last.jpg',quality=92)
 diff=np.clip(np.abs(L0.astype(float)-L1.astype(float))*4,0,255).astype(np.uint8);Image.fromarray(diff).save(qadir/'first_last_difference_x4.png');Image.fromarray(first).save(qadir/'first_sbs.png');Image.fromarray(last).save(qadir/'last_sbs.png')
 result={**rec,'path':str(out),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'frames':frames,'duration':p['format']['duration'],'spec':'1620x1080 h264 yuv420p 30fps no audio','packing_fps':30,'source_input_frames':input_frames,'decode':'passed','source_first_bbox':box,'fixed_affine':M.tolist(),'feet_stabilization_version':2,'source_foot_range_after_constant_fit':[min(feet_before),max(feet_before)],'vertical_correction_pixels':correction,'horizontal_correction_pixels':correction_x,'source_shoe_phase_track':phase_track,'max_vertical_correction_pixels':max(abs(y) for y in correction),'stabilization_note':'rigid integer translation only, RGB+alpha together, 5-frame median RGB shoe-registration track, endpoints unchanged; no figure scaling or silhouette crop','target_reference':{'height':951,'foot_y':1004},'first_frame':stats[0],'height_range':[min(x['height'] for x in stats),max(x['height'] for x in stats)],'foot_y_range':[min(x['foot_y'] for x in stats),max(x['foot_y'] for x in stats)],'foot_jitter_pixels':peakfoot,'seam':{'foreground_roi_ssim':ssim,'foreground_union_rgb_mae_0_255':mae,'full_alpha_mae_0_255':alpha_mae},'contact_sheet':str(qadir/'first_middle_last.jpg'),'framing_frames':stats,'visual_verdict':'pending_main_review'}
 (qadir/'metrics.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');return result
if __name__=='__main__':
 plan=json.loads((R/'batch_plan.json').read_text(encoding='utf-8'));manifest_path=R/'production_manifest.json';done=json.loads(manifest_path.read_text(encoding='utf-8')) if manifest_path.exists() else [];sources=[{'skin':'103603','action':'idle','revision':'approved_sample','native_path':str(R/'review/RoleF1036_103603_idle_sbs_SAMPLE.mp4')}]
 for x in plan['processing_tasks']:
  if x['stage']!='sbs':continue
  t=json.loads((S/'state/tasks'/(x['task_id']+'.json')).read_text(encoding='utf-8'))
  if t['status']=='success':sources.append({**x,'native_path':t['result']['saved_to'][0]})
 for x in sources:
  if any(a['skin']==x['skin'] and a['action']==x['action'] and a['revision']==x['revision'] for a in done):continue
  r=production(x);done.append(r);manifest_path.write_text(json.dumps(done,ensure_ascii=False,indent=2),encoding='utf-8');print(x['skin'],x['action'],r['seam'],r['foot_y_range'],flush=True)
