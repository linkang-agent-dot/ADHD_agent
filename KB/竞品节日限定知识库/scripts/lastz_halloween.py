"""Verify Last Z's own Halloween prices/limits; cross-game similarity is not evidence."""
import csv
import json
from datetime import datetime
from pathlib import Path

BASE=Path('D:/gamelab_cache/lastz/probe_20261116')
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'LastZ'
def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def table(name):return {r['id']:r for r in read(BASE/'tables'/name)}
lang=json.loads((BASE/'lang/zh_CN.json').read_text(encoding='utf-8'))
panel=table('activity_panel.csv'); goods=table('goods.csv'); shop=table('aps_shop.csv')
skins=table('aps_new_heros_skin.csv'); deco=table('decoration.csv')
assert panel['499001']['para1']=='241620' and panel['499004']['para1']=='241621'
assert panel['499001']['needMainCityLevel']=='10'
assert lang[goods['241621']['name']]=='万圣币'
group=[r for r in shop.values() if r['activity_id']=='499004']
assert len(group)==18 and all(r['currency']=='2;241621' for r in group)
expected={'400070':('241140','12000','1'),'400071':('222317','1000','1'),
    '400072':('242503','1000','1'),'400073':('244036','600','1'),
    '400074':('243118','480','1'),'400078':('243118','600','10')}
for sid,(gid,price,limit) in expected.items():
    assert (shop[sid]['goods'],shop[sid]['currency_num'],shop[sid]['cycle_times'])==(gid,price,limit)
assert goods['241140']['para1']=='10020' and '永久' in lang[goods['241140']['name']]
assert deco['10020']['type']=='1' and deco['10020']['para_gain']=='241140;0'
assert deco['10020']['upgrade_id']=='10027'
assert deco['10027']['level']=='2' and deco['10027']['para_gain']=='241146;0'
assert deco['10027']['item']=='241000;20'
assert '梦魇巨龙' in lang[goods['241000']['description']]
assert '炼狱巨龙' in lang[goods['241146']['name']] and '梦魇巨龙' in lang[goods['241146']['description']]
assert goods['222317']['para1']=='1605' and skins['1605']['unlock_para']=='222317'
assert skins['1605']['hero_id']=='21001' and '斯嘉丽' in lang[goods['222317']['description']]
assert goods['244036']['para1']=='20031' and deco['20031']['type']=='2'
assert goods['242503']['para1']=='80004' and deco['80004']['type']=='8'
other_manifest=json.loads((ROOT/'LastHuman/source_manifest.json').read_text(encoding='utf-8'))
other_source=next(r for r in other_manifest['sources'] if Path(r['file']).name=='shop.csv')
other_rows={r['id']:r for r in read(Path(other_source['file']))}
assert other_rows['400073']['currency_num']=='500' and other_rows['400078']['cycle_times']=='20'
proof={'version':'1.250.728 / datatable2408','activities':[panel[x] for x in ['499001','499003','499004']],
    'shop_rows':group,'goods':[{**goods[x],'CN_name':lang.get(goods[x]['name']),
        'CN_description':lang.get(goods[x]['description'])} for x in ['241140','222317','242503','244036','243118','241621','241000','241146']],
    'hero_skin':skins['1605'],'decoration_rows':[deco[x] for x in ['10020','10027','20031','80004']],
    'rules':{k:lang.get(k) for k in ['494134','494142']},
    'comparison':{'other_game':'Last Human2.50.15/table252','source':other_source,
        'own_frame_cost':600,'other_frame_cost':500,'own_regular_cauldron_limit':10,'other_regular_cauldron_limit':20},
    'limits':['no live schedule, event occurrence count, USD conversion or expected cost',
        'cycle7 time meaning not decoded; retained as raw enum',
        'ghost type8 category, cauldron entity and skin-upgrade execution/cost semantics not fully reconstructed',
        '241146 name/description mismatch retained, not auto-corrected']}
(OUT/'halloween_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
result={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS',
    'checks':['own panel->currency->18 shop rows->goods->base/hero/frame entities',
        'six key prices/limits verified, including600 frame and10 regular cauldron purchases',
        'base10020->upgrade10027 reference and241146 text mismatch retained',
        'Last Human comparison freshly read from its own manifest source'],
    'limits':proof['limits']}
(OUT/'halloween_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
