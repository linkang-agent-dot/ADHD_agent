"""Check OBB v1724 holiday decoration sets without merging APK v5783 data."""
import csv
import hashlib
import json
from datetime import datetime
from pathlib import Path

BASE = Path('D:/gamelab_cache/age_of_origins/probe_20261116')
OUT = Path(__file__).resolve().parent.parent / 'AgeOfOrigins'
OUT.mkdir(exist_ok=True)
meta = json.loads((BASE / 'tables/meta.json').read_text(encoding='utf-8'))
assert 'v=1724' in meta['source'] and '3035' in meta['source']
lang = json.loads((BASE / 'lang/string_en_US.json').read_text(encoding='utf-8'))
rows = list(csv.DictReader((BASE / 'tables/deco.csv').open(encoding='utf-8-sig', newline='')))
access = list(csv.DictReader((BASE / 'tables/deco_access_list.csv').open(encoding='utf-8-sig', newline='')))
sets = []
for group, ids, names, login_key in [
    ('1', list(range(402653223, 402653228)), ['Snowman', 'Santa Claus', 'Reindeer Sleigh', 'Christmas Tree', 'Christmas Courtyard'], 'christmas_suit_06'),
    ('4', list(range(402653244, 402653249)), ['Candy Tree', 'Pumpkin Cart', 'Pumpkin Band', 'Drum Set', 'Halloween Stage'], 'halloweenact_01'),
]:
    chosen = sorted([r for r in rows if r['s_g'] == group], key=lambda r: int(r['g']))
    assert [int(r['g']) for r in chosen] == ids
    assert [lang['n' + r['g']] for r in chosen] == names
    assert [r['s_b_g'] for r in chosen] == [str(ids[-1])] * 4 + ['0']
    assert names[-1] in lang[login_key] and 'sign-ins' in lang[login_key].lower()
    assert all(len(json.loads(r['lv'])) == 15 for r in chosen)
    assert [x['lv'] for x in json.loads(chosen[-1]['s'])] == list(range(15))
    assert not [r for r in access if int(r['gid']) in ids]
    sets.append({'group_field_s_g': group, 'set_name_key': 'decorate_suitname_' + group,
                 'set_name': lang['decorate_suitname_' + group], 'signin_text_key': login_key,
                 'signin_text': lang[login_key],
                 'members': [{'name': lang['n' + r['g']], 'row': r} for r in chosen]})
assert '5 Specified Decorations' in lang['christmas_suit_02']
assert 'additional Set Stats' in lang['christmas_suit_04']
sources = []
for receipt in sorted(BASE.rglob('*.receipt.json')):
    r = json.loads(receipt.read_text(encoding='utf-8'))
    p = Path(r['output'])
    assert r['http'] == 200 and r['exit'] == 0 and not r['head']
    assert p.stat().st_size == r['bytes_downloaded']
    sources.append({'file': str(p), 'gamelab_url': 'https://gamelab.tap4fun.com' + r['project_or_file'],
                    'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest(),
                    'downloaded_at': r['at_end']})
limits = ['No runtime Lua field mapping or activation/grant proof',
          'No login calendar day/reward payload, event schedule, full acquisition cost or prices',
          'No permanent duration or exclusive/non-rerun assertion',
          'APK Resources v5783 was not merged; active runtime source remains unknown',
          's_g/s_b_g grouping is static cross-check, not a decoded runtime algorithm',
          'Attribute numeric scale and lv/c/l/p semantics unresolved']
proof = {'version': meta['source'], 'sets': sets,
         'rule_text': {k: lang[k] for k in ['christmas_suit_02', 'christmas_suit_03', 'christmas_suit_04', 'christmas_suit_05']},
         'deco_rows': len(rows), 'access_rows': len(access),
         'selected_access_matches': [], 'limits': limits}
(OUT / 'source_manifest.json').write_text(json.dumps({'version': meta['source'], 'sources': sources}, ensure_ascii=False, indent=2), encoding='utf-8')
(OUT / 'probe_evidence.json').write_text(json.dumps(proof, ensure_ascii=False, indent=2), encoding='utf-8')
result = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': 'PASS_WITH_GAPS',
          'source_files': len(sources), 'source_bytes': sum(s['bytes'] for s in sources),
          'holiday_sets': 2, 'members_per_set': 5, 'levels_per_member': 15, 'limitations': limits}
(OUT / 'validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
