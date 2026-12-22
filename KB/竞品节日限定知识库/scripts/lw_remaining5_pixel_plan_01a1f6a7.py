"""Keep old exact-byte probe intact; add native pixel fingerprints from saved accepted evidence in a new D input."""
import json,sys,hashlib
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
from PIL import Image
from png_rgb_fingerprint_01a1f6a7 import fingerprint
D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120/余5旧帧像素消歧');assert not D.exists();D.mkdir();read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
plan=read(D.parent/'余5旧帧精确消歧/plan.json');scope={r['id']:r for r in read(Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120/approved_scope.json'))['records']}
def pixels(p):
 im=Image.open(p).convert('RGB');value={'width':im.width,'height':im.height,'RGB_SHA256':hashlib.sha256(im.tobytes()).hexdigest()};assert fingerprint(p.read_bytes())==value;return value
for row in plan['rows']:
 if row['id']=='16027':
  p=Path(scope['16027']['manifest']).parent/'原证据/16027/中帧.png'
  for c in row['metadata_job_candidates']:c['accepted_saved_PNG_pixels']=pixels(p)
 else:
  for c in row['metadata_job_candidates']:
   for r,name in zip(c['saved_PNG_samples'],['首帧.png','中帧.png','末帧.png']):r['pixel_fingerprint']=pixels(Path(row['local_evidence'])/name)
plan['pixel_compressor_independent']=True;(D/'plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8');print(str(D/'plan.json'))
