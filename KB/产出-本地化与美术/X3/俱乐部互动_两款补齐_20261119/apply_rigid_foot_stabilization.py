from pathlib import Path
import json,shutil
R=Path(__file__).parent;p=R/'normalize_batch.py';t=p.read_text(encoding='utf-8')
needle=' cap.set(cv2.CAP_PROP_POS_FRAMES,0);wr=encode(out);frames=0;stats=[]\n'
assert t.count(needle)==1
pre=''' # Measure rigid vertical drift from the native alpha after constant size calibration.
 cap.set(cv2.CAP_PROP_POS_FRAMES,0);feet_before=[]
 while True:
  ok,bgr=cap.read()
  if not ok:break
  nw=bgr.shape[1]//2;aa=cv2.resize(bgr[:,nw:,2],(810,1080),interpolation=cv2.INTER_LANCZOS4);aa=cv2.warpAffine(aa,M,(810,1080),flags=cv2.INTER_LANCZOS4,borderValue=0);feet_before.append(clean_bounds(aa)[3])
 span=max(feet_before)-min(feet_before);smooth=[int(np.median(feet_before[max(0,k-2):min(len(feet_before),k+3)])) for k in range(len(feet_before))];correction=[1004-y for y in smooth] if span>2 else [0]*len(feet_before)
'''
t=t.replace(needle,pre+needle)
needle="A=cv2.warpAffine(A,M,(810,1080),flags=cv2.INTER_LANCZOS4,borderValue=0);outf="
rep="A=cv2.warpAffine(A,M,(810,1080),flags=cv2.INTER_LANCZOS4,borderValue=0);dy=correction[frames];L0=L.copy();A0=A.copy();L=np.zeros_like(L0);A=np.zeros_like(A0);lo=max(0,dy);hi=min(1080,1080+dy);L[lo:hi]=L0[lo-dy:hi-dy];A[lo:hi]=A0[lo-dy:hi-dy];assert np.count_nonzero(A>32)==np.count_nonzero(A0>32);outf="
assert t.count(needle)==1;t=t.replace(needle,rep)
t=t.replace("'fixed_affine':M.tolist(),", "'fixed_affine':M.tolist(),'feet_stabilization_version':1,'source_foot_range_after_constant_fit':[min(feet_before),max(feet_before)],'vertical_correction_pixels':correction,'max_vertical_correction_pixels':max(abs(y) for y in correction),'stabilization_note':'rigid integer translation only, RGB+alpha together, 5-frame median foot track; no figure scaling or silhouette crop',")
p.write_text(t,encoding='utf-8');mp=R/'production_manifest.json';old=json.loads(mp.read_text(encoding='utf-8'));affected=[x for x in old if x['foot_jitter_pixels']>2];archive=R/'history_before_foot_stabilization';archive.mkdir(exist_ok=True)
for x in affected:
 dest=archive/Path(x['path']).name
 if not dest.exists():shutil.copy2(x['path'],dest)
 x['archive_video']=str(dest)
(R/'production_manifest_before_foot_stabilization.json').write_text(json.dumps(old,ensure_ascii=False,indent=2),encoding='utf-8');mp.write_text(json.dumps([x for x in old if x['foot_jitter_pixels']<=2],ensure_ascii=False,indent=2),encoding='utf-8');print('stabilizing drifting clips',[(x['skin'],x['action'],x['foot_y_range']) for x in affected])
