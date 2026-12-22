"""Read-only verification of the three explicit !5066 integration requirements."""
import csv
import hashlib
import importlib
import io
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

REPO = Path(r'D:\X3Worktrees\df11-dev-direct-20261104')
OUT = Path(__file__).resolve().parent
HEAD = '3517593cd6df1972a42a6a01869e4f1d42dda903'
TARGET = '367d3154d29ba4d11ef2a6b74bbfcbbca559d8d7'
MERGE = '2efc0c74e5e'
checks, hashes = [], {}

def git(*args):
    return subprocess.check_output(['git', '-C', str(REPO), *args])

def check(label, actual, expected):
    checks.append(dict(check=label, actual=actual, expected=expected, passed=actual == expected))

def rows(ref, path):
    raw = git('show', ref + ':' + path)
    hashes[ref + ':' + path] = hashlib.sha256(raw).hexdigest()
    return list(csv.reader(io.StringIO(raw.decode('utf-8-sig')), delimiter='\t'))

def table(ref, path):
    data = rows(ref, path)
    h = next(i for i, row in enumerate(data) if row and row[0] in ('ID', 'Id'))
    return {row[0]: dict(zip(data[h], row)) for row in data[h+1:] if row and row[0].isdigit()}

sys.path.insert(0, str(REPO / 'gdconfig/temp_dev/python_pb'))

def pb(name):
    raw = (REPO / 'gdconfig/temp_dev/ProtoGen' / (name + '.bytes')).read_bytes()
    hashes['bytes/' + name] = hashlib.sha256(raw).hexdigest()
    value = getattr(importlib.import_module(name + '_pb2'), 'C' + name)()
    value.ParseFromString(raw)
    return value

check('actual HEAD', git('write-tree').decode().strip(), HEAD)
check('actual merged target', git('rev-parse', 'MERGE_HEAD').decode().strip(), TARGET)
for ref in (MERGE,):
    check(ref + ' ancestor', subprocess.run(['git', '-C', str(REPO), 'merge-base', '--is-ancestor', ref, TARGET]).returncode, 0)

ao = table(HEAD, 'gdconfig/tsv/ActvOnline__ActvOnline.tsv')
pa, pac = pb('ActvOnline'), pb('AchievePack')
required = set(range(208511, 208526))
counts = []
for ident in range(100652, 100657):
    values = [int(x) for x in ao[str(ident)]['RechargePointPackWhitelist'].split('|')]
    counts.append(len(values))
    check(str(ident) + '/required15 missing', sorted(required - set(values)), [])
    check(str(ident) + '/count', len(values), 215 if ident == 100652 else 210)
    check(str(ident) + '/bytes', list(pa.Configs[ident].RechargePointPackWhitelist), values)

ach = {ref: table(ref, 'gdconfig/tsv/Pack__AchievePack.tsv')['121'] for ref in (MERGE, TARGET, HEAD)}
for ref, row in ach.items():
    check(ref + '/Achieve121.TriggerParameter', row['TriggerParameter'], '108502')
check('bytes/Achieve121.TriggerParamVals', list(pac.Configs[121].TriggerParamVals), [108502])

keys = [f'TXT_Pack_Name_{i}' for i in range(208511, 208526)] + ['TXT_ActvDigKeys_AchieveTitle']
texts = {}
for ref in (MERGE, TARGET, HEAD):
    data = rows(ref, 'gdconfig/tsv/i18n/Text__Text.tsv')
    langs = data[0][3:19]
    values = {}
    for row in data[4:]:
        if not row:
            continue
        for key in row[0].split('|'):
            if key in keys:
                values[key] = dict(zip(langs, row[3:19]))
    texts[ref] = values

from CustomMessage_pb2 import CDictStringStringInnerMessage
localized = {}
for lang in langs:
    raw = (REPO / 'gdconfig/temp_dev/ProtoGen/i18n' / (lang + '.bytes')).read_bytes()
    hashes['bytes/i18n/' + lang] = hashlib.sha256(raw).hexdigest()
    value = CDictStringStringInnerMessage()
    value.ParseFromString(raw)
    localized[lang] = value.Vals
for key in keys:
    check(key + '/16 languages', len(texts[HEAD][key]), 16)
    check(key + '/CN', texts[HEAD][key]['cn'], '深渊探宝成就礼包')
    for lang in langs:
        actual = texts[HEAD][key][lang]
        check(key + '/' + lang + '/target', actual, texts[TARGET][key][lang])
        check(key + '/' + lang + '/5066', actual, texts[MERGE][key][lang])
        check(key + '/' + lang + '/nonempty', bool(actual), True)
        check(key + '/' + lang + '/bytes', localized[lang][key], actual)

report = dict(at=datetime.now().isoformat(), head=HEAD, target=TARGET,
              merge5066=git('rev-parse', MERGE).decode().strip(), counts=counts,
              TriggerParameter=ach[HEAD]['TriggerParameter'], languages=langs,
              texts=texts[HEAD], hashes=hashes, checks=checks,
              passed=all(x['passed'] for x in checks))
(OUT / 'final_three_policy_bytes.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(dict(passed=report['passed'], checks=len(checks), counts=counts,
                     TriggerParameter=report['TriggerParameter'], keys=len(keys), languages=len(langs),
                     failed=[x for x in checks if not x['passed']]), ensure_ascii=False))
sys.exit(0 if report['passed'] else 1)
