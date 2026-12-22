"""Match configured SS appearance keys to the actual raw bundle container index."""
import json,re
from pathlib import Path
from collections import defaultdict,Counter
from collect_eight_game_assets import CACHE,ROOT,get
def canonical(s):return str(s).replace('\\','/').rsplit('/',1)[-1].rsplit('.',1)[0].lower()
data=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))
containers=json.loads((CACHE/'State_of_Survival/missing_media_boundary/source_containers.json').read_text(encoding='utf-8'))
meta=json.loads((CACHE/'State_of_Survival/missing_media_boundary/source_bundles_meta.json').read_text(encoding='utf-8'))
lookup=defaultdict(list)
for name,value in containers.items():lookup[canonical(name)].append((name,value))
matches=[];models=[]
for r in data['records']:
    if r.get('project')!='State_of_Survival' or not r.get('skin_id'):continue
    found=[{'container':name,**value} for key in r.get('image_keys',[]) for name,value in lookup.get(canonical(key),[]) if str(value.get('type','')).lower() in ['png','jpg','jpeg','tga','sprite','texture2d']]
    if found:matches.append({'key':r['key'],'name':r['name'],'kind':r['kind'],'images':found})
    other=[name for key in r.get('resource_keys',{}).values() for name,value in lookup.get(canonical(key),[])]
    if other:models.append({'key':r['key'],'name':r['name'],'containers':other[:3]})
bundles={img['bundle'] for r in matches for img in r['images']}
result={'container_total':len(containers),'bundle_total':len(meta),'exact_image_records':len(matches),
        'kinds':dict(Counter(r['kind'] for r in matches)),'bundle_bytes':sum(meta[b]['size'] for b in bundles),
        'model_records':len(models),'matches':matches,'models':models}
(CACHE/'State_of_Survival/missing_media_boundary/exact_appearance_matches.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k not in ['matches','models']},ensure_ascii=False))
print(json.dumps({'sample':matches[:3],'model_sample':models[:2]},ensure_ascii=False)[:3500])
