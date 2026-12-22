"""Merge numeric and Chinese overlays by _key, preserving blank numeric defaults."""
import csv
import json
from pathlib import Path

ROOT = Path('D:/gamelab_cache/puzzles_and_survival/probe_20261116')
OUT = Path(__file__).resolve().parent.parent / 'PuzzlesAndSurvival'
OUT.mkdir(exist_ok=True)


def rows(name):
    with (ROOT / 'tables' / (name + '.csv')).open(encoding='utf-8-sig', newline='') as h:
        result = list(csv.DictReader(h))
    overlay = ROOT / 'text' / (name + '.csv')
    if overlay.exists():
        with overlay.open(encoding='utf-8-sig', newline='') as h:
            texts = {r['_key']: r for r in csv.DictReader(h)}
        for r in result:
            r.update({k: v for k, v in texts.get(r['_key'], {}).items() if v != ''})
    return result


if __name__ == '__main__':
    data = {n: rows(n) for n in ['christmasbox', 'christmasboxact', 'christmasboxreward', 'festivaldecoratebase', 'christmasbanquetact', 'christmasbanquetitem', 'christmasbanquetlevel']}
    items = {r['id']: r for r in rows('item')}
    selected = {}
    for group in ['christmasboxreward', 'christmasbanquetlevel']:
        for r in data[group]:
            for field in ['rewardStr', 'highGiftCrit', 'normalGiftCrit', 'rewardsEnd']:
                if r.get(field):
                    for reward in json.loads(r[field]):
                        item = items.get(str(reward.get('id')))
                        if item and any(word in json.dumps(item, ensure_ascii=False) for word in ['圣诞', '永久', '皮肤', '装扮', '外观']):
                            selected.setdefault(group, []).append({'row': r['id'], 'boxId': r.get('boxId'), 'day': r.get('day'), 'field': field, 'reward': reward, 'item': item})
    data['limited_candidates'] = selected
    (OUT / 'probe_evidence.json').write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    print('TABLE_COUNTS', {n: len(v) for n, v in data.items()})
    print('LIMITED_CANDIDATES', {n: len(v) for n, v in selected.items()})
