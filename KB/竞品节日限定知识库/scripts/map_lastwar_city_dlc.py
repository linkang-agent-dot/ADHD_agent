"""Map exact configured city prefab roots through original XAsset INI path IDs."""
import json,csv,hashlib
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parent.parent
BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119')
manifest=BASE/'gameres';section='';dirs={};paths={};bundles={};by_path={}
for line in manifest.read_text(encoding='utf-8').splitlines():
    if line.startswith('['):section=line;continue
    if not line:continue
    p=next(csv.reader([line]))
    if section=='[Directories]':dirs[int(p[0])]=p[1]
    elif section=='[Paths]':paths[int(p[0])]=dirs[int(p[1])]+'/'+p[2]
    elif section=='[Bundles]':
        bid=int(p[0]);bundles[bid]={'id':bid,'name':p[1],'crc':int(p[2]),'size':int(p[3]),'path_ids':[int(x) for x in p[4].split('|') if x],
            'dependencies':[int(x) for x in p[5].split('|') if x],'raw_fields':p}
        for pid in bundles[bid]['path_ids']:by_path.setdefault(paths[pid].lower(),[]).append(bid)
source=ROOT/'美术资产/主城皮肤_批次_20261119/LastWar/batch.json'
rows=[]
for r in json.loads(source.read_text(encoding='utf-8'))['records']:
    if not r['missing_roots']:continue
    field,model=r['selected_original_roots'][0]
    suffix='/'+model.lower()+'.prefab'
    matched=[p for p in by_path if p.endswith(suffix)]
    rows.append({'id':r['id'],'key':r['key'],'name':r['name'],'field':field,'configured_root':model,
        'manifest_paths':matched,'bundles':[bundles[b] for p in matched for b in by_path[p]]})
report={'source':str(source),'manifest':str(manifest),'manifest_sha256':hashlib.sha256(manifest.read_bytes()).hexdigest(),
        'stats':dict(Counter(len(r['manifest_paths']) for r in rows)),'records':rows,'bundle_index':bundles}
(BASE/'city_root_dlc_map.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'stats':report['stats'],'roots':len(rows),'first10':[{'id':r['id'],'name':r['name'],'bundles':[{'name':b['name'],'size':b['size']} for b in r['bundles']]} for r in rows[:10]]},ensure_ascii=False))
