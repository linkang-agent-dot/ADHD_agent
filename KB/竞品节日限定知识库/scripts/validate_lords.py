"""Verify source type, mapped TextIDs and the explicit incomplete acquisition boundary."""
import json
from datetime import datetime
from pathlib import Path
from lords_probe import BASE, rows, table, language

OUT = Path(__file__).resolve().parent.parent / 'LordsMobile'
lang = language()
castle = table('Castleunlock')['37']
assert lang[castle['Name']] == 'Gilded Miracle'
assert '2022 Winter Gifts' in lang[castle['ActHint']] and 'will not have a rerun' in lang[castle['ActHint']]
assert '5 Stars (no boosts)' in lang['16998']
assert all(castle[f'Effect[{i}]'] == '0' for i in range(3))
assert castle['ItemID'] == castle['GiftID'] == castle['GiftNum'] == '0'
assert not any(r['CastleID'] == '37' for r in rows('CastleEnhance'))
festival = rows('FestivalActivity')
assert len(festival) == 4 and all(lang[r['ActName']] == 'Pumpkin Palooza' for r in festival)
assert [r['SceneFestivalID'] for r in festival[1:]] == ['1', '2', '3']
assert all(r['ItemID'] == '1355' for r in festival[1:])
assert '15 days' in lang['16166'] and 'All unused Creepy Candies' in lang['16166']
meta = json.loads((BASE / 'tables/meta.json').read_text(encoding='utf-8'))
for name in ['Castleunlock', 'FestivalActivity']:
    assert meta['tables']['raw/' + name]['type_source'].startswith('code:LoadTable')
sources = []
for f in sorted(BASE.rglob('*.receipt.json')):
    r = json.loads(f.read_text(encoding='utf-8')); p = Path(r['output'])
    assert r['http'] == 200 and r['exit'] == 0 and p.stat().st_size == r['bytes_downloaded']
    sources.append({'file': str(p), 'gamelab_url': 'https://gamelab.tap4fun.com' + r['project_or_file'], 'bytes': p.stat().st_size, 'downloaded_at': r['at_end']})
(OUT / 'source_manifest.json').write_text(json.dumps({'version': '2.208 / 710 / Assetver639275612643634088', 'sources': sources}, ensure_ascii=False, indent=2), encoding='utf-8')
evidence = {'castle37': castle, 'festival': festival, 'mapped_text': {k: lang[k] for k in ['16157', '16161', '16162', '16166', '16994', '16995', '16996', '16997', '16998', '27035', '27036']}, 'types': {k: meta['tables']['raw/' + k] for k in ['Castleunlock', 'FestivalActivity']}}
(OUT / 'probe_evidence.json').write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding='utf-8')
result = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': 'PASS_WITH_GAPS', 'source_files': len(sources), 'source_bytes': sum(s['bytes'] for s in sources), 'limitations': ['Gilded Miracle acquisition not reconstructed', 'permanent/timed item mapping missing', 'Pumpkin lower reward and upgrade cost unresolved', 'no live price/schedule/grants']}
(OUT / 'validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
