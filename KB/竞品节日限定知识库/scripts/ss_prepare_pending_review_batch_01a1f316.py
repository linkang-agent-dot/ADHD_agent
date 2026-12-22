"""Package existing owned candidates for exact-ID review; never count new output."""
import argparse,copy,json,hashlib
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageDraw,ImageFont
from ss_scope_guard_01a1f316_20261120 import validate_ids
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--ids',required=True);ap.add_argument('--output',required=True);ap.add_argument('--consolidated',action='store_true',help='Explicit leader-requested consolidation, at most 60 rows');args=ap.parse_args()
ids=args.ids.split(',');assert len(ids)==len(set(ids)) and 1<=len(ids)<=(60 if args.consolidated else 10);validate_ids(ids)
out=Path(args.output);assert out.drive.upper()=='D:' and not (out/'manifest.json').exists();out.mkdir(parents=True,exist_ok=True)
src=Path(read(A/'当前待审索引.json')['manifest']);index=read(src);byid={r['id']:r for r in index['records']};assert set(ids)<=byid.keys()
sheet=Image.new('RGB',(1040,232*len(ids)),(244,244,244));draw=ImageDraw.Draw(sheet);fontpath=Path('C:/Windows/Fonts/msyh.ttc');font=ImageFont.truetype(str(fontpath),17) if fontpath.exists() else ImageFont.load_default()
records=[];checks=[];decoded=[]
for i,sid in enumerate(ids):
    row=copy.deepcopy(byid[sid]);assert row['qualified'] and not row['ready_for_gallery'] and not row.get('leader_review_hold') and not row.get('self_review_hold')
    for kind in ['cover','detail','mp4']:
        info=row[kind];p=Path(info['path']);assert p.is_file() and p.stat().st_size==info['bytes'] and sha(p)==info['sha256'],(sid,kind)
    zp=Path(row['original_frames']['path']);assert zp.is_file() and zp.stat().st_size==row['original_frames']['bytes']
    assert row['cover']['duration_ms']<=6000 and row['cover']['bytes']<=3*2**20
    timeline_cover=row['cover'];timeline_kind='current_cover'
    if Path(timeline_cover['path']).suffix.lower()=='.png':
        timeline_cover=row['previous_held_GIF_cover'];timeline_kind='previous_held_GIF_cover; current PNG difference cover attached separately'
        assert sha(Path(timeline_cover['path']))==timeline_cover['sha256']
    draw.text((8,i*232),f"{sid} {row.get('name',sid)}",font=font,fill=(0,0,0))
    with Image.open(timeline_cover['path']) as im:
        durations=[]
        for n in range(im.n_frames):im.seek(n);durations.append(im.info.get('duration',0))
        assert sum(durations)==timeline_cover['duration_ms'];indices=[round((im.n_frames-1)*k/3) for k in range(4)]
        for k,n in enumerate(indices):
            im.seek(n);frame=im.convert('RGB');frame.thumbnail((240,175));sheet.paste(frame,(k*260+(260-frame.width)//2,i*232+40+(175-frame.height)//2));draw.text((k*260+7,i*232+20),f'{sum(durations[:n])/1000:.2f}s',font=font,fill=(0,0,0))
        decoded.append({'id':sid,'frame_indices':indices,'native_cover_times_ms':[sum(durations[:n]) for n in indices],'duration_ms':sum(durations),'timeline_source':timeline_kind,'timeline_source_path':timeline_cover['path'],'timeline_source_sha256':timeline_cover['sha256']})
    warning=' / '.join(row.get('warnings',[]));draw.text((8,i*232+213),warning[:62] if warning else row.get('name',sid),font=font,fill=(90,30,30) if warning else (35,60,35))
    row.update(ready_for_gallery=False,leader_verdict='pending',resubmission_not_new_appearance=True,current_record_source_manifest=str(src),current_record_source_manifest_SHA=sha(src));records.append(row)
    checks.append({'id':sid,'cover_detail_mp4_SHA_verified':True,'original_frames_zip_present_and_length_verified':True,'original_frames_zip_SHA_not_recomputed':True})
contact=out/'封面实际解码四点接触表.png';sheet.save(contact)
manifest={'at':datetime.now().astimezone().isoformat(),'game':'SS','ids':ids,'records':records,'configuration_count':len(ids),'qualified_count':len(ids),'leader_pending_count':len(ids),'leader_accepted_count':0,'ready_for_gallery':False,'source_pending_manifest':str(src),'source_pending_manifest_sha256':sha(src),'contact_sheet':str(contact),'contact_sheet_sha256':sha(contact),'decoded_contact_proof':decoded,'fresh_media_checks':checks,'new_A_B_C':[0,0,0],'new_AWM_jobs':0,'source_or_pixels_changed':False,'shared_gallery_modified':False,'fresh_visual_review_pending':True}
(out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'ids':ids,'manifest':str(out/'manifest.json'),'contact':str(contact)},ensure_ascii=False))
