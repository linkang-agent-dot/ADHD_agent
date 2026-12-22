from pathlib import Path
import json,shutil
R=Path(__file__).parent;p=R/'normalize_batch.py';t=p.read_text(encoding='utf-8');a=t.index(' # Measure rigid vertical drift');b=t.index(' cap.set(cv2.CAP_PROP_POS_FRAMES,0);wr=encode',a)
pre=''' # Track physical shoe texture, not a compression-sensitive lowest alpha pixel.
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
'''
t=t[:a]+pre+t[b:];old="dy=correction[frames];L0=L.copy();A0=A.copy();L=np.zeros_like(L0);A=np.zeros_like(A0);lo=max(0,dy);hi=min(1080,1080+dy);L[lo:hi]=L0[lo-dy:hi-dy];A[lo:hi]=A0[lo-dy:hi-dy]";new="dy=correction[frames];dx=correction_x[frames];L0=L.copy();A0=A.copy();L=np.zeros_like(L0);A=np.zeros_like(A0);lo=max(0,dy);hi=min(1080,1080+dy);xl=max(0,dx);xh=min(810,810+dx);L[lo:hi,xl:xh]=L0[lo-dy:hi-dy,xl-dx:xh-dx];A[lo:hi,xl:xh]=A0[lo-dy:hi-dy,xl-dx:xh-dx]";assert old in t;t=t.replace(old,new).replace("'feet_stabilization_version':1","'feet_stabilization_version':2");t=t.replace("'vertical_correction_pixels':correction,","'vertical_correction_pixels':correction,'horizontal_correction_pixels':correction_x,'source_shoe_phase_track':phase_track,");t=t.replace('5-frame median foot track','5-frame median RGB shoe-registration track, endpoints unchanged');p.write_text(t,encoding='utf-8')
mp=R/'production_manifest.json';old=json.loads(mp.read_text(encoding='utf-8'));bad=[x for x in old if x.get('max_vertical_correction_pixels',0)>0];archive=R/'history_alpha_endpoint_stabilization';archive.mkdir(exist_ok=True)
for x in bad:
 dest=archive/Path(x['path']).name
 if not dest.exists():shutil.copy2(x['path'],dest)
 x['archive_video']=str(dest)
(R/'production_manifest_alpha_endpoint_history.json').write_text(json.dumps(old,ensure_ascii=False,indent=2),encoding='utf-8');mp.write_text(json.dumps([x for x in old if x not in bad],ensure_ascii=False,indent=2),encoding='utf-8');print('replace alpha endpoint stabilization',len(bad))
