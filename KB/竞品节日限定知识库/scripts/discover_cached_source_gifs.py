"""Find exact config-name matches in cached catalogues, without fetching packages."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
def stem(v):return str(v).replace('\\','/').rsplit('/',1)[-1].removesuffix('.prefab').lower()
records=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records']
result=[]
for project in dict.fromkeys(r['project'] for r in records if r.get('project')):
    directory=CACHE/project/'vfx'
    items={}
    for p in directory.glob('catalog_p*.json'):
        data=json.loads(p.read_text(encoding='utf-8'))
        for item in data.get('items',[]):items[item['id']]=item
    for r in records:
        if r.get('project')!=project:continue
        wanted={stem(v) for v in r.get('resource_keys',{}).values() if v}
        matches=[a for a in items.values() if stem(a['name']) in wanted]
        for a in matches:
            result.append(dict(key=r['key'],name=r['name'],kind=r['kind'],project=project,asset_id=a['id'],asset_name=a['name'],preview=a.get('preview'),problems=a.get('problems')))
        for a in r.get('model_assets',[]):
            if a.get('preview') and str(a['preview']).lower().endswith('.gif'):
                result.append(dict(key=r['key'],name=r['name'],kind=r['kind'],project=project,asset_id=a['id'],asset_name=a['name'],preview=a['preview'],model=True))
out=ROOT/'美术资产/缓存源动图精确匹配_20261119.json'
out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'matches':len(result),'by_game':{p:sum(x['project']==p for x in result) for p in dict.fromkeys(x['project'] for x in result)},'candidates':result[:15],'output':str(out)},ensure_ascii=False))
