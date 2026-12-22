"""Resolve a legacy FiveOne-named box using actual 16-row choice config."""
import csv
import json
from collections import Counter
from datetime import datetime
from pathlib import Path

BASE=Path('D:/gamelab_cache/puzzles_and_chaos/probe_20261116')
OUT=Path(__file__).resolve().parent.parent/'PuzzlesAndChaos'
def rows(name):
    with (BASE/'tables'/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
items={r['id']:r for r in rows('Item')};drops={r['id']:r for r in rows('DropInfo')}
box_id='item_activity_black_optional_183_Dec25';box=items[box_id]
lang=json.loads((BASE/'lang/zh_cn.json').read_text(encoding='utf-8'))
choice=[r for r in rows('CanChooseBoxItem') if r['itemId']==box_id]
assert len(choice)==16 and box['typeSub']=='boxBlackFiveOne'
assert '选择一项奖励' in lang[box['description']]
assert lang[box['name']]=='自选奖励'
preview=json.loads(box['preview'])
assert len(preview)==16
assert {r['id'] for r in choice}==set(map(str,range(52124,52140)))
entities=rows('MapSkinInfo');result=[];gaps=[]
for row in choice:
    reward=json.loads(row['reward']);assert len(reward)==1
    reward=reward[0];assert reward['type']==99 and int(reward['count'])==1
    item=items[reward['id']];name=lang[item['name']]
    assert '永久' in name
    matched=[]
    for entity in entities:
        unlock=json.loads(entity['unlockItem'] or '[]')
        if isinstance(unlock,list) and any(z.get('id')==item['id'] for z in unlock):matched.append(entity)
    if len(matched)!=1:gaps.append({'item':item['id'],'entity_matches':len(matched)})
    result.append({'choice':row,'item':item,'name_zh':name,'entities':matched})
assert [r['item']['id'] for r in result]==[r['id'] for r in preview]
types=dict(Counter(r['item']['typeSub'] for r in result));assert types=={'hqSkin':3,'atmosphereSkin':3,'moveSkin':10}
assert not {'item_Skin_hqSkin_monster_Dec24_9999d','item_CitySkin_Permanent_Shop_Dec25'} & {r['item']['id'] for r in result}
assert json.loads(drops['360066001']['reward'])[0]['id']==box_id
source_box=items['item_activity_black_3_183_Dec25']
assert source_box['times']=='50' and source_box['graranteesDropid']=='360066001'
assert 'Config.CanChooseBoxItem' in (BASE/'code/ItemData.lua').read_text(encoding='utf-8')
proof={'at':datetime.now().astimezone().isoformat(timespec='seconds'),
    'result':'PASS' if not gaps else 'PASS_WITH_GAPS','version':'1.103.00/322/V202610221121',
    'source_box':source_box,'pity_reward':drops['360066001'],'choice_box':box,
    'box_name_zh':lang[box['name']],'box_description_zh':lang[box['description']],'choices':result,'types':types,'gaps':gaps,
    'limits':['choice table and matching preview prove declared 16 options; no server selection/award performed',
        'FiveOne type label is not the option count; not every castle skin is in this box',
        'source box price/availability, pity reset and shared counters remain unknown',
        'item name says permanent; no broader exclusivity, never-rerun or current schedule claim']}
(OUT/'choice_box_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':proof['result'],'options':len(result),'types':types,
    'entity_refs_resolved':sum(len(r['entities']) for r in result),'gaps':gaps},ensure_ascii=False))
