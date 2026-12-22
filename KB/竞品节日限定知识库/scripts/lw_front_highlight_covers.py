"""Reuse the other-half PNG sampling/window method for unapproved front-half covers."""
import argparse,copy,hashlib,io,json,math,shutil,zipfile
from datetime import datetime
from pathlib import Path
from PIL import Image,ImageDraw,ImageSequence,ImageChops
from contact_fonts import contact_font
from original_gif_codec import encode_original_gif
ap=argparse.ArgumentParser();ap.add_argument('--manifests',nargs='+',required=True);ap.add_argument('--ids',nargs='+',required=True);ap.add_argument('--name',required=True);ap.add_argument('--plan',type=Path);ap.add_argument('--tag',default='高光R2');ap.add_argument('--window-crop',action='store_true');args=ap.parse_args()
assert not args.window_crop or args.plan
ROOT=Path(__file__).resolve().parent.parent;STAGE=ROOT/'美术资产/交付暂存/A主城_20261119';CONTACT=ROOT/'美术资产/审查接触表'/datetime.now().strftime('%Y%m%d')/'A主城_01a1f32a'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
write=lambda p,v:p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
assert all(c not in args.name+args.tag for c in '/\\:')
ids=set(args.ids);assert len(ids)==len(args.ids)
docs={};rows={};apps={}
for name in args.manifests:
    p=(STAGE/name/'manifest.json').resolve();assert p.is_relative_to(STAGE.resolve());m=read(p);docs[p]=m
    for row in m['records']:
        if row['id'] not in ids:continue
        assert not row['ready_for_gallery'] and row['id'] not in rows,'Never revise approved media'
        app=next(a for a in m['appearances'] if a['id']==row['appearance_id']);assert app['aliases']==[row['id']],'This front-half tool requires one config per appearance'
        rows[row['id']]=(p,row);apps[row['id']]=app
