"""Apply frozen, cell/key-level three-way decisions; never select a whole side."""
import csv
import hashlib
import io
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = Path(r'D:\X3Worktrees\df11-dev-direct-20261104')
BASE = '1d1fd3e9ed1d0f8844dc93095a203d39fab01926'
SOURCE = 'ae67b836e7ebcb83242fe025e1bb83565d832ecc'
TARGET = 'bfd9ff9f512db5a03315725f46159dca1306d5d8'

def git(*args):
    return subprocess.check_output(['git', '-C', str(REPO), *args])

assert git('rev-parse', 'HEAD').decode().strip() == SOURCE
assert git('rev-parse', 'MERGE_HEAD').decode().strip() == TARGET
receipts = []
ao_path = 'gdconfig/tsv/ActvOnline__ActvOnline.tsv'
path = REPO / ao_path
before = path.read_bytes()
lines = before.decode('utf-8-sig').splitlines(keepends=True)
rows = list(csv.reader(io.StringIO(''.join(lines)), delimiter='\t'))
header = next(row for row in rows if 'RechargePointPackWhitelist' in row)
column = header.index('RechargePointPackWhitelist')
plan = json.loads((ROOT / 'whitelist_plan.json').read_text(encoding='utf-8'))
for decision in plan:
    hits = [i for i, line in enumerate(lines) if line.startswith(decision['AO'] + '\t')]
    assert len(hits) == 1
    index = hits[0]
    fields = lines[index].rstrip('\r\n').split('\t')
    parsed = next(row for row in rows if row and row[0] == decision['AO'])
    assert len(fields) == len(parsed)
    assert fields[column] in (decision['source_original'], '|'.join(decision['union']))
    fields[column] = '|'.join(decision['union'])
    ending = '\r\n' if lines[index].endswith('\r\n') else '\n'
    lines[index] = '\t'.join(fields) + ending
if not (ROOT / 'ActvOnline.before_resolution.tsv').exists():
    (ROOT / 'ActvOnline.before_resolution.tsv').write_bytes(before)
path.write_bytes(''.join(lines).encode('utf-8'))
subprocess.run(['git', '-C', str(REPO), 'add', '--', ao_path], check=True)
receipts.append({'path': ao_path, 'field': header[column], 'rows': [d['AO'] for d in plan],
                 'counts': [d['result'] for d in plan], 'other_cells_changed': 0})

def blocks(raw):
    text = raw.decode('utf-8-sig')
    matches = list(re.finditer(r'(?m)^  - key: ([^\r\n]+)\r?\n', text))
    assert matches
    values = {}
    for i, match in enumerate(matches):
        key = match[1]
        assert key not in values
        block = text[match.start():matches[i+1].start() if i+1 < len(matches) else len(text)]
        # Older Unity serialization may omit this default-valued property.
        assert block.count('    exportCode:') <= 1
        assert '    guid:' in block
        values[key] = block
    return text[:matches[0].start()], values

for name in ['Display_Item', 'Display_Model']:
    rel = 'client/Assets/Editor/Config/DisplayKey/' + name + '.asset'
    versions = {rev: blocks(git('show', rev + ':' + rel)) for rev in [BASE, SOURCE, TARGET]}
    b, s, t = [versions[rev][1] for rev in [BASE, SOURCE, TARGET]]
    merged = {}
    decisions = {}
    for key in set(b) | set(s) | set(t):
        bv, sv, tv = [d.get(key) for d in [b, s, t]]
        if sv == bv:
            value, rule = tv, 'source unchanged, target delta'
        elif tv == bv:
            value, rule = sv, 'target unchanged, source delta'
        elif sv == tv:
            value, rule = sv, 'identical both sides'
        else:
            raise RuntimeError('Unresolved same-key semantic conflict: ' + key)
        if value is not None:
            merged[key] = value
        decisions[key] = rule
    order = list(dict.fromkeys([*t, *s]))
    result = versions[TARGET][0] + ''.join(merged[key] for key in order if key in merged)
    assert not any(marker in result for marker in ['<<<<<<<', '=======', '>>>>>>>'])
    _, check = blocks(result.encode('utf-8'))
    assert check == merged
    current = REPO / rel
    (ROOT / (name + '.conflict_before.txt')).write_bytes(current.read_bytes())
    current.write_bytes(result.encode('utf-8'))
    subprocess.run(['git', '-C', str(REPO), 'add', '--', rel], check=True)
    receipts.append({'path': rel, 'base_keys': len(b), 'source_keys': len(s), 'target_keys': len(t),
                     'result_keys': len(merged), 'source_only_new': sorted(set(s) - set(t) - set(b)),
                     'target_only_new': sorted(set(t) - set(s) - set(b)), 'same_key_conflicts': 0,
                     'result_sha256': hashlib.sha256(result.encode('utf-8')).hexdigest()})
(ROOT / 'remaining_resolution_receipt.json').write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(receipts, ensure_ascii=False, indent=2))
