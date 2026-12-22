"""Verify 2026 Easter exchange and eight configured choices without assuming live reruns."""
import csv
import json
from datetime import datetime
from pathlib import Path

BASE=Path('D:/gamelab_cache/last_war/probe_20261116')
OUT=Path(__file__).resolve().parent.parent/'LastWar'
def rows(n):
    with (BASE/'tables'/(n+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def table(n):return {r['id']:r for r in rows(n)}
lang=json.loads((BASE/'lang/zh_CN.json').read_text(encoding='utf-8'))
acts=table('activity'); goods=table('goods'); reward=table('reward')
activity=acts['99197']
assert activity['tableInfo']=='activity_convert' and activity['tableInfoType']=='29'
assert activity['desc2']=='内网测试中' and activity['para1']=='2026-3-30-0-0-0'
shop=[r for r in rows('activity_convert') if r['type']=='29']
assert len(shop)==9
linked=[]
for rowid,cost,gid in [('430',999,'610203'),('431',499,'611031')]:
    row=next(r for r in shop if r['id']==rowid)
    assert json.loads(row['need_goods'])=={'654251':cost} and row['count']=='1'
    rw=reward[row['reward']]
    assert rw['item']==gid and rw['num']=='1'
    linked.append({'exchange':row,'reward':rw,'item':goods[gid]})
assert lang[goods['610203']['name']]=='惊喜疯兔（永久）'
assert '基地皮肤' in lang[goods['610203']['description']]
assert lang[goods['654251']['name']]=='2026复活节兑换券'
box=goods['611031']
assert lang[box['name']]=='基地特效自选宝箱Ⅳ' and '选择一种' in lang[box['description']]
choices=[part.split(',') for part in box['para1'].split('|')]
assert choices==[[i,'1'] for i in ['610195','610184','610179','610173','610159','610147','610155','200368']]
contents=[]
for item_id,num in choices:
    item=goods[item_id]; name=lang[item['name']]; desc=lang[item['description']]
    if item_id!='200368':
        assert '永久' in name and '基地特效' in desc
    else:assert name=='10000 钻石'
    contents.append({'item':item,'quantity':int(num),'name':name,'description':desc})
rule=lang['activity_desc_99197']
assert '兑换次数' in rule and '不能继续兑换' in rule and '无法在本活动页面内进行退回' in rule
assert '2026复活节兑换券*1 回收为通用加速1分钟*20' in rule
proof={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS',
       'version':'1.0.368 /1905/table40092','activity':activity,'shop_rows':shop,
       'exchange_chains':linked,'currency':goods['654251'],'currency_name':lang[goods['654251']['name']],
       'box_name':lang[box['name']],'box_description':lang[box['description']],
       'choices':contents,'shop_rule':rule,
       'limits':['historical test-marked static data, not actual live 2026 schedule or a rerun promise',
                 'one configured selection, not all seven effects plus diamonds simultaneously; opening execution and duplicate handling untested',
                 'appearance identity/permanence from explicit item descriptions; para1/linked_item target entity table not independently resolved',
                 'same numeric 499 as Christmas is a different currency/product composition, not a cash discount or common purchasing power',
                 'source text points to Lucky Eggs/gifts, no complete income, expected cash cost or free eligibility proof',
                 '2025 activity99144 UGC egg table is not silently bound to 2026 activity99197']}
(OUT/'easter_choice_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':'PASS','base_skin_cost':999,'choice_box_cost':499,'choice_count':8,'permanent_base_effect_choices':7,'currency':'654251','live_verified':False},ensure_ascii=False))
