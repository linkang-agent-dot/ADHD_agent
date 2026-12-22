"""Append the approved encoding revision, preserving original motion proof."""
import copy,json
from pathlib import Path
from gallery_external_media import sha
C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117');O=C/'native_appearance_overlays.json'
M=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\交付暂存\LastZ_20261119\封面轻量_2210\manifest.json')
before=O.read_bytes();d=json.loads(before)
for r in json.loads(M.read_text(encoding='utf-8'))['records']:
 v={'manifest':str(M),'manifest_sha256':sha(M),'original_gif_sha256':r['detail_original_gif_sha256'],'cover_sha256':r['cover_gif_sha256'],'sampling':r['sampling'],'complete_body_cycle':r['complete_body_cycle'],'complete_game_presentation_accepted':False}
 for proof in [d[r['key']]['original_world_proof'],d[r['key']]['preview_image']['original_world_proof']]:
  if 'cover_encoding_revision' in proof:assert proof['cover_encoding_revision']==v
  else:proof['cover_encoding_revision']=copy.deepcopy(v)
assert O.read_bytes()==before
p=O.with_suffix('.json.next');p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8');p.replace(O)
print('11 light-cover provenance bindings retained original motion proof')
