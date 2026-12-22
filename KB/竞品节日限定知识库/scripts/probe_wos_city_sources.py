"""Probe ten exact indexed city roots; empty samples never count as static."""
import json,hashlib,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from collect_eight_game_assets import get,ROOT
source=ROOT/'美术资产/主城皮肤_批次_20261119/WOS/batch.json'
d=json.loads(source.read_text(encoding='utf-8'));selected=[];seen=set()
for r in d['records']:
    refs=[x for x in r.get('exact_reference_lookups',[]) if x['field']=='module_id' and x['logical_asset'].startswith('scene_world_building_') and x['raw_url']]
    if not refs or refs[0]['raw_url'] in seen:continue
    seen.add(refs[0]['raw_url']);selected.append((r,refs[0]))
    if len(selected)==10:break
def one(item):
    r,ref=item;p=get('wos','download','city_audit/source/'+Path(ref['index_match']['path']).name,parse=False,url=ref['raw_url'])
    raw=p.read_bytes()
    return {'id':r['id'],'name':r['name'],'source':str(p),'sha256':hashlib.sha256(raw).hexdigest(),'actual_bytes':len(raw),
        'expected':ref['index_match'],'logical_asset':ref['logical_asset'],'size_match':len(raw)==ref['index_match']['size'],
        'header_hex':raw[:40].hex(),'has_dynamic':'未确定','reason':'需取得有效原prefab/正常客户端，不从空壳作动静推断'}
with ThreadPoolExecutor(max_workers=3) as pool:rows=list(pool.map(one,selected))
out=source.parent/'原源10款复查.json';out.write_text(json.dumps({'records':rows,'qualified':0,'shared_gallery_modified':False},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'tested':len(rows),'size_matched':sum(r['size_match'] for r in rows),'results':[{'id':r['id'],'bytes':r['actual_bytes'],'expected':r['expected']['size']} for r in rows],'output':str(out)},ensure_ascii=False))
