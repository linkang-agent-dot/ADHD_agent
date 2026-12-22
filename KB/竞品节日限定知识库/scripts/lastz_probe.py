"""Read Last Z Santa/skin config without dumping visual resource fields."""
import csv
import json
import re
from pathlib import Path

ROOT = Path('D:/gamelab_cache/lastz/probe_20261116')
lang = json.loads((ROOT / 'lang/zh_CN.json').read_text(encoding='utf-8'))
print('LANG_SHAPE', type(lang).__name__, list(lang)[:4] if isinstance(lang, dict) else len(lang))
assert isinstance(lang, dict)
print('LANG_SAMPLE_VALUE', repr(next(iter(lang.values())))[:200])


def text(key):
    value = lang.get(str(key))
    return value if isinstance(value, str) else None


def rows(name):
    with (ROOT / 'tables' / name).open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle))


def take(row, fields):
    return {k: row[k] for k in fields if row.get(k)}


panel = next(r for r in rows('activity_panel.csv') if r['id'] == '498000')
print('SANTA_PANEL', json.dumps(take(panel, ['id', 'type', 'name', 'desc_info', 'story', 'needMainCityLevel', 'reward_goods', 'para1', 'para2', 'para3', 'para4', 'para5', 'para6', 'para7', 'para8']), ensure_ascii=False))
print('SANTA_PANEL_TEXT', json.dumps({k: text(panel[k]) for k in ('name', 'story') if panel.get(k)}, ensure_ascii=False))
goods = {r['id']: r for r in rows('goods.csv')}
selected_goods = {}
helper_ids = [r['goods_id'] for r in rows('activity_santa_animals.csv')]
for key in helper_ids + ['241631', '241644', '222301', '222303']:
    row = goods.get(key)
    if row:
        selected_goods[key] = take(row, ['id', 'type', 'name', 'description', 'para1', 'para2', 'para3', 'use_limit', 'use'])
        selected_goods[key]['name_text'] = text(row['name'])
        selected_goods[key]['desc_text'] = text(row['description'])
print('SANTA_GOODS', json.dumps(selected_goods, ensure_ascii=False, indent=2))
print('SANTA_RULE_KEYS', json.dumps({key: text(key) for key in ('914017', '914018', '914019', '914020', '914021', '914022', '914023', '914024', '914025', '914026', '914027', '914028')}, ensure_ascii=False, indent=2))
skins = []
for row in rows('aps_new_heros_skin.csv'):
    name = text(row['skin_name'])
    if name and re.search('圣诞|万圣|新春|情人|周年|夏日|冬日', name):
        skins.append(take(row, ['id', 'hero_id', 'skin_name', 'unlock_type', 'unlock_para', 'shop_id', 'unlock_para2']) | {'name_text': name})
print('HOLIDAY_THEME_SKINS', json.dumps(skins, ensure_ascii=False, indent=2))
config = rows('activity_santa_stage_config.csv')
print('STAGE_CONFIG', json.dumps([take(r, ['id', 'activity_id', 'afk_group', 'reward_group', 'upgrade_group', 'anticheat_group', 'finish_check', 'default_hero']) for r in config], ensure_ascii=False, indent=2))
OUT = Path(__file__).resolve().parent.parent / 'LastZ'
OUT.mkdir(exist_ok=True)
shop = next(r for r in rows('aps_new_heros_skin_shop.csv') if r['id'] == '1001001')
print('CHRISTMAS_SKIN_SHOP', json.dumps(shop, ensure_ascii=False))
(OUT / 'probe_evidence.json').write_text(json.dumps({'panel': panel, 'story_text': text(panel['story']), 'goods': selected_goods, 'theme_skins': skins, 'shop': shop}, ensure_ascii=False, indent=2), encoding='utf-8')
