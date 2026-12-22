from la_display_fetch import fetch
import json,hashlib
from pathlib import Path
p=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\last_asylum/models_all.json');catalog=json.loads(p.read_text(encoding='utf-8'))['items']
for name in ['build_pifu_guiyixiaowu_world','build_pifu_shuishanghuati_world','build_pifu_huanxiangzhicheng_world','build_pifu_haidaochuan_world']:
 a=next(x for x in catalog if x['name']==name);h=hashlib.sha256(a['id'].encode()).hexdigest()[:12];d=fetch('files','model_details/'+h+'.json',asset_type='3d_model',asset_id=a['id']);print(name,[(x['path']) for x in d['files']],d.get('truncated'))
