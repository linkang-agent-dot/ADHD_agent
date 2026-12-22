"""Bounded inspection of the corrected 1.12.11 snapshot; no remote access."""
import json
import sys
from pathlib import Path

BASE = Path('D:/gamelab_cache/kinshot/probe_20261116/corrected')

def load(name):
    filename = 'game_languages_local_zh_cn.json' if name == 'lang' else f'game_config_default_{name}.json'
    return json.loads((BASE / filename).read_text(encoding='utf-8'))

def show(label, value, limit=1800):
    print(label, json.dumps(value, ensure_ascii=False)[:limit])

def rows(data):
    return list(data.items()) if isinstance(data, dict) else [(f'index:{i}', row) for i, row in enumerate(data)]

if __name__ == '__main__':
    lang = load('lang')
    if len(sys.argv) > 1 and sys.argv[1] == 'chain':
        items = load('item_config')
        for item_id in ['302540', '302539', '306510']:
            row = items[item_id]
            show('ITEM ' + item_id, row)
            for field in ['name', 'desc']:
                for key in str(row.get(field, '')).split('||'):
                    if key in lang:
                        show(key, lang[key])
        for key in ['190499', '190999']:
            show('PAY ' + key, load('payment_config')[key])
        for key, row in rows(load('skin_config')):
            if '30254' in str(row) or '302539' in str(row):
                show('SKIN ' + key, row)
        for row in load('thanksgiving_cook_faq'):
            for key in row['string']:
                show(key, lang.get(key, 'MISSING'), 4000)
        for key in ['thanksgiving_bp_ui_01', 'thanksgiving_bp_ui_02', 'thanksgiving_bp_ui_03']:
            show(key, lang.get(key, 'MISSING'), 3500)
        sys.exit(0)
    show('language shape', [type(lang).__name__, len(lang), list(lang)[:2]])
    for name in ['thanksgivingday_config', 'thanksgiving_bp_config', 'thanksgiving_bp_gear', 'thanksgiving_cook_faq', 'thanksgiving_feast_config', 'thanksgiving_feast']:
        show(name, load(name), 2400)
    for name in ['thanksgivingday_sign', 'thanksgiving_bp_reward', 'item_config', 'skin_config', 'payment_config']:
        data = load(name)
        show(name + ' shape', [type(data).__name__, len(data), rows(data)[:1]])
    for k, v in lang.items():
        if 'thanksgiving' in k and ('规则' in str(v) or '活动简介' in str(v) or '感恩' in str(v)):
            show(k, v, 2500)
    rewards = load('thanksgiving_bp_reward')
    for k, row in rows(rewards):
        if any(x in str(row) for x in ('3025', '3065', '6000')):
            show('BP ' + k, row, 1300)
