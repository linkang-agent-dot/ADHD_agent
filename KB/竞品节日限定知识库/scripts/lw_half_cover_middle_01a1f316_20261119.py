"""Re-excerpt existing native PNGs; keep old covers and all original details unchanged."""
import argparse,copy,json,zipfile,io,hashlib
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from lw_half_gif_codec_01a1f316_20261119 import encode_timeline_gif
ap=argparse.ArgumentParser();ap.add_argument('--ids',nargs='+',required=True);ap.add_argument('--name',required=True);ap.add_argument('--windows-json',type=Path);ap.add_argument('--source-manifest',type=Path);ap.add_argument('--crop-window',action='store_true');ap.add_argument('--candidate-source',action='store_true',help='Allow technically gated, not yet visually qualified source; output remains unqualified pending review');ap.add_argument('--e-output',action='store_true');ap.add_argument('--front-transfer',action='store_true');a=ap.parse_args()
plan=json.loads(a.windows_json.read_text(encoding='utf-8-sig')) if a.windows_json else None
if plan:assert set(a.ids)==set(plan['windows'])
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_前半让渡_01a1f316' if a.front_transfer else R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316';output_root=Path('E:/CompetitorRender/LWFrontTransfer_01a1f316_20261120/交付' if a.front_transfer else 'E:/CompetitorRender/LWHalf_01a1f316_20261120/交付') if a.e_output else A;OUT=output_root/a.name
assert OUT.parent==output_root and not OUT.exists();(OUT/'封面').mkdir(parents=True);(OUT/'逐款JSON').mkdir()
rows={r['id']:r for r in json.loads((a.source_manifest or A/'manifest.json').read_text(encoding='utf-8'))['records']};records=[]
font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',17);sheet=Image.new('RGB',(1024,284*len(a.ids)),(85,97,111));draw=ImageDraw.Draw(sheet)
for k,sid in enumerate(a.ids):
 base=rows[sid];assert base['qualified'] or a.candidate_source
 if not base['qualified']:assert base['max_foreground_edge_pixels']==0 and base['exact_error_magenta_pixels']==0 and base['motion_changed_pixels']>0 and base['source_snapshot_verified']
 row=copy.deepcopy(base);fps=base['cover']['source_fps']
 archive=Path(base['original_frames']['path']);assert hashlib.sha256(archive.read_bytes()).hexdigest()==base['original_frames']['sha256']
 with zipfile.ZipFile(archive) as z:
  timeline=[json.loads(s) for s in z.read('frames.jsonl').decode('utf-8').splitlines()];count=min(len(timeline),6*fps);start=round(plan['windows'][sid]['start_seconds']*fps) if plan else max(0,min(len(timeline)-count,round((base['timeline_source_duration_seconds']-6)*fps/2)))
  assert 0<=start and start+count<=len(timeline),'Selected original-speed window must fit the source interval'
  window=timeline[start:start+count];frames=[]
  for t in window:
   with Image.open(io.BytesIO(z.read('frames/'+t['file']))) as im:frames.append(im.convert('RGB'))
 crop=base['crop_union_all_frames']
 if a.crop_window:
  boxes=[];width,height=frames[0].size
  for im in frames:
   ys,xs=np.where(np.any(np.asarray(im)!=[85,97,111],axis=2));assert len(xs)>0;boxes.append((int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)))
  x0=min(b[0] for b in boxes);y0=min(b[1] for b in boxes);x1=max(b[2] for b in boxes);y1=max(b[3] for b in boxes);side=max(x1-x0,y1-y0)+48
  if side<=min(width,height):
   left=max(0,min(width-side,(x0+x1-side)//2));top=max(0,min(height-side,(y0+y1-side)//2));crop=(left,top,left+side,top+side)
  else:crop=(max(0,x0-24),max(0,y0-24),min(width,x1+24),min(height,y1+24))
  assert all(crop[0]<=b[0] and crop[1]<=b[1] and crop[2]>=b[2] and crop[3]>=b[3] for b in boxes),'No foreground pixel may be removed'
  row.update(cover_crop_union_selected_interval=list(crop),cover_crop_basis='union of every original visible pixel in the selected6s,24px margin; entire native interval/details unchanged',retake_render_scope='R7 fixed native camera; cover only removes background outside selected6s foreground union')
 frames=[im.crop(crop) for im in frames]
 cover=encode_timeline_gif(OUT/'封面'/(sid+'.gif'),frames,[t['duration_seconds'] for t in window],fps,3*2**20)
 for j,n in enumerate([0,min(2*fps,count-1),min(4*fps,count-1),count-1]):
  im=frames[n].copy();im.thumbnail((250,250));sheet.paste(im,(256*j+(256-im.width)//2,284*k+(250-im.height)//2));draw.text((256*j+4,284*k+257),sid+' source '+str(round(window[n]['time_seconds'],2))+'s',font=font,fill='white')
 row.update(cover=cover,cover_excerpt_start_seconds=start/fps,cover_label='节选，完整周期见详情',cover_selection='visually selected original-speed6s highlight; prior cover retained as history' if plan else 'centered original-speed6s; original opening cover retained as history',supersedes_cover=base['cover'],original_evidence_directory=base.get('original_evidence_directory') or str(Path(base['cover']['path']).parent.parent/'原证据'/sid),qualified=False,self_visual_review='pending',ready_for_gallery=False,leader_verdict='pending')
 if plan:
  row.update(cover_selection_reason=plan['windows'][sid]['reason'],leader_body_verdict=base.get('leader_body_verdict','pending'),leader_body_authority=base.get('leader_body_authority',base.get('leader_acceptance_receipt','')),cover_revision_authority=plan['authority'],leader_cover_verdict='highlight revision self-review pending; final leader release pending',leader_accepted_caveat='16150主体偏小可接受' if sid=='16150' else '',cover_revision_plan=str(a.windows_json))
 row.pop('reviewed_at',None);(OUT/'逐款JSON'/(sid+'.json')).write_text(json.dumps(row,ensure_ascii=False,indent=2),encoding='utf-8');records.append(row)
 print(json.dumps({'id':sid,'cover_ms':cover['duration_ms'],'bytes':cover['bytes'],'source_start':start/fps,'details_sha_unchanged':row['details']['sha256']==base['details']['sha256']}),flush=True)
sheet.save(OUT/'封面接触表.png');(OUT/'manifest.json').write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'records':records,'configuration_count':len(records),'appearance_count':len(records),'contact_sheet':str(OUT/'封面接触表.png'),'self_review':'pending','ready_for_gallery':False,'leader_verdict':'pending','website_modified':False},ensure_ascii=False,indent=2),encoding='utf-8')
