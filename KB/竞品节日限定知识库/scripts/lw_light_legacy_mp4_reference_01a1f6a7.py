"""Prepare a clearly labelled lossy legacy-MP4 comparison proposal; never recreate a legacy PNG archive."""
import argparse, hashlib, json, subprocess, sys
from pathlib import Path
from datetime import datetime
sys.path.insert(0, 'D:/gamelab_cache/tools/python-libs')
from PIL import Image, ImageDraw, ImageFont

ap=argparse.ArgumentParser()
ap.add_argument('--id', required=True)
ap.add_argument('--native-cycle', type=Path, required=True)
a=ap.parse_args()
E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old=next(r['approved_record'] for r in read(E/'approved_scope.json')['records'] if r['id']==a.id)
legacy=old['original_render_frames_mp4']; src=Path(legacy['path'])
assert src.is_file() and sha(src)==legacy['sha256']
assert not Path(old['original_frames']['path']).is_file(), 'Use intact original PNG references instead'
frames=[json.loads(x) for x in (a.native_cycle/'frames.jsonl').read_text(encoding='utf-8-sig').splitlines() if x.strip()]
count=len(frames); expected=old['details']['original_source_frames']
assert count==expected and old['details']['source_fps']==12
out=E/'旧MP4参考方案'/a.id
assert not out.exists(); out.mkdir(parents=True)
ff=E/'冲刺准备_回收补列9/encode_inputs/16152/tools/ffmpeg.exe'
assert ff.is_file()
def run(args):
    r=subprocess.run([str(ff),'-nostdin','-hide_banner',*args],capture_output=True,text=True,encoding='utf-8',errors='replace')
    assert r.returncode==0,r.stderr[-2000:]
    return r.stderr
(out/'framehash.log').write_text(run(['-i',str(src),'-map','0:v:0','-f','framemd5',str(out/'legacy_frame_timing.framemd5')]),encoding='utf-8')
timings=[x for x in (out/'legacy_frame_timing.framemd5').read_text().splitlines() if x and not x.startswith('#')]
assert len(timings)==count, (len(timings),count)
selected=[0,count//2,count-1]
expr='+'.join('eq(n\\,%d)'%i for i in selected)
(out/'decode.log').write_text(run(['-i',str(src),'-vf','select='+expr,'-vsync','0',str(out/'legacy_mp4_decoded_%03d.png')]),encoding='utf-8')
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',22)
native=Image.open(a.native_cycle/'frames'/frames[0]['file']).convert('RGB'); w,h=native.size
sheet=Image.new('RGB',(2*w,3*(h+65)), '#25282e');d=ImageDraw.Draw(sheet)
for k,i in enumerate(selected):
    left=Image.open(out/('legacy_mp4_decoded_%03d.png'%(k+1))).convert('RGB')
    right=Image.open(a.native_cycle/'frames'/frames[i]['file']).convert('RGB')
    assert left.size==right.size==(w,h), (left.size,right.size)
    y=k*(h+65)
    d.text((10,y+4),f'{a.id} 旧MP4有损解码 / V28新原PNG · 同原机位 · frame {i}',font=font,fill='white')
    d.text((10,y+31),'旧PNG缺失；本图为替代参考方案，未计交付、未冒充旧原PNG',font=font,fill='#ffd17c')
    sheet.paste(left,(0,y+65));sheet.paste(right,(w,y+65))
sheet.save(out/'旧MP4解码_新PNG对照.png')
proof={'at':datetime.now().astimezone().isoformat(),'id':a.id,'status':'proposal only; pending leader acceptance of legacy lossy-MP4 reference',
       'old_MP4':legacy,'old_MP4_SHA256_verified':True,'missing_original_PNG':old['original_frames'],
       'legacy_MP4_decoded_total_frames':len(timings),'new_native_frames':count,'selected_frame_indices':selected,
       'same_original_camera':old['camera'],'new_native_cycle':str(a.native_cycle),
       'comparison':str(out/'旧MP4解码_新PNG对照.png'),'comparison_SHA256':sha(out/'旧MP4解码_新PNG对照.png'),
       'old_reference_is_lossy':True,'old_PNG_recovered':False,'all_frame_legacy_component_clock_metadata_available':False,
       'not_strict_old_PNG_comparison':True,'newly_qualified_count':0,'website_modified':False,'original_media_modified':False}
(out/'proposal.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(proof,ensure_ascii=False))
