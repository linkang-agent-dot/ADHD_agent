"""Measure embedded payload by media kind without exposing its base64."""
import json,re
from pathlib import Path
p=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\八款游戏_皮肤资源.html')
d=json.loads(re.search(r'id="resource-data">(.*?)</script>',p.read_text(encoding='utf-8'),re.S).group(1))
videos=[r['original_client_preview'] for r in d['records'] if r.get('original_client_preview')]
print(json.dumps({'html_mib':p.stat().st_size/2**20,'videos':len(videos),'video_base64_mib':sum(len(v.get('data_uri','')) for v in videos)/2**20,'image_base64_mib':sum(len(v['data_uri']) for v in d['image_pool'].values())/2**20},ensure_ascii=False))
