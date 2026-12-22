"""Full-window blank crop from captured PNGs; preserve native time and full details."""
import argparse,copy,hashlib,io,json,zipfile
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from ss_scope_guard_01a1f316_20261120 import validate_ids
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316'
ap=argparse.ArgumentParser();ap.add_argument('--id',required=True);ap.add_argument('--output',required=True);args=ap.parse_args();validate_ids([args.id]);OUT=Path(args.output)
assert OUT.drive.upper()=='D:' and not (OUT/'manifest.json').exists();OUT.mkdir(parents=True,exist_ok=True)
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source=Path(read(A/'当前待审索引.json')['manifest']);row=copy.deepcopy(next(x for x in read(source)['records'] if x['id']==args.id));archive=Path(row['original_frames']['path']);assert sha(archive)==row['original_frames']['sha256'];fps=row['source_fps'];assert fps==12;window=72;bg=np.array([85,97,111],dtype=np.int16)
with zipfile.ZipFile(archive) as z:
    names=sorted(n for n in z.namelist() if Path(n).name.startswith('frame_') and n.lower().endswith('.png'));assert len(names)>=window;boxes=[]
    for name in names:
        with Image.open(io.BytesIO(z.read(name))) as im:
            arr=np.asarray(im.convert('RGB'),dtype=np.int16);mask=np.any(arr!=bg,axis=2);ys,xs=np.nonzero(mask);assert len(xs);boxes.append((int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)))
    choices=[]
    for start in range(len(names)-window+1):
        b=boxes[start:start+window];rect=(min(x[0] for x in b),min(x[1] for x in b),max(x[2] for x in b),max(x[3] for x in b));choices.append(((rect[2]-rect[0])*(rect[3]-rect[1]),start,rect))
    area,start,rect=min(choices);frames=[]
    for name in names[start:start+window]:
        with Image.open(io.BytesIO(z.read(name))) as im:
            rgb=im.convert('RGB');source_size=rgb.size;box=(max(0,rect[0]-8),max(0,rect[1]-8),min(rgb.width,rect[2]+8),min(rgb.height,rect[3]+8));crop=rgb.crop(box);canvas=Image.new('RGB',(max(crop.size),max(crop.size)),tuple(bg));canvas.paste(crop,((canvas.width-crop.width)//2,(canvas.height-crop.height)//2));frames.append(canvas.resize((384,384),Image.Resampling.LANCZOS))
sheet=Image.new('RGB',(384*12,384*6))
for n,frame in enumerate(frames):sheet.paste(frame,((n%12)*384,(n//12)*384))
pal=sheet.quantize(colors=127,method=Image.Quantize.MEDIANCUT);palette=pal.getpalette();palette[127*3:128*3]=list(bg);pal.putpalette(palette);quant=[]
for frame in frames:
    q=frame.quantize(palette=pal,dither=Image.Dither.NONE);indices=np.asarray(q).copy();indices[np.all(np.asarray(frame)==bg,axis=2)]=127;q=Image.fromarray(indices.astype('uint8'));q.putpalette(palette);quant.append(q)
durations=[round((i+1)*100/fps)*10-round(i*100/fps)*10 for i in range(window)];cover=OUT/'cover.gif';quant[0].save(cover,save_all=True,append_images=quant[1:],duration=durations,loop=0,disposal=2,background=127,optimize=False);assert cover.stat().st_size<=3*2**20
# Verify actual decoded timing and quantized source frames, allowing identical-frame merging.
decoded=[];actual_durations=[]
with Image.open(cover) as im:
    for n in range(im.n_frames):im.seek(n);decoded.append(im.convert('RGB'));actual_durations.append(im.info.get('duration',0))
assert sum(actual_durations)==6000;expected_ends=np.cumsum(durations);actual_ends=np.cumsum(actual_durations)
for t in range(0,6000,10):
    expected=quant[int(np.searchsorted(expected_ends,t,side='right'))].convert('RGB');actual=decoded[int(np.searchsorted(actual_ends,t,side='right'))];assert expected.tobytes()==actual.tobytes()
old=row['cover'];row.update(prior_held_cover=old,cover=dict(old,path=str(cover),sha256=sha(cover),bytes=cover.stat().st_size,duration_ms=6000,frames=len(decoded),size=[384,384],original_source_frames=72,source_duration_seconds=6),qualified=True,ready_for_gallery=False,leader_verdict='pending: cropped original native cover improves readability',self_review_hold=False,cover_start_native_frame=start,cover_label='原速六秒节选·原PNG裁空白',cover_selection='minimum exact non-background union over complete6s window; opening beam retained in unchanged full detail',warnings=list(dict.fromkeys(row.get('warnings',[])+['封面6秒裁空白改善；原完整详情尺度未修好','封面节选避开开场长光束；全程原特效保留详情'])))
row['cover'].update(format='GIF',width=384,height=384,palette_colors_target=128,native_exact_background_mask_forced_to_palette_index=127)
row['cover_reframe_evidence']={'archive':str(archive),'archive_sha256':sha(archive),'source_native_frame_names':names[start:start+window],'native_start_frame':start,'native_interval_seconds':[start/fps,(start+window)/fps],'source_size':source_size,'exact_nonbackground_union':rect,'padded_crop':box,'source_pixels_repainted':False,'full_detail_and_MP4_unchanged':True,'parent_pending_manifest':str(source),'parent_pending_manifest_sha256':sha(source),'actual_GIF_10ms_timeline_matches_source_quantization':True}
row['combined_media_sha256']=hashlib.sha256(''.join(row[k]['sha256'] for k in ['cover','detail','mp4','original_frames']).encode()).hexdigest()
contact=Image.new('RGB',(1000,520),(244,244,244));draw=ImageDraw.Draw(contact);font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18)
with Image.open(old['path']) as oldgif:
    indices=[0,round((oldgif.n_frames-1)/3),round(2*(oldgif.n_frames-1)/3),oldgif.n_frames-1]
    for i,n in enumerate(indices):oldgif.seek(n);fr=oldgif.convert('RGB');fr.thumbnail((240,220));contact.paste(fr,(250*i+(250-fr.width)//2,30));draw.text((250*i+5,5),f"旧封面 {args.id} f{n}",font=font,fill=(0,0,0))
for i,n in enumerate([0,24,47,71]):
    fr=quant[n].convert('RGB');fr.thumbnail((240,220));contact.paste(fr,(250*i+(250-fr.width)//2,290));draw.text((250*i+5,265),f'新节选 {(start+n)/fps:.2f}s',font=font,fill=(0,0,0))
cp=OUT/'原封面与新节选_实际解码接触表.png';contact.save(cp)
manifest={'at':datetime.now().astimezone().isoformat(),'ids':[args.id],'records':[row],'ready_for_gallery':False,'leader_pending_count':1,'self_visual_review_pending':True,'contact_sheet':str(cp),'contact_sheet_sha256':sha(cp),'new_A_B_C':[0,0,0],'new_AWM_jobs':0,'full_interval_framing_not_claimed_fixed':True}
(OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'id':args.id,'window_seconds':[start/fps,(start+window)/fps],'source_size':source_size,'crop':box,'bytes':cover.stat().st_size,'encoded_frames':len(decoded),'duration_ms':sum(actual_durations),'contact':str(cp)},ensure_ascii=False))
