"""Source-exact <=6s/<=3MiB LA cover excerpts; never mislabel excerpts as complete cycles."""
import json,hashlib,math
from pathlib import Path
from datetime import datetime
from bisect import bisect_right
from PIL import Image,ImageDraw,ImageFont
import numpy as np
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产';STAGE=ART/'交付暂存/A主城_20261119'
SOURCE=STAGE/'manifest_验收与LA裁切版.json';source=json.loads(SOURCE.read_text(encoding='utf-8'))
OUT=STAGE/'LA封面_6秒_3MiB';OUT.mkdir(exist_ok=True);PER=STAGE/'逐款JSON_LA6秒封面候选';PER.mkdir(exist_ok=True)
CONTACT=ART/'审查接触表/20261119/A主城_01a1f32a/LA封面6秒_12条.png'
QA=OUT/'逐款时序审查';QA.mkdir(exist_ok=True)
MAX_MS=6000;MAX_BYTES=3*2**20;PROTECTED={'last_asylum-skin-'+i for i in ['1002','1005','1013','1017']}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rgb_sha(im):return hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
rows=[];valid=[]
for old in source['records']:
    r=json.loads(json.dumps(old,ensure_ascii=False))
    if r['game']!='Last Asylum':rows.append(r);continue
    src=Path(r['media']);assert sha(src)==r['media_sha256'];frames=[];durations=[];starts=[];elapsed=0;thumbs=[]
    with Image.open(src) as im:
        for i in range(im.n_frames):
            im.seek(i);frame=im.convert('RGB');frames.append(frame);starts.append(elapsed);dt=im.info['duration'];durations.append(dt);elapsed+=dt
            thumbs.append(np.asarray(frame.crop((20,75,460,460)).resize((88,77),Image.Resampling.BOX),dtype=np.float32))
    a=np.stack(thumbs);motion=np.std(a,axis=0).mean(axis=2);mask=motion>max(2.0,float(np.percentile(motion,75)))
    assert int(mask.sum())>20,(r['id'],'no visible body motion')
    candidates=[]
    for i,t in enumerate(starts):
        if t+MAX_MS>elapsed:break
        j=bisect_right(starts,t+MAX_MS)-1
        seam=float(np.abs(a[i]-a[j])[mask].mean())
        energy=float(np.abs(a[i:j+1]-a[i])[:,mask,:].mean())
        if energy>1:candidates.append((seam,i,j,energy))
    assert candidates
    seam,start,end,energy=min(candidates,key=lambda x:(x[0],-x[3],x[1]));source_start=starts[start];source_end=source_start+MAX_MS
    with Image.open(r['original_fullscreen_gif']['path']) as original:palette=original.getpalette()
    lut=np.full(1<<24,-1,dtype=np.int16)
    for i in range(len(palette)//3):
        cr,cg,cb=palette[i*3:i*3+3];lut[(cr<<16)|(cg<<8)|cb]=i
    encoded=[];timing=[];expected=[];new_starts=[];at=0
    for i in range(start,len(frames)):
        if starts[i]>=source_end:break
        dt=min(starts[i]+durations[i],source_end)-starts[i]
        rgb=np.asarray(frames[i],dtype=np.uint32);keys=(rgb[:,:,0]<<16)|(rgb[:,:,1]<<8)|rgb[:,:,2];indices=lut[keys];assert np.all(indices>=0)
        p=Image.frombytes('P',frames[i].size,indices.astype(np.uint8).tobytes());p.putpalette(palette);assert rgb_sha(p)==rgb_sha(frames[i])
        encoded.append(p);timing.append(dt);expected.append(rgb_sha(p));new_starts.append(at);at+=dt
    assert at==MAX_MS and all(x>0 for x in timing)
    target=OUT/(r['id']+'_'+r['name']+'_封面6秒.gif');encoded[0].save(target,save_all=True,append_images=encoded[1:],duration=timing,loop=0,optimize=True,disposal=1)
    actual_ms=0;hashes=set();decoded=[]
    with Image.open(target) as im:
        count=im.n_frames;size=list(im.size)
        for i in range(count):
            im.seek(i);h=rgb_sha(im);expected_index=bisect_right(new_starts,actual_ms)-1;assert h==expected[expected_index]
            dt=im.info['duration'];stop=actual_ms+dt
            for k in range(expected_index+1,len(new_starts)):
                if new_starts[k]>=stop:break
                assert expected[k]==h
            actual_ms=stop;hashes.add(h);decoded.append(im.convert('RGB').copy())
    assert actual_ms<=MAX_MS and target.stat().st_size<=MAX_BYTES and len(hashes)>1
    detail={'path':str(src),'sha256':sha(src),'bytes':src.stat().st_size,'duration_seconds':r['duration_seconds'],'detail_only':True}
    r.update(media=str(target),media_sha256=sha(target),media_type='原客户端真机6秒封面节选候选',dimensions=size,frames=count,duration_seconds=actual_ms/1000,
        media_bytes=target.stat().st_size,original_lossless_crop_gif=detail,
        cover_excerpt={'source_start_ms':source_start,'source_end_ms':source_end,'duration_ms':actual_ms,'source_crop_pixels_exact':True,'original_speed_preserved':True,
            'frame_rate':'原8fps时序，末帧必要时截短','selection':'在所有6秒原速窗口中选主体动态区端点差异较小且有可见变化者；只是接缝候选，不证明周期',
            'motion_mask_pixels':int(mask.sum()),'endpoint_mean_rgb_difference':seam,'motion_energy':energy,
            'complete_original_cycle_proven':False,'known_original_cycle_seconds':10.6666666667 if r['id']=='1002' else None},
        source_kind='已有原真机GIF的原速6秒节选；无重绘、补帧、变速、缩放、降色；完整无损版/整屏GIF/MP4留详情')
    r['crop'].update(timeline_unchanged=False,spatial_crop_unchanged=True)
    r['quality'].update(executor_approved=False,leader_approved=False,cover_size_duration_pass=True,
        criteria='每款<=3MiB、<=6秒，名称与城堡预览区保留，原像素/原速节选；完整周期取舍待确认',
        leader_authority='LEADER_DISPATCH 2026-11-19 18:46：封面<=3MiB、<=6s',
        gaps=['6秒代表片段未证明完整原周期；1002已知10.67秒原周期超过6秒，待确认封面取舍','待执行窗口逐款时序目视复核及leader验收'])
    r['quality'].pop('crop_visual_review',None)
    if r['key'] in PROTECTED:
        assert not r['replace_existing_cover'] and r['cover_update_policy']=='keep_existing_resource_gif'
    r['contact_sheet']=str(CONTACT)
    check={'key':r['key'],'id':r['id'],'bytes':target.stat().st_size,'duration_ms':actual_ms,'frames':count,'source_start_ms':source_start,'source_end_ms':source_end,
        'source_sha256':sha(src),'output_sha256':sha(target),'decoded_frames_source_pixels_match':True,'original_speed':True,'distinct_frames':len(hashes),
        'details_preserved':src.is_file() and Path(r['original_fullscreen_gif']['path']).is_file() and Path(r['original_source']['path']).is_file(),
        'complete_original_cycle_proven':False}
    valid.append(check);rows.append(r);print(json.dumps({'id':r['id'],'bytes':check['bytes'],'ms':actual_ms,'start_ms':source_start,'frames':count},ensure_ascii=False),flush=True)
la=[r for r in rows if r['game']=='Last Asylum'];assert len(la)==12
font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',20);small=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',16)
sheet=Image.new('RGB',(1440,1200),(23,33,46));draw=ImageDraw.Draw(sheet)
for j,r in enumerate(la):
    x=j%3*480;y=j//3*300
    draw.text((x+6,y+2),r['id']+' '+r['name'],font=font,fill='white');draw.text((x+6,y+27),f"6.00s / {r['media_bytes']/2**20:.2f}MiB / 原速节选待审",font=small,fill=(190,209,220))
    with Image.open(r['media']) as im:
        for k,frame in enumerate([0,im.n_frames//2]):
            im.seek(frame);piece=im.convert('RGB');piece.thumbnail((234,234),Image.Resampling.LANCZOS);sheet.paste(piece,(x+k*240,y+55))
    draw.rectangle((x,y,x+479,y+299),outline=(73,91,110))
sheet.save(CONTACT)
for page in range(4):
    film=Image.new('RGB',(960,900),(23,33,46));fd=ImageDraw.Draw(film)
    for local,r in enumerate(la[page*3:page*3+3]):
        y=local*300;fd.text((6,y+3),r['id']+' '+r['name']+' · 首/1/3/2/3/末帧',font=font,fill='white')
        with Image.open(r['media']) as im:
            for k,frame in enumerate([0,im.n_frames//3,im.n_frames*2//3,im.n_frames-1]):
                im.seek(frame);piece=im.convert('RGB');piece.thumbnail((234,234),Image.Resampling.LANCZOS);film.paste(piece,(k*240,y+45))
    film.save(QA/f'时序审查_{page+1:02}.png')
manifest={'at':datetime.now().astimezone().isoformat(),'session':source['session'],'authority':'LEADER_DISPATCH 2026-11-19 18:46',
    'status':'12条封面体积/时长通过，完整周期取舍待确认；不是12条完整周期合格声明','source_manifest':str(SOURCE),'source_manifest_sha256':sha(SOURCE),
    'counts':{'static_leader_approved':61,'cover_candidates':12,'new_appearances':0,'resource_gif_priority_reference_only':4},
    'limits':{'max_bytes':MAX_BYTES,'max_duration_ms':MAX_MS},'contact_sheet':str(CONTACT),'contact_sheet_sha256':sha(CONTACT),
    'original_lossless_crops_preserved':True,'shared_gallery_modified':False,'records':rows}
for r in rows:(PER/(r['key']+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
target=STAGE/'manifest_LA6秒封面_候选.json';target.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(OUT/'validation.json').write_text(json.dumps({'at':manifest['at'],'records':valid,'all_size_duration_pass':True,'details_preserved':True,'complete_cycle_policy_pending':True,
    'manifest':str(target),'manifest_sha256':sha(target)},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'manifest':str(target),'covers':12,'bytes':sum(r['media_bytes'] for r in la),'max_bytes':max(r['media_bytes'] for r in la),'contact':str(CONTACT)},ensure_ascii=False))
