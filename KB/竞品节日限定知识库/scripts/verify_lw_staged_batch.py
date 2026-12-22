"""Fresh artifact checks on the unified staged result; this does not replace leader visual review."""
import hashlib,json
from pathlib import Path
from PIL import Image,ImageSequence
ROOT=Path(__file__).resolve().parent.parent
STAGE=ROOT/'美术资产/交付暂存/A主城_20261119'
manifest=json.loads((STAGE/'manifest_LW原DLC首批10条_修订.json').read_text(encoding='utf-8'))
assert len(manifest['records'])==10 and len(manifest['appearances'])==6 and len({r['id'] for r in manifest['records']})==10
seen={};rows=[];backgrounds=set()
for r in manifest['records']:
    assert r['qualified'] and r['has_dynamic']=='是'
    source=r['original_source'];assert hashlib.sha256(Path(source['path']).read_bytes()).hexdigest()==source['sha256']
    for key in ['cover','details','original_frames','original_render_frames_mp4']:
        media=r[key];p=Path(media['path'])
        if str(p) not in seen:seen[str(p)]=hashlib.sha256(p.read_bytes()).hexdigest()
        assert seen[str(p)]==media['sha256'],p
    cover=r['cover'];assert cover['bytes']==Path(cover['path']).stat().st_size<=3*1024**2
    if r['appearance_id'] in {row['appearance_id'] for row in rows}:continue
    with Image.open(cover['path']) as im:
        duration=0;hashes=set();corners=set()
        for frame in ImageSequence.Iterator(im):
            duration+=frame.info.get('duration',0);rgb=frame.convert('RGB');hashes.add(hashlib.sha256(rgb.tobytes()).hexdigest());corners.add(rgb.getpixel((0,0)))
        assert duration==cover['duration_ms']<=6000 and len(hashes)>1 and len(corners)==1
        backgrounds.update(corners)
    rows.append({'appearance_id':r['appearance_id'],'cover_bytes':cover['bytes'],'duration_ms':duration,'decoded_unique_frames':len(hashes),'same_corner_background_all_frames':True})
assert len(backgrounds)==1,backgrounds
report={'passed':True,'scope':'file/SHA/key/motion/decoded GIF timing/background checks; leader visual acceptance still pending',
        'configuration_count':10,'appearance_count':6,'checked_distinct_media_files':len(seen),'background_rgb':list(backgrounds.pop()),'records':rows,'leader_verdict':manifest['leader_verdict']}
out=STAGE/'核验_LW首批10条_修订.json';out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False))
