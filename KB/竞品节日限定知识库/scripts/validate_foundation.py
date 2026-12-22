"""Verify Christmas shop currency, variant separation and independent expiry rules."""
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from foundation_probe import BASE, load, language, flatten

OUT=Path(__file__).resolve().parent.parent/'Foundation'
lang=language()
items={r['id']:r for r in load('item')}
skins={r['id']:r for r in load('dress_up_main')}
shops={r['ShopId']:r for r in load('shop_main')}
groups={r['GoodsGroupId']:r for r in load('goods_group')}
goods=list(flatten(load('shop_goods')))
for shop_id, group_id, skin_group, chat_group in [(335201,33520101,335201101,335201102),(335202,33520201,335202101,335202102),(335203,33520301,335203101,335203102)]:
    assert shops[shop_id]['GoodsGroup']==[group_id]
    assert shops[shop_id]['ShopName']=='Christmas_2025_Shop_title'
    assert skin_group in groups[group_id]['ShopGoods'] and chat_group in groups[group_id]['ShopGoods']
    for gid,iid,cost in [(skin_group,34012051,8000),(chat_group,34060021,1500)]:
        row=[r for r in goods if r.get('GroupID')==gid and r.get('ItemId')==iid][0]
        assert row['Consume']==105300029 and row['ConsumeNum']==cost
        assert items[iid]['useParam1']==iid and skins[iid]['id']==iid
assert lang[items[105300029]['name']]=='甜蜜记忆'
assert lang[items[70001]['name']]=='外观币'
assert any(r.get('ItemId')==34012051 and r.get('Consume')==70001 and r.get('ConsumeNum')==5000 for r in goods)
assert '永久使用权限' in lang[items[34060021]['desc']]
assert skins[34012051]['DressType']==1 and skins[34060021]['DressType']==6
assert skins[34012051]['AllEffectFunc'][0]['BuffAllDesc']=='Appearance_buff_all_troop_attack_2'
assert skins[34012051]['AttrFunc'][0]['BuffUseDesc']=='Appearance_buff_attack_5'
monopoly=[r for r in load('activity_monopoly_main') if r['Id']==8690001][0]
assert monopoly['ContinuousCondition']==10 and monopoly['MonopolyBattlepassId']==8550016
detail=[r for r in flatten(load('festivals_activity_details')) if r.get('Activity_group_id')==86011005]
assert 8690001 in [r['Activitys_include_id'] for r in detail] and 8550016 in [r['Activitys_include_id'] for r in detail]
assert '10</color>圈' in lang['Christmas_2025_monopoly_rule'] and '连续5次' in lang['Christmas_2025_monopoly_rule']
assert '不会补发' in lang['Christmas_2025_login_BP_rule']
assert '邮件补发' in lang['Christmas_2025_monopoly_battlepass_rule']
sources=[]
for f in sorted(BASE.rglob('*.receipt.json')):
    r=json.loads(f.read_text(encoding='utf-8')); p=Path(r['output'])
    assert r['http']==200 and r['exit']==0 and p.stat().st_size==r['bytes_downloaded']
    sources.append({'file':str(p),'gamelab_url':'https://gamelab.tap4fun.com'+r['project_or_file'],'bytes':p.stat().st_size,'downloaded_at':r['at_end']})
(OUT/'source_manifest.json').write_text(json.dumps({'version':'1.1.197.247850 / base','sources':sources},ensure_ascii=False,indent=2),encoding='utf-8')
evidence={'shop335201':shops[335201],'group33520101':groups[33520101],'shop_goods':[r for r in goods if r.get('GroupID') in [335201101,335201102]],'skin':{k:skins[k] for k in [34012051,34060021]},'items':{k:items[k] for k in [34012051,34060021,105300029,70001]},'monopoly':monopoly,'festivals_details':detail,'rules':{k:lang[k] for k in ['Christmas_2025_monopoly_rule','Christmas_2025_login_BP_rule','Christmas_2025_monopoly_battlepass_rule','Christmas_2025_Shop_rule']}}
(OUT/'probe_evidence.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8')
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('foundation_flowers.py'))],check=True)
flowers=json.loads((OUT/'flowers_evidence.json').read_text(encoding='utf-8'))
result={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':flowers['result'],'source_files':len(sources),'source_bytes':sum(s['bytes'] for s in sources),'currency':105300029,'shop_costs':[8000,1500],'continuous_unlock_laps':10,'additional_cases':['情人节双榜与可再赠送的旗舰皮肤.md / flowers_evidence.json'],'limitations':['no live schedule or grants','gacha weights/pity unresolved','cash cost unknown','appearance-store refresh algorithm unknown']+flowers['limits']}
(OUT/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
