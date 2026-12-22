"""Resolve SS anniversary's three similarly named choice boxes using explicit refs."""
import csv
import json
from datetime import datetime
from pathlib import Path

BASE=Path('D:/gamelab_cache/State_of_Survival/probe_20261116/tables')
OUT=Path(__file__).resolve().parent.parent/'StateOfSurvival'
def rows(name):
    with (BASE/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def table(name,key='InternalId'):return {r[key]:r for r in rows(name)}
meta=json.loads((BASE/'meta.json').read_text(encoding='utf-8'))
assert meta['tables']['new_decoration']['refs']['ReqUnlock']=='ItemlistConfig'
assert meta['tables']['new_decoration']['refs']['Decoration']=='BuildingsDecorationConfig'
items=table('itemlist');by_name=table('itemlist','Id');buildings=table('buildings_decoration')
decorations=rows('new_decoration');suit=table('activity_festival_navigation_decoration_suit')['281000046']
rewards=table('activity_festival_navigation_decoration_suit_reward')
milestones={str(rewards[str(r)]['Num']):rewards[str(r)] for r in json.loads(suit['ChestReward'])}
boxes=[];gaps=[]
for box_id,threshold in [('224870','2'),('224871','3'),('224872','5')]:
    box=items[box_id]
    assert box['Type']=='chest_choice' and '任意选择一个' in box['Description_zh']
    assert json.loads(milestones[threshold]['RewardItem'])==[{'i_id':int(box_id),'num':1}]
    choices=[]
    for text in box['Para1'].split(','):
        symbolic,count=text.rsplit('|',1);item=by_name[symbolic];assert count=='1'
        assert item['Type']=='new_decoration'
        matches=[r for r in decorations if r['ReqUnlock']==item['InternalId']]
        entities=[buildings[r['Decoration']] for r in matches]
        if len(matches)!=1:gaps.append({'item':item['InternalId'],'entity_count':len(matches)})
        for entity in entities:assert entity['Id']==item['Para1']
        choices.append({'item':item,'count':1,'new_decoration':matches,'building':entities})
    assert len(choices)==12
    boxes.append({'box':box,'milestone':milestones[threshold],'choices':choices})
all_ids=[c['item']['InternalId'] for b in boxes for c in b['choices']]
proof={'at':datetime.now().astimezone().isoformat(timespec='seconds'),
    'result':'PASS' if not gaps else 'PASS_WITH_GAPS','version':'1.27.200 /5155/config1793005693',
    'boxes':boxes,'choice_entries':len(all_ids),'distinct_item_ids':len(set(all_ids)),'gaps':gaps,
    'limits':['one choice per box, not all twelve rewards; no server claim performed',
        'client item choice list and acquisition chain; no actual current rerun or never-rerun claim',
        'building permits can unlock or upgrade per text; no universal permanent-duration inference',
        'anniversary original seven-component acquisition cost and temporary-item collection count still unresolved']}
(OUT/'choice_boxes_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
summary={'result':proof['result'],'boxes':len(boxes),'entries':len(all_ids),'distinct':len(set(all_ids)),
    'resolved_building_refs':sum(len(c['building']) for b in boxes for c in b['choices']),'gaps':gaps}
print(json.dumps(summary,ensure_ascii=False))
