"""Bounded field decoding for Lords Mobile 2.208 snapshot."""
import csv
import json
from pathlib import Path

BASE = Path('D:/gamelab_cache/Lords_Mobile/probe_20261116')

def rows(name):
    with (BASE / 'tables' / f'{name}.csv').open(encoding='utf-8-sig', newline='') as h:
        return list(csv.DictReader(h))

def table(name):
    result = rows(name)
    key = next(k for k in ['ID', 'id', 'Order'] if k in result[0])
    return {r[key]: r for r in result}

def language():
    # Config TextID -> StringTable2 row -> actual StringTable text.
    with (BASE / 'lang/text_by_id_en.csv').open(encoding='utf-8-sig', newline='') as h:
        return {r['text_id']: r['text'] for r in csv.DictReader(h)}

def show(label, value, limit=1800):
    print(label, json.dumps(value, ensure_ascii=False)[:limit])

if __name__ == '__main__':
    lang = language()
    for name in ['Castleunlock', 'LordSkin', 'FestivalActivity', 'EventItemShopGroup']:
        for row in rows(name):
            refs = {k: lang[v] for k,v in row.items() if k in ['Name', 'ActName', 'ActHint', 'ShopTitle', 'ShopDesc', 'StageName', 'SpecialDescription', 'TokenHint'] and v in lang}
            if name == 'FestivalActivity' or any(any(t in v.lower() for t in ['christmas', 'halloween', 'thanksgiving', 'pumpkin', 'snow', 'holiday', 'winter']) for v in refs.values()):
                show(name, {'row': {k:v for k,v in row.items() if v != '0'}, 'text':refs})
