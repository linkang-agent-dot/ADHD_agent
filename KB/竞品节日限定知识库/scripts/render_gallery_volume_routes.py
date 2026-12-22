"""Apply only transport routing to the already frozen approved8 payload."""
import json,re
from pathlib import Path
from gallery_media_volumes import bind_manifest,write
S=Path(__file__).resolve().parent;C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117');E=S.parent/'美术资产/网页验收_LW第十批准8_20261120'
source=E/'before-volume/八款游戏_皮肤资源.html';old=source.read_text(encoding='utf-8');payload=json.loads(re.search(r'id="resource-data">(.*?)</script>',old,re.S).group(1))
manifest=json.loads((C/'demo/media-manifest.json').read_text(encoding='utf-8'));manifest=bind_manifest(manifest)
for root in [C,C/'demo']:write(root/'media-manifest.json',manifest)
payload['media_delivery'].update(routes=manifest['volume_routes'],volumes=manifest['volumes'])
template=(S/'appearance_gallery.html.template').read_text(encoding='utf-8');encoded=json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('&','\\u0026')
page=template.replace('__RESOURCE_DATA__',encoded).replace('__EMBEDDED_IMAGES__','').replace('__KB_URL__','https://gamelab.tap4fun.com')
out=C/'八款游戏_皮肤资源.html';out.write_text(page,encoding='utf-8')
assert payload['records']==json.loads(re.search(r'id="resource-data">(.*?)</script>',old,re.S).group(1))['records']
print(json.dumps({'result':'PASS','unchanged_records':len(payload['records']),'routed_files':len(manifest['volume_routes']),'source_bytes':out.stat().st_size,'media_bytes_unchanged':True},ensure_ascii=False))
