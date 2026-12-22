"""Find the tightest full-foreground original6s window; no threshold, erased pixel or speed change."""
import argparse,json,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageChops
ap=argparse.ArgumentParser();ap.add_argument('--id',required=True);ap.add_argument('--job',required=True);ap.add_argument('--encoded',required=True);a=ap.parse_args()
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');N=E/'原生作业'/a.job/'out'/a.id/'cycle';O=E/'导出作业'/a.encoded/'out'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=next(r for r in read(O/'manifest.json')['records'] if r['id']==a.id)
if r.get('source_completed_capture_recovery'):
 cr=r['source_completed_capture_recovery'];assert cr['native_job']==a.job=='20261120-084912-888537' and cr['id']==a.id=='29201455' and cr['original_raw_folder']=='failure-outputs' and not cr['original_receipt_modified'];N=N.parent/'failure-outputs';assert sha(N/'probe.json')==cr['source_probe_sha256']
times=[json.loads(s) for s in (N/'frames.jsonl').read_text(encoding='utf-8').splitlines()];files=[N/'frames'/t['file'] for t in times]
def bounds(p):
 with Image.open(p) as im:
  im=im.convert('RGB');assert im.getpixel((0,0))==(85,97,111)
  b=ImageChops.difference(im,Image.new('RGB',im.size,(85,97,111))).getbbox();assert b
  return b
with ThreadPoolExecutor(max_workers=4) as pool:boxes=list(pool.map(bounds,files))
count=6*r['source_fps'];windows=[]
for start in range(len(boxes)-count+1):
 bs=boxes[start:start+count];b=(min(v[0] for v in bs),min(v[1] for v in bs),max(v[2] for v in bs),max(v[3] for v in bs));side=max(b[2]-b[0],b[3]-b[1])+48
 windows.append(dict(start_native_frame=start,start_seconds=start/r['source_fps'],union=b,side=side))
best=min(windows,key=lambda x:x['side']);current=windows[r['cover_start_native_frame']]
proof=dict(id=a.id,native_job=a.job,encode_job=a.encoded,original_seconds=r['native_interval_seconds'],fps=r['source_fps'],window_seconds=6,best=best,current=current,linear_display_gain=current['side']/best['side'],frames_jsonl_sha256=sha(N/'frames.jsonl'),probe_sha256=sha(N/'probe.json'),all_visible_foreground_in_each_window_preserved=True,source_frames_or_timing_changed=False,new_qualified_count=0)
p=E/'封面选窗诊断'/a.id/(a.job+'.json');p.parent.mkdir(parents=True,exist_ok=True);assert not p.exists();p.write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(proof,ensure_ascii=False))
