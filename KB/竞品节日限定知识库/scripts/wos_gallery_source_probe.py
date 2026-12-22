"""Print selected directory names and preserve exact skin identity near the gallery case."""
import json
import re
from pathlib import Path
from wos_art_probe import BASE, rows

CACHE = BASE.parent
catalog = json.loads((CACHE/'wos_134_tables.json').read_text(encoding='utf-8'))
print(json.dumps({'tables':[x['name'] for x in catalog['items'] if any(k in x['name'] for k in ['dailytask','easter','exchange','passcheck'])]},ensure_ascii=False))
lang = {r['key']:r['text'] for r in rows('lang_zh_cn.csv')}
skin = next(r for r in rows('skin_config.csv') if r['id']=='6000530')
resource = next(r for r in rows('skin_resources.csv') if r['id']==skin['id'])
items = [r for r in rows('item_config.csv') if r['id'] in ['302656','302657','302658','302659']]
for r in items:
    r['resolved_name'] = lang.get(r['name'],r['name'])
manifest = json.loads((CACHE/'wos_134_index/assets_1.34.19.json').read_text(encoding='utf-8'))
print(json.dumps({'manifest_type':type(manifest).__name__,'first_keys':list(manifest)[:3]},ensure_ascii=False))
keys = [resource[k] for k in ['module_id','furnace_module_id','law_module_id'] if resource[k]]
patterns = [re.compile(r'(?<![a-z0-9])'+re.escape(k.lower())+r'(?![a-z0-9])') for k in keys]
refs = {k:v for k,v in manifest.items() if any(p.search(k.lower()) for p in patterns)}
payload = {'skin':skin,'resource':resource,'name':lang.get(resource['skin_name']),'items':items,'bundle_manifest':refs,
           'scope':'Same raw_1.34.19 configuration; video appearance is a separate sample, no binary/version binding.'}
(CACHE/'wos_gallery_city_identity.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(payload,ensure_ascii=False))
