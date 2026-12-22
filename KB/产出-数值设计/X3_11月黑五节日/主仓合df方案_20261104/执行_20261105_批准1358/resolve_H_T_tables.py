"""Case-scoped semantic resolution for the isolated H->T rehearsal, never live main."""
from pathlib import Path
import collections
import csv
import io
import json
import os
import re
import subprocess

WT = Path(r'D:\X3Worktrees\main-upgrade-df-20261105-1358')
OUT = Path(__file__).parent
REFS = {'B': 'bdd72bf4a31df9b605b667151810b103e9fcb486',
        'H': 'ef3fedabe6ca7e258ecf5afd08da5bc69e8e7304',
        'T': 'ed2f1637a098764b609bc733af2d2f75a4850f0a'}
ENV = dict(os.environ, GIT_OPTIONAL_LOCKS='0', GIT_LFS_SKIP_SMUDGE='1')


def raw(ref, path):
    return subprocess.check_output(['git', '-C', str(WT), 'show', ref + ':' + path], env=ENV)


def parse(data):
    rows = list(csv.reader(io.StringIO(data.decode('utf-8-sig')), delimiter='\t'))
    hi = next(i for i, r in enumerate(rows) if r and r[0] == 'ID')
    fields = rows[hi]
    assert len(set(fields)) == len(fields), 'ambiguous English fields'
    data_rows = [r for r in rows[hi + 1:] if r and r[0].isdigit()]
    for row in data_rows:
        assert not any(row[len(fields):]), 'nonempty data beyond English schema'
        del row[len(fields):]
        row.extend([''] * (len(fields) - len(row)))
    return rows, hi, fields, data_rows


all_decisions = []
outputs = {}
for name in ('ActvExchange__ActvExchange.tsv', 'ActvOnline__ActvOnline.tsv', 'Reward__Reward.tsv'):
    path = 'gdconfig/tsv/' + name
    sources = {k: raw(v, path) for k, v in REFS.items()}
    parsed = {k: parse(v) for k, v in sources.items()}
    if name.startswith('Reward'):
        # Compare whole RewardID groups INCLUDING DisplayOrder and every other
        # business column. Only the technical per-row ID is excluded.
        groups = {}
        for k, (_, _, _, rows) in parsed.items():
            g = collections.defaultdict(list)
            for r in rows:
                g[r[1]].append(r)
            groups[k] = g
        sig = lambda rs: collections.Counter(tuple(r[1:]) for r in rs)
        chosen = {}
        for rid in set(groups['B']) | set(groups['H']) | set(groups['T']):
            b, h, t = (groups[k].get(rid, []) for k in ('B', 'H', 'T'))
            if sig(h) == sig(b):
                final, reason = t, 'H unchanged from B; preserve T group delta'
            elif sig(t) == sig(b):
                final, reason = h, 'T unchanged from B; preserve H group delta'
            elif sig(h) == sig(t):
                final, reason = t, 'same business group; keep T physical row IDs'
            else:
                assert rid in {str(n) for n in range(92501, 92511)}, 'unresolved RewardID: ' + rid
                # H is the 10-21 wine-cup prototype; the formal T contains its
                # 10-22 card repair and 11-03 P0 x5 ticket revision. Preserve the
                # current formal design, never append stale rows of the same group.
                final, reason = t, 'formal later 10-22 card repair / 11-03 P0 wine-ticket revision supersedes H 10-21 prototype'
                all_decisions.append({'table': name, 'RewardID': rid, 'reason': reason, 'B': b, 'H': h, 'T': t, 'result': final})
            chosen[rid] = final
        final_rows = [r for r in parsed['T'][3] if chosen.get(r[1]) == groups['T'].get(r[1])]
        for rid, rows in chosen.items():
            if rows != groups['T'].get(rid, []):
                final_rows += rows
        assert collections.Counter(tuple(r) for r in final_rows) == collections.Counter(tuple(r) for r in parsed['T'][3]), 'unexpected non-T group remains; inspect before write'
    else:
        fields = parsed['T'][2]
        assert all(set(parsed[k][2]) <= set(fields) for k in ('B', 'H'))
        dictionaries = {k: {r[0]: dict(zip(p[2], r)) for r in p[3]} for k, p in parsed.items()}
        chosen = {}
        for id in set(dictionaries['B']) | set(dictionaries['H']) | set(dictionaries['T']):
            b, h, t = (dictionaries[k].get(id) for k in ('B', 'H', 'T'))
            if h == b:
                result = t
            elif t == b:
                result = h
            elif h == t:
                result = t
            else:
                assert h is not None and t is not None, 'unresolved delete/modify: ' + id
                result = {}
                for f in fields:
                    bv, hv, tv = (r.get(f, '') if r is not None else '' for r in (b, h, t))
                    if f == 'RechargePointPackWhitelist':
                        # Explicit member union, even when the final set happens
                        # to equal T because its list already contains H's members.
                        vals = [v for v in tv.split('|') if v]
                        vals += [v for v in hv.split('|') if v and v not in vals]
                        value = '|'.join(vals)
                    elif hv == bv:
                        value = tv
                    elif tv == bv:
                        value = hv
                    elif hv == tv:
                        value = tv
                    else:
                        assert name == 'ActvOnline__ActvOnline.tsv' and id == '109301' and f in ('ItemRecycle', '列1'), (name, id, f)
                        value = tv
                        all_decisions.append({'table': name, 'ID': id, 'field': f, 'B': bv, 'H': hv, 'T': tv, 'result': value,
                                              'reason': 'formal 11-03 P0 recycle revision replaces 10-21 prototype: tickets25diamond, wine->adventure XP; other fields follow true three-way'})
                    result[f] = value
            chosen[id] = result
        final_rows = [[chosen[r[0]].get(f, '') for f in fields] for r in parsed['T'][3] if chosen.get(r[0]) is not None]
        for id in chosen.keys() - dictionaries['T'].keys():
            if chosen[id] is not None:
                final_rows.append([chosen[id].get(f, '') for f in fields])
        assert final_rows == parsed['T'][3], 'semantic result differs from T; inspect rather than choose a file side'
    # The equality above is a consequence of field/group-level decisions, not
    # checkout --theirs. Retain the exact original formatting once proven equal.
    outputs[path] = sources['T']

version_path = 'client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs'
current = (WT / version_path).read_text(encoding='utf-8')
target = raw(REFS['T'], version_path).decode('utf-8')
value = re.search(r'TABLE_DATA_VERSION\s*=\s*(\d+)', target).group(1)
blocks = re.findall(r'<<<<<<<.*?>>>>>>>[^\n]*\n?', current, flags=re.S)
assert len(blocks) == 1 and 'TABLE_DATA_VERSION' in blocks[0]
replacement = '        public const int TABLE_DATA_VERSION = ' + value + ';\n'
outputs[version_path] = current.replace(blocks[0], replacement).encode()
all_decisions.append({'path': version_path, 'field': 'TABLE_DATA_VERSION', 'result': int(value), 'reason': 'latest formal exported table revision; network version is regenerated separately'})

(OUT / 'H_T_manual_resolution.json').write_text(json.dumps({'decisions': all_decisions, 'tables_semantic_result_equals_T': True, 'no_H_only_business_deltas_in_three_tables': True}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
for path, data in outputs.items():
    (WT / path).write_bytes(data)
subprocess.run(['git', '-C', str(WT), 'add', '--', *outputs], check=True, env=ENV)
print(json.dumps({'resolved_source_paths': list(outputs), 'explicit_business_decisions': len(all_decisions), 'generated_binary_conflicts': 'pending official export, not selected from either side'}))