assert ids==set(rows)
plan=read(args.plan) if args.plan else None
if plan:assert set(plan['windows'])==ids
CONTACT.mkdir(parents=True,exist_ok=True);sheets=[];events=[];now=datetime.now().astimezone().isoformat()
for offset in range(0,len(args.ids),5):
    group=args.ids[offset:offset+5];columns=4 if plan else 7;cw=256 if plan else 210;rh=280 if plan else 238
    sheet=Image.new('RGB',(columns*cw,rh*len(group)),'#f5f5f5');draw=ImageDraw.Draw(sheet)
    for k,sid in enumerate(group):
        p,row=rows[sid];app=apps[sid];archive=Path(row['original_frames']['path']);assert sha(archive)==row['original_frames']['sha256']
        with zipfile.ZipFile(archive) as z:
            ts=[json.loads(s) for s in z.read('frames.jsonl').decode('utf-8').splitlines()];fps=app['cover']['source_fps'];box=app['crop_union_all_frames']
            if not plan:
                samples=[ts[min(round(t*fps),len(ts)-1)] for t in [0,3,6,9,12,15,18]];images=[]
                for t in samples:
                    with Image.open(io.BytesIO(z.read('frames/'+t['file']))) as im:images.append(im.convert('RGB').crop(box))
                labels=[str(round(t['time_seconds'],3))+'s' for t in samples]
            else:
                spec=plan['windows'][sid];start=round(spec['start_seconds']*fps);count=min(len(ts),6*fps);assert 0<=start and start+count<=len(ts)
                window=ts[start:start+count];frames=[];window_crop_proof=None
                for t in window:
                    with Image.open(io.BytesIO(z.read('frames/'+t['file']))) as im:frames.append(im.convert('RGB').copy())
                if args.window_crop:
                    w,h=frames[0].size;bg=frames[0].getpixel((0,0));bounds=[ImageChops.difference(f,Image.new('RGB',f.size,bg)).getbbox() for f in frames]
                    assert all(bounds)
                    union=[min(b[0] for b in bounds),min(b[1] for b in bounds),max(b[2] for b in bounds),max(b[3] for b in bounds)]
                    side=math.ceil(max(union[2]-union[0],union[3]-union[1])*1.12)+8
                    if side>min(w,h):box=[0,0,w,h]
                    else:
                        left=max(0,min(w-side,round((union[0]+union[2]-side)/2)));top=max(0,min(h-side,round((union[1]+union[3]-side)/2)));box=[left,top,left+side,top+side]
                    assert all(box[0]<=b[0] and box[1]<=b[1] and box[2]>=b[2] and box[3]>=b[3] for b in bounds)
                    window_crop_proof={'crop':box,'foreground_union':union,'all_window_foreground_contained':True,'source_frames':len(window),'uniform_crop_for_all_frames':True,'original_full_cycle_crop_unchanged':app['crop_union_all_frames'],'basis':'Every non-background pixel in the original 6s PNG window, plus clean background margin; no object/effect masked or repainted.'}
                frames=[f.crop(box) for f in frames]
                target=p.parent/'封面'/(sid+'_'+args.tag+'.gif');assert not target.exists()
                old=copy.deepcopy(app['cover']);cover=encode_original_gif(target,frames,fps,3*1024**2,[t['duration_seconds'] for t in window]);assert cover['duration_ms']<=6000
                with Image.open(target) as gif:decoded=[(f.convert('RGB').copy(),f.info.get('duration',0)) for f in ImageSequence.Iterator(gif)]
                images=[];labels=[]
                for ms in [0,2000,4000,5990]:
                    elapsed=0;chosen=decoded[-1][0]
                    for im,duration in decoded:
                        if elapsed+duration>ms:chosen=im;break
                        elapsed+=duration
                    images.append(chosen);labels.append(str(round(start/fps+min(ms,cover['duration_ms']-1)/1000,3))+'s')
                for item in [row,app]:
                    label='节选，完整周期见详情'
                    if item.get('source_unassigned_material_diagnostic_only'):label='原空槽诊断·未合格；'+label
                    if item.get('display_mode_label')=='原片段手动触发展示·非地图默认自动循环':label+='；'+item['display_mode_label']
                    item.update(cover=cover,supersedes_cover=old,cover_excerpt_start_seconds=start/fps,cover_selection_reason=spec['reason'],cover_revision_plan=str(args.plan),cover_label=label,qualified=False,self_visual_review='highlight cover revision pending',ready_for_gallery=False,leader_verdict='pending')
                    if window_crop_proof:item.update(cover_window_crop_proof=window_crop_proof,reframing_candidate_revision=args.tag)
                events.append({'id':sid,'start_seconds':start/fps,'end_seconds':start/fps+sum(t['duration_seconds'] for t in window),'new_cover':cover,'old_cover':old,'window_crop_proof':window_crop_proof,'original_details_SHA_unchanged':row['details']['sha256']==app['detail']['sha256']})
        title=sid+' '+row['name'];draw.text((6,k*rh+3),title,font=contact_font(title,16),fill='#111111')
        for j,(im,label) in enumerate(zip(images,labels)):
            thumb=im.copy();thumb.thumbnail((cw-4,rh-52));sheet.paste(thumb,(j*cw+(cw-thumb.width)//2,k*rh+25))
            draw.text((j*cw+5,(k+1)*rh-23),label,font=contact_font(label,14),fill='#222222')
    suffix=('高光解码' if plan else '原区间选窗')+'_'+str(offset//5+1).zfill(2);path=CONTACT/(args.name+'_'+suffix+'.png');assert not path.exists();sheet.save(path);sheets.append(str(path))
if plan:
    for p,m in docs.items():
        selected=[r for r in m['records'] if r['id'] in ids]
        if not selected:continue
        backup=p.with_name('manifest_'+args.tag+'前.json');assert not backup.exists();shutil.copyfile(p,backup)
        for row in selected:
            review=p.parent/('视觉核验_'+row['id']+'.json')
            if review.exists():shutil.copyfile(review,review.with_name(review.stem+'_'+args.tag+'前.json'))
            write(p.parent/'逐款JSON'/(row['id']+'.json'),row)
        write(p.parent/'原证据'/('选窗_'+args.tag+'.json'),plan)
        m.update(self_review='partial',leader_verdict='partial' if any(r['ready_for_gallery'] for r in m['records']) else 'pending',ready_for_gallery=False);write(p,m)
    write(CONTACT/(args.name+'_封面修订证据.json'),{'at':now,'method':'Read-only reuse of other-half native PNG sampling and explicit per-item original-speed windows; no source animation changes','plan':str(args.plan),'records':events,'decoded_contact_sheets':sheets})
print(json.dumps({'mode':'highlight revision pending visual review' if plan else 'samples only; no media/manifest changes','sheets':sheets,'ids':args.ids},ensure_ascii=False))
