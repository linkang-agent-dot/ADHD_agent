"""Validate the saved first-night inventory and local Markdown entry points."""
import json
import os
import re
from datetime import datetime
from pathlib import Path

root = Path(__file__).resolve().parent.parent
ev = root / 'evidence/20261116'
inv = json.loads((ev / 'inventory.json').read_text(encoding='utf-8'))
priority = json.loads((ev / 'priority.json').read_text(encoding='utf-8'))
projects = json.loads((ev / 'gamelab_projects.json').read_text(encoding='utf-8'))['items']
all_rows = priority['gamelab'] + priority['radar_only']
assert len(projects) == len(priority['gamelab'])
assert len(all_rows) == len(inv['games'])
assert len({g['key'] for g in all_rows}) == len(all_rows)
assert sum(len(g['signals']) for g in all_rows) == inv['chart_rows'] > 0
assert sum(priority['counts'].values()) == len(all_rows)
signals=[s for g in all_rows for s in g['signals']]
duplicate_lists=[]
for region in ('cn','us','jp'):
    for platform in ('gplay','apple'):
        lists={kind:sorted([(s['rank'],s['id']) for s in signals if s['region']==region and s['id'].startswith(platform+':') and s['kind']==kind]) for kind in ('free','grossing')}
        if lists['free'] and lists['free']==lists['grossing']:duplicate_lists.append(platform+':'+region)
assert set(inv['invalid_heat_lists']) == set(duplicate_lists)
assert all(s['valid_heat']==(not(s['kind']=='grossing' and s['id'].split(':')[0]+':'+s['region'] in duplicate_lists)) for s in signals)
parsed = 0
for file in ev.glob('*.json'):
    obj = json.loads(file.read_text(encoding='utf-8'))
    assert not(isinstance(obj,dict) and set(obj)=={'detail'}), file.name
    parsed += 1
for g in projects:
    response = json.loads((ev / ('root_' + g['dir'] + '.json')).read_text(encoding='utf-8'))
    assert isinstance(response.get('items'), list), g['dir']

checked_links = 0
for md in root.glob('*.md'):
    content = md.read_text(encoding='utf-8')
    for link in re.findall(r'\]\(([^)]+)\)', content):
        if not re.match(r'[A-Za-z]+:', link) and not link.startswith('#'):
            assert (md.parent / link.split('#')[0]).exists(), (md.name, link)
            checked_links += 1

key = os.environ.get('GAMELAB_APP_KEY', '')
if not key and os.name == 'nt':
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment') as env:
        key = winreg.QueryValueEx(env, 'GAMELAB_APP_KEY')[0]
assert key, 'Key not available for leakage scan'
checked_files = 0
for file in root.rglob('*'):
    if file.is_file() and file.suffix in ('.json', '.md', '.py'):
        assert key.encode('utf-8') not in file.read_bytes(), 'Secret found in ' + file.name
        checked_files += 1
receipt = {'at': datetime.now().astimezone().isoformat(timespec='seconds'),
           'result': 'PASS', 'gamelab_projects': len(projects), 'candidate_entries': len(all_rows),
           'chart_rows_preserved': inv['chart_rows'], 'priority_counts': priority['counts'],
           'json_snapshots_parsed': parsed, 'local_markdown_links_checked': checked_links,
           'files_scanned_for_key_leak': checked_files,
           'limitations': ['working order remains adjustable', 'radar date/time comes from saved inventory.radar_header',
                           'cross-region identities not fully resolved', 'inventory checks do not validate game mechanics']}
(ev / 'validation.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(receipt, ensure_ascii=False))
