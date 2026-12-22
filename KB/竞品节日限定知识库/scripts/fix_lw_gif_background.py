"""Re-encode only derivative GIFs into a new revision; preserve native evidence and old GIFs."""
import json,shutil
from pathlib import Path
from PIL import Image
from original_gif_codec import encode_original_gif
ROOT=Path(__file__).resolve().parent.parent
STAGE=ROOT/'美术资产/交付暂存/A主城_20261119'
PATH=STAGE/'manifest_LW原DLC首批10条_修订.json';before=PATH.read_text(encoding='utf-8');manifest=json.loads(before)
DEST=STAGE/'LastWar首批_GIF纯底修订';assert not DEST.exists()
for name in ['封面','详情','逐款JSON','原证据']:(DEST/name).mkdir(parents=True)
for a in manifest['appearances']:
    sid=a['id'];source=Path(r'D:\gamelab_cache\_awm\20261119')/('lwcity_v7b_outputs' if sid=='10010' else 'lwcity_v6_outputs')/'out'/sid/'cycle/frames'
    frames=[Image.open(p).convert('RGB').crop(a['crop_union_all_frames']) for p in sorted(source.glob('*.png'))]
    assert frames[0].getpixel((0,0))==(85,97,111)
    oldfolder=Path(a['cover']['path']).parent.parent;new_evidence=DEST/'原证据'/sid;new_evidence.mkdir()
    shutil.copyfile(oldfolder/'原证据'/sid/'中帧.png',new_evidence/'中帧.png')
    a['superseded_gifs']={'cover':a['cover'],'detail':a['detail']}
    a['cover']=encode_original_gif(DEST/'封面'/(sid+'.gif'),frames[:min(72,len(frames))],12,3*1024**2)
    a['detail']=encode_original_gif(DEST/'详情'/(sid+'_原发射器完整区间.gif'),frames,12)
    a['GIF_background_revision']='Native exact background pixels mapped to palette index255; no native foreground, motion or timing changes'
    a['original_native_evidence']=str(oldfolder/'原证据'/sid)
    print(json.dumps({'id':sid,'bytes':a['cover']['bytes'],'background':a['cover']['background_rgb']},ensure_ascii=False),flush=True)
    for r in manifest['records']:
        if r['appearance_id']!=sid:continue
        r['superseded_gifs']={'cover':r['cover'],'details':r['details']};r['cover']=a['cover'];r['details']=a['detail'];r['GIF_background_revision']=a['GIF_background_revision']
        (DEST/'逐款JSON'/(r['id']+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
manifest['revision_note']='10010为原粒子完整边界高分重录；全部6外观GIF精确保留原纯底RGB85/97/111，旧GIF原样留历史；原生帧/MP4/动态时序未变'
manifest['background_rgb']=[85,97,111];manifest['ready_for_gallery']=False
(DEST/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
assert PATH.read_text(encoding='utf-8')==before,'Concurrent manifest change; inspect before replacing'
PATH.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'manifest':str(PATH),'reencoded_appearances':6,'max_cover_bytes':max(a['cover']['bytes'] for a in manifest['appearances'])},ensure_ascii=False))
