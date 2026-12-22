"""Try a six-second all-foreground window of immutable PNGs; no source pixels erased."""
import argparse,json,zipfile,io,math,shutil,hashlib,importlib.util,copy
from pathlib import Path
from PIL import Image,ImageChops,ImageDraw,ImageFont
ap=argparse.ArgumentParser();group=ap.add_mutually_exclusive_group(required=True);group.add_argument('--job');group.add_argument('--manifest',type=Path);ap.add_argument('--ids',nargs='+',required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120');assert a.out.resolve().is_relative_to(D.resolve()) and not a.out.exists();assert shutil.disk_usage('D:/').free>=5*2**30,'Leader14:25: D below5GiB; stop and report, E is read-only'
src=a.manifest.parent if a.manifest else D/'导出作业'/a.job/'out';rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();allrows={r['id']:r for r in rd(a.manifest or src/'manifest.json')['records']};assert set(a.ids)<=set(allrows)
a.out.mkdir(parents=True);codec=a.out/'original_gif_codec.py';shutil.copyfile(D/'导出输入/ss_back_encode_own_light3_r12_pc39/original_gif_codec.py',codec)
spec=importlib.util.spec_from_file_location('private_native_tight_codec',codec);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);records=[]
for sid in a.ids:
 r=copy.deepcopy(allrows[sid]);bg=tuple(r['native_background_RGB']);raw=src/r['original_frames']['path'];assert sha(raw)==r['original_frames']['sha256']
 with zipfile.ZipFile(raw) as z:
  names=sorted(n for n in z.namelist() if n.startswith('frames/frame_') and n.endswith('.png'));times=[json.loads(t) for t in z.read('frames.jsonl').decode('utf-8-sig').splitlines()];assert len(names)==len(times)==r['frames'];boxes=[]
  for n in names:
   im=Image.open(io.BytesIO(z.read(n))).convert('RGB');boxes.append(ImageChops.difference(im,Image.new('RGB',im.size,bg)).getbbox())
  candidates=[]
  for start in range(len(boxes)-71):
   part=boxes[start:start+72]
   if any(b is None for b in part):continue
   b=[min(b[0] for b in part),min(b[1] for b in part),max(b[2] for b in part),max(b[3] for b in part)];candidates.append((max(b[2]-b[0],b[3]-b[1]),start,b))
  side,start,bbox=min(candidates);size=math.ceil(side*1.08);cx=(bbox[0]+bbox[2])/2;cy=(bbox[1]+bbox[3])/2;x=math.floor(cx-size/2);y=math.floor(cy-size/2);crop=(x,y,x+size,y+size);frames=[];duration=[]
  for idx in range(start,start+72):
   b=boxes[idx];assert crop[0]<=b[0] and crop[1]<=b[1] and crop[2]>=b[2] and crop[3]>=b[3]
   im=Image.open(io.BytesIO(z.read(names[idx]))).convert('RGB');im=im.crop(crop).resize((384,384),Image.Resampling.LANCZOS);assert im.getpixel((0,0))==im.getpixel((383,383))==bg;frames.append(im)
   duration.append((times[idx+1]['time'] if idx+1<len(times) else r['native_interval_seconds'])-times[idx]['time'])
  dest=a.out/sid;dest.mkdir();new=mod.encode_original_gif(dest/'cover.gif',frames,r['source_fps'],max_bytes=3*2**20,durations_seconds=duration)
 for k in ['cover','detail','mp4','original_frames']:r[k]['path']=str(src/r[k]['path'])
 r.update(superseded_cover=r['cover'],cover=new,cover_postprocess_evidence=dict(source_original_zip=str(raw),source_original_zip_sha256=sha(raw),source_native_frames=[start,start+71],crop_original_coordinates=list(crop),all_foreground_bbox_in_window=bbox,framing_background_tolerance=0,no_original_foreground_removed=True,new_capture=False,full_details_unchanged=True),qualified=False,self_visual_review='pending',ready_for_gallery=False)
 records.append(r);print(json.dumps(dict(id=sid,start=start,bbox=bbox,source_side=side,cover_bytes=new['bytes']),ensure_ascii=False))
sheet=Image.new('RGB',(1000,len(records)*235),'#eee');draw=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
for i,r in enumerate(records):
 draw.text((5,i*235+2),r['id']+' '+r['name']+' 原PNG紧窗·待审',font=font,fill='black')
 with Image.open(r['cover']['path']) as gif:
  for col,n in enumerate([0,gif.n_frames//3,2*gif.n_frames//3,gif.n_frames-1]):
   gif.seek(n);im=gif.convert('RGB');im.thumbnail((235,205));sheet.paste(im,(col*250+(250-im.width)//2,i*235+27))
sheet.save(a.out/'实际GIF接触表.png');(a.out/'manifest.json').write_text(json.dumps(dict(records=records,qualified_count=0,ready_for_gallery=False),ensure_ascii=False,indent=2),encoding='utf-8')
