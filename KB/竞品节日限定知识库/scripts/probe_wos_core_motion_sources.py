"""Bounded source discovery in existing WOS materialized directories; no media download."""
import json
from pathlib import Path
from datetime import datetime
from collect_eight_game_assets import get,CACHE,ROOT
records=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records']
skins=[r for r in records if r.get('project')=='wos' and r['kind']=='主城外观']
manifest_path=Path(r'D:\gamelab_cache\art_inventory_20261117\wos_134_index\assets_1.34.19.json')
manifest=json.loads(manifest_path.read_text(encoding='utf-8'))
directories={name:get('wos','entries','core_motion_source_20261119/'+name.replace('/','_')+'.json',path=name) for name in ['motion_effects','motion_recordings','index','raw']}
matches=[]
container_path=CACHE/'wos/core_motion_source_20261119/containers.json'
containers=json.loads(container_path.read_text(encoding='utf-8'))
container_matches=[]
for r in skins:
    keys={str(v).lower() for v in r.get('resource_keys',{}).values() if v}
    # Exact path segments/stems only; no name-based appearance inference.
    hits={k:v for k,v in manifest.items() if any(part.lower().split('.')[0] in keys for part in k.replace('\\','/').split('/'))}
    if hits:matches.append({'key':r['key'],'name':r['name'],'resource_keys':r['resource_keys'],'manifest_matches':hits})
    exact={k:v for k,v in containers.items() if Path(k.replace('\\','/')).stem.lower() in keys}
    if exact:container_matches.append({'key':r['key'],'name':r['name'],'resource_keys':r['resource_keys'],'containers':exact})
data={'at':datetime.now().astimezone().isoformat(),'game':'WOS','source_version':'raw_1.34.19 isolated configuration/index; not bound to cached client1.33.9/304','city_configurations':len(skins),'manifest_source':str(manifest_path),'manifest_type':type(manifest).__name__,'manifest_entries':len(manifest),'matched_configurations':len(matches),'matches':matches,'directories':directories,'limits':'Directory/manifest discovery only. No animation or appearance accepted, no APK/large media/Unity/device use. Missing category mapping is not absence of feature.'}
data.update(container_source=str(container_path),container_entries=len(containers),exact_container_configurations=len(container_matches),exact_container_matches=container_matches,source_category_gaps=['当前skin_type未精确归入独立行军特效/地图表情，未用行军皮肤或聊天类型补数'])
out=ROOT/'美术资产/WOS_核心三类_动态来源续查_20261119.json';out.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'matched_configurations':len(matches),'directory_items':{k:[r['name'] for r in v['items']] for k,v in directories.items()},'match_sample':matches[:2],'out':str(out)},ensure_ascii=False)[:6000])
