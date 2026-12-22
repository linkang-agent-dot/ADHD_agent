"""Find exact original world-emote prefab and skeleton entries, not their item icons."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
base=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\last_asylum/city_presentation/original_index')
containers=json.loads((base/'containers.json').read_text(encoding='utf-8'));meta=json.loads((base/'bundles_meta.json').read_text(encoding='utf-8'))
targets=['w_nanzhu','w_nanzhu_2','w_emo_xiliya_zan','w_emo_xiliya_songhua','w_emo_yase_chiji','w_emo_xiliya_queen','w_emo_xiliya_ganbei','w_emo_luoli_daoyao']
rows=[]
for key,entry in containers.items():
    stem=Path(key).stem.lower()
    if stem not in targets and not any(key.lower().endswith(n+'.skel.bytes') for n in ['emo_xiliya_zan','emo_xiliya_songhua','emo_xiliya_ganbei','emo_xiliya_queen']):continue
    row={'asset':key,'bundle':entry['bundle'],'path_id':str(entry['pathId']),'type':entry.get('type'),'size':meta[entry['bundle']]['size']}
    rows.append(row)
p=ROOT/'美术资产/LA_地图表情_原世界资源入口_20261119.json';p.write_text(json.dumps({'scope':'Exact original containers only; package data version does not prove current activation or ownership','rows':rows},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'rows':rows,'output':str(p)},ensure_ascii=False)[:4400])
