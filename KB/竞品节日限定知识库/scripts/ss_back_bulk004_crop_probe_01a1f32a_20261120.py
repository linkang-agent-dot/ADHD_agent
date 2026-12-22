"""Inspect original PNG bounds/windows; no media acceptance and no source pixel modification."""
import json,hashlib,zipfile,io
from pathlib import Path
from PIL import Image,ImageChops
D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120');O=D/'bulk004接回_2003';rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();records={r['id']:r for r in rd(O/'当前媒体只读索引.json')['records']};rows=[];recover=D/'下载作业/20261120-120539-d3257d/out';receipt=rd(recover/'recovery_receipt.json');assert all(r['copied'] for r in receipt['records'])
for sid in ['29201189','29201190','29201472','29201475']:
 r=records[sid];p=recover/sid/'native_frames.zip' if sid in ['29201189','29201190'] else Path(r['original_frames']['path']);assert sha(p)==r['original_frames']['sha256'];bounds={tol:[] for tol in [0,1,2,4,8,16]};bg=tuple(r['native_background_RGB'])
 with zipfile.ZipFile(p) as z:
  names=sorted(n for n in z.namelist() if n.startswith('frames/frame_') and n.endswith('.png'));assert len(names)==r['frames']
  for n in names:
   im=Image.open(io.BytesIO(z.read(n))).convert('RGB');diff=ImageChops.difference(im,Image.new('RGB',im.size,bg));a,b,c=diff.split();mask=ImageChops.lighter(a,ImageChops.lighter(b,c))
   for tol in bounds:bounds[tol].append(mask.point([0 if i<=tol else 255 for i in range(256)]).getbbox())
  options=[]
  for tol,boxes in bounds.items():
   choices=[]
   for start in range(len(boxes)-71):
    part=boxes[start:start+72]
    if any(b is None for b in part):continue
    crop=[min(b[0] for b in part),min(b[1] for b in part),max(b[2] for b in part),max(b[3] for b in part)];side=max(crop[2]-crop[0],crop[3]-crop[1]);choices.append(dict(start=start,crop=crop,side=side))
   best=min(choices,key=lambda r:r['side']);best.update(framing_background_tolerance=tol,display_gain=max(r['cover_crop_union_all_window_frames'][2]-r['cover_crop_union_all_window_frames'][0],r['cover_crop_union_all_window_frames'][3]-r['cover_crop_union_all_window_frames'][1])/best['side']);options.append(best)
 rows.append(dict(id=sid,source_original_zip=str(p),source_original_zip_sha256=sha(p),frame_count=len(names),options=options))
p=O/'四根原PNG紧窗诊断.json';assert not p.exists();p.write_text(json.dumps(dict(records=rows,pixels_changed=False,media_produced=False,source_clock_or_speed_changed=False,scope='Tolerance0 retains every original nonbackground pixel. Other tolerances are diagnostic framing masks only, not pixel erasure; no delivery approval implied.'),ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(rows,ensure_ascii=False))
