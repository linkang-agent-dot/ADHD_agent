"""Inspect the Halloween defense event and resolve its preview goods in Dark War."""
import csv
import json
import re
from pathlib import Path

ROOT = Path('D:/gamelab_cache/dark_war_survival/probe_20261116')
lang = json.loads((ROOT / 'lang/ChineseSimplified.json').read_text(encoding='utf-8'))
assert isinstance(lang, dict)


def rows(name):
    with (ROOT / 'tables' / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def txt(value):
    return lang.get(str(value)) if value else None


def subset(row, fields):
    return {k: row[k] for k in fields if row.get(k)}


goods = {r['id']: r for r in rows('goods.csv')}
panels = []
for r in rows('activity_panel.csv'):
    descriptions = {k: txt(r.get(k)) for k in ('name', 'story', 'desc_info')}
    if any(isinstance(v, str) and re.search('万圣|猛鬼|惊魂|恐怖|梦魇', v) for v in descriptions.values()):
        panels.append(subset(r, ['id', 'type', 'name', 'story', 'desc_info', 'para1', 'para2', 'para3', 'para4', 'para5', 'needMainCityLevel']) | {'text': descriptions})
normal, challenge = rows('halloween_progression_normal.csv'), rows('halloween_progression_challenge.csv')
ids = sorted({str(item[0]) for r in normal + challenge for item in json.loads(r['reward_show'])})
preview_goods = {}
for gid in ids + ['351109', '241656', '241653']:
    g = goods.get(gid)
    preview_goods[gid] = (subset(g, ['id', 'name', 'description', 'type', 'para1', 'para2', 'use_limit']) |
                          {'name_text': txt(g.get('name')), 'desc_text': txt(g.get('description'))}) if g else {'unresolved': True}
buildings = rows('halloween_building.csv')
building_examples = [subset(r, ['id', 'name', 'quality', 'type', 'type_para', 'group', 'level', 'cost_consume', 'construction_limit', 'upgrade_need', 'desc']) |
                     {'name_text': txt(r.get('name')), 'desc_text': txt(r.get('desc'))} for r in buildings[:5]]
levels = rows('halloween_level.csv')
result = {'panels': panels, 'normal': normal, 'challenge': challenge, 'preview_goods': preview_goods,
          'level_count': len(levels), 'level_samples': [subset(r, ['id', 'room', 'participate_npc', 'monster_id', 'monster_spawn_delay', 'monster_start_delay', 'init_countdown_time', 'win_condition', 'win_condition_param', 'resource_show', 'buildable_buildings']) for r in levels[:3]],
          'building_count': len(buildings), 'building_examples': building_examples}
decorations = {r['id']: r for r in rows('decoration.csv')}
selected_decoration = []
for gid in ('351109', '351110'):
    g = goods.get(gid)
    if g and g.get('para1') in decorations:
        d = decorations[g['para1']]
        selected_decoration.append({k: v for k, v in d.items() if v and not re.search('icon|pic|model|effect|prefab|image|sound', k, re.I)} |
                                   {'name_text': txt(d.get('name')), 'desc_text': txt(d.get('description'))})
result['decorations'] = selected_decoration
OUT = Path(__file__).resolve().parent.parent / 'DarkWar'
OUT.mkdir(exist_ok=True)
(OUT / 'probe_evidence.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print('TARGET_PANELS', json.dumps([p for p in panels if p['id'] in ('345100', '620001', '620002')], ensure_ascii=False, indent=2))
print('THEME_REWARDS', json.dumps({k: preview_goods[k] for k in ('351109', '351110', '241656', '241653')}, ensure_ascii=False, indent=2))
print('DECORATIONS', json.dumps(selected_decoration, ensure_ascii=False, indent=2))
