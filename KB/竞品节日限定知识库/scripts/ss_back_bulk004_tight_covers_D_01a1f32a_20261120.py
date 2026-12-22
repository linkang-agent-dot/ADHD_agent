"""Derive original-speed covers from exact original PNGs; full details unchanged, no new capture."""
import json,hashlib,zipfile,io,math,shutil,importlib.util,copy
from pathlib import Path
from PIL import Image,ImageChops,ImageDraw,ImageFont,ImageSequence
D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120');E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');O=D/'bulk004接回_2003';rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert shutil.disk_usage('D:/').free>=5*2**30
out=O/'五款紧窗候选_2012';assert not out.exists();out.mkdir();codec=out/'original_gif_codec.py';shutil.copyfile(E/'导出输入/ss_back_encode_own_zero1363_palettefixed/original_gif_codec.py',codec);spec=importlib.util.spec_from_file_location('bulk004_private_original_gif_codec',codec);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
records={r['id']:r for r in rd(O/'当前媒体只读索引.json')['records']};diag={r['id']:r for r in rd(O/'四根原PNG紧窗诊断.json')['records']};src=Path('E:/CompetitorRender/SSCity_01a1f316_20261120/导出作业/20261120-033405-9eb80d/out');r=next(r for r in rd(src/'manifest.json')['records'] if r['id']=='29201052');r=copy.deepcopy(r)
for k in ['cover','detail','mp4','original_frames']:r[k]['path']=str(src/r[k]['path'])
r.update(source_native_job='20261120-032520-1b0026',source_encode_job='20261120-033405-9eb80d',source_native_input='E:/CompetitorRender/SSCity_01a1f316_20261120/原生输入/ss_backlog5_v8_1125',qualified=False,ready_for_gallery=False,leader_verdict='prior visual rejection body too small, new cover candidate pending review');records['29201052']=r
result=[]
for sid in ['29201189','29201190','29201472','29201475','29201052']:
 r=copy.deepcopy(records[sid]);source_zip=Path(diag[sid]['source_original_zip']) if sid in diag else Path(r['original_frames']['path']);assert sha(source_zip)==r['original_frames']['sha256'];bg=tuple(r['native_background_RGB'])
 with zipfile.ZipFile(source_zip) as z:
  names=sorted(n for n in z.namelist() if n.startswith('frames/frame_') and n.endswith('.png'));assert len(names)==r['frames'];times=[json.loads(t) for t in z.read('frames.jsonl').decode('utf-8-sig').splitlines()];assert len(times)==len(names);assert hashlib.sha256(z.read('probe.json')).hexdigest()==r['original_native_probe_sha256']
  if sid in diag:best=next(o for o in diag[sid]['options'] if o['framing_background_tolerance']==0)
  else:
   boxes=[]
   for n in names:
    im=Image.open(io.BytesIO(z.read(n))).convert('RGB');diff=ImageChops.difference(im,Image.new('RGB',im.size,bg));boxes.append(diff.getbbox())
   choices=[]
   for start in range(len(boxes)-71):
    part=boxes[start:start+72]
    if any(b is None for b in part):continue
    b=[min(b[0] for b in part),min(b[1] for b in part),max(b[2] for b in part),max(b[3] for b in part)];choices.append(dict(start=start,crop=b,side=max(b[2]-b[0],b[3]-b[1]),framing_background_tolerance=0))
   best=min(choices,key=lambda o:o['side']);best['display_gain']=(r['cover_crop_union_all_window_frames'][2]-r['cover_crop_union_all_window_frames'][0])/best['side']
  start=best['start'];bbox=best['crop'];side=math.ceil(best['side']*1.08);cx=(bbox[0]+bbox[2])/2;cy=(bbox[1]+bbox[3])/2;x=math.floor(cx-side/2);y=math.floor(cy-side/2);crop=(x,y,x+side,y+side);frames=[];durations=[]
  for idx in range(start,start+72):
   im=Image.open(io.BytesIO(z.read(names[idx]))).convert('RGB');allbox=ImageChops.difference(im,Image.new('RGB',im.size,bg)).getbbox();assert allbox and crop[0]<=allbox[0] and crop[1]<=allbox[1] and crop[2]>=allbox[2] and crop[3]>=allbox[3]
   frame=im.crop(crop).resize((384,384),Image.Resampling.LANCZOS);assert frame.getpixel((0,0))==frame.getpixel((383,383))==bg;frames.append(frame)
   nexttime=times[idx+1]['time'] if idx+1<len(times) else r['native_interval_seconds'];durations.append(nexttime-times[idx]['time'])
  target=out/sid;target.mkdir();cover=mod.encode_original_gif(target/'cover.gif',frames,r['source_fps'],max_bytes=3*2**20,durations_seconds=durations);assert cover['duration_ms']<=6000
 for k in ['detail','mp4']:assert Path(r[k]['path']).is_file() and sha(Path(r[k]['path']))==r[k]['sha256']
 oldcover=r['cover'];r.update(cover=cover,superseded_cover=oldcover,cover_start_native_frame=start,cover_note='原PNG紧窗原速节选，完整原区间见详情；未重新录制',cover_label='原速节选，完整原生区间见详情',cover_postprocess_evidence=dict(source_original_zip=str(source_zip),source_original_zip_sha256=sha(source_zip),source_original_zip_sha_matches_prior=True,source_native_frames=[start,start+71],source_start_seconds=times[start]['time'],crop_original_coordinates=list(crop),all_foreground_bbox_in_window=bbox,framing_background_tolerance=0,no_original_foreground_removed=True,no_pixel_erasure_or_recoloring=True,linear_gain_before_margin=best['display_gain'],full_details_unchanged=True,new_capture=False,codec_sha256=sha(codec)),qualified=False,self_visual_review='pending_actual_new_GIF_review',ready_for_gallery=False,leader_verdict='pending new-cover review; prior rejection not overwritten')
 r['original_frames']['path']=str(source_zip);r['combined_media_sha256']=hashlib.sha256(''.join(r[k]['sha256'] for k in ['cover','detail','mp4','original_frames']).encode()).hexdigest();(target/'record.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');result.append(r)
sheet=Image.new('RGB',(1000,235*len(result)),'#eeeeee');draw=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
for i,r in enumerate(result):
 draw.text((5,i*235+3),r['id']+' '+r['name']+' 原PNG紧窗·候选未审',font=font,fill='black')
 with Image.open(r['cover']['path']) as gif:
  for col,n in enumerate([0,gif.n_frames//3,2*gif.n_frames//3,gif.n_frames-1]):
   gif.seek(n);im=gif.convert('RGB');im.thumbnail((235,205));sheet.paste(im,(col*250+(250-im.width)//2,i*235+27))
sheet.save(out/'实际GIF接触表_五候选.png');(out/'manifest.json').write_text(json.dumps(dict(ids=[r['id'] for r in result],records=result,qualified_count=0,ready_for_gallery=False,new_A_B_C=[0,0,0],scope='Five cover candidates only; original full GIF/MP4/PNG SHA retained, no new capture, actual visual review and leader review pending.'),ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(dict(out=str(out),covers=[dict(id=r['id'],bytes=r['cover']['bytes'],duration_ms=r['cover']['duration_ms'],gain=r['cover_postprocess_evidence']['linear_gain_before_margin']) for r in result]),ensure_ascii=False))
