"""Use original declared delivery crops to compare saved preview evidence with native frame pixels."""
import json
from pathlib import Path
D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120/余5原裁框像素消歧');assert not D.exists();D.mkdir();read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
plan=read(D.parent/'余5旧帧像素消歧/plan.json');scope={r['id']:r['approved_record'] for r in read(Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120/approved_scope.json'))['records']}
for row in plan['rows']:
 old=scope[row['id']]
 if row['id']=='16027':
  crop=old['cover_window_crop_proof']['original_full_cycle_crop_unchanged']
  for c in row['metadata_job_candidates']:c['accepted_saved_PNG_native_crop']=crop;assert c['accepted_saved_PNG_pixels']['width']==crop[2]-crop[0] and c['accepted_saved_PNG_pixels']['height']==crop[3]-crop[1]
 else:
  crop=old['crop_union_all_frames']
  for c in row['metadata_job_candidates']:
   for s in c['saved_PNG_samples']:s['native_crop']=crop;assert s['pixel_fingerprint']['width']==crop[2]-crop[0] and s['pixel_fingerprint']['height']==crop[3]-crop[1]
plan['native_pixels_compared_through_original_approved_crop_only']=True;(D/'plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8');print(str(D/'plan.json'))
