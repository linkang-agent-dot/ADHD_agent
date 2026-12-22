"""Search merged Chinese Last Asylum table cells, with exact scan scope preserved."""
import csv
import json
import re
from pathlib import Path

ROOT = Path('D:/gamelab_cache/last_asylum/probe_20261116')
OUT = Path(__file__).resolve().parent.parent / 'LastAsylum'
OUT.mkdir(exist_ok=True)


def rows(name):
    with (ROOT / 'tables' / name).open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle))


def subset(row, fields):
    return {k: row[k] for k in fields if row.get(k) not in ('', '{}', '[]', None)}


scope = ['activitybase.csv', 'activitydisplay.csv', 'activitysummary.csv', 'mapskininfo.csv']
hits = {}
for file in scope:
    data = rows(file)
    matches = [r for r in data if re.search('节日|万圣|圣诞|新年|周年|春节|感恩|复活|限定|halloween|easter|mid_autumn|christmas', json.dumps(r, ensure_ascii=False), re.I)]
    hits[file] = {'rows_read': len(data), 'matches': matches}
    print('HOLIDAY_SCAN', file, len(data), 'MATCHES', len(matches))
    print(json.dumps([subset(r, ['id', 'name', 'activityInstruction', 'activityDesc1', 'unlockItem', 'condition']) for r in matches], ensure_ascii=False, indent=2)[:7000])
skins = [subset(r, ['id', 'name', 'desc', 'seasonId', 'type', 'unlockItem', 'condition', 'goTo', 'benefit', 'useBenefit', 'special', 'autoOwn']) for r in rows('mapskininfo.csv')]
print('SKINS_TOTAL', len(skins))
redemption = rows('activityredemptioninfo.csv')
boxes = rows('activitymagicbox.csv')
print('REDEMPTION', json.dumps(redemption, ensure_ascii=False, indent=2))
targets = [r for r in rows('activitydisplay.csv') if r['id'] in ('8200501', '8200502', '8200503', '8200504', '8200505', '820050102', '820050103')]
display_ids = {r['id'] for r in targets}
base_links = [r for r in rows('activitybase.csv') if r['displayID'] in display_ids]
print('HALLOWEEN_TARGETS', json.dumps([subset(r, ['id', 'name', 'activityInstruction', 'activityGoto', 'activityReward', 'reward', 'showDecorationId']) for r in targets], ensure_ascii=False, indent=2))
print('BASE_LINKS', json.dumps(base_links, ensure_ascii=False, indent=2))
(OUT / 'probe_evidence.json').write_text(json.dumps({'scan': hits, 'skins': skins, 'redemption': redemption, 'magicboxes': boxes, 'halloween_displays': targets, 'halloween_base': base_links}, ensure_ascii=False, indent=2), encoding='utf-8')
