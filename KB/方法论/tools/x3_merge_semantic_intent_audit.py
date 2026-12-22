"""Read-only, named-column three-way checks for explicitly selected X3 TSVs.

Text is compared per effective key and all 16 language columns. Reward uses
complete raw business groups. Explicit row removals remain visible exceptions.
This supplements, rather than replaces, the official merge audits/export.
"""
import argparse
import csv
import io
import json
from pathlib import Path
import subprocess


def main():
    ap = argparse.ArgumentParser(__doc__)
    for name in ('repo', 'base', 'ours', 'theirs', 'merged', 'out'):
        ap.add_argument('--' + name, required=True)
    ap.add_argument('--table', action='append', required=True)
    ap.add_argument('--allow-remove-row', action='append', default=[],
                    help='Explicit table-path:row-ID; recorded, never hidden')
    ap.add_argument('--union-cell', action='append', default=[],
                    help='Approved pipe-list union: table-path:row-ID:field; exact members/order checked')
    a = ap.parse_args()
    repo = Path(a.repo).resolve()
    out = Path(a.out).resolve()
    if out.is_relative_to(repo):
        raise ValueError('Evidence must be outside the repository')
    missing = object()
    refs = [a.base, a.ours, a.theirs, a.merged]
    allowed = set(a.allow_remove_row)
    unions = set(a.union_cell)
    seen_unions = set()

    def read(ref, path):
        entry = subprocess.check_output(['git', '-C', str(repo), 'ls-tree', ref, '--', path])
        if not entry:
            return [], {}
        raw = subprocess.check_output(['git', '-C', str(repo), 'show', ref + ':' + path]).decode('utf-8-sig')
        physical = raw.splitlines(keepends=True)
        reader = csv.reader(iter(physical), delimiter='\t')
        records, prev = [], 0
        for row in reader:
            end = reader.line_num
            records.append((row, ''.join(physical[prev:end])))
            prev = end
        result = {}
        if path.endswith('i18n/Text__Text.tsv'):
            header = ['cn', 'en', 'sp', 'fr', 'id', 'de', 'kr', 'zh', 'ru', 'ua', 'jp', 'it', 'pl', 'po', 'tr', 'th']
            for row, _ in records[3:]:
                if len(row) >= 19:
                    for key in row[0].split('|'):
                        if key.strip():
                            result[key.strip()] = dict(zip(header, row[3:19]))
            return header, result
        if path.endswith('Reward__Reward.tsv'):
            for row, record in records[6:]:
                if len(row) > 1 and row[1]:
                    result.setdefault(row[1], []).append(record)
            return None, result
        fields = [(i, x) for i, x in enumerate(records[5][0]) if i > 0 and x]
        if len(set(x for _, x in fields)) != len(fields):
            raise ValueError('Ambiguous named columns: ' + path)
        for row, _ in records[6:]:
            if row and row[0]:
                if row[0] in result:
                    raise ValueError('Duplicate row ID: ' + path + ':' + row[0])
                result[row[0]] = {x: row[i] if i < len(row) else '' for i, x in fields}
        return [x for _, x in fields], result

    report = {'refs': refs, 'tables': {}, 'exceptions': [], 'unexpected': []}
    for path in a.table:
        parsed = [read(ref, path) for ref in refs]
        b, o, t, m = [d for _, d in parsed]
        columns = parsed[3][0]
        checked = 0
        errors = []
        for key in b.keys() | o.keys() | t.keys() | m.keys():
            bv, ov, tv, mv = [d.get(key) for d in (b, o, t, m)]
            if path + ':' + key in allowed:
                if mv is not None:
                    errors.append({'key': key, 'reason': 'explicit removal not applied'})
                report['exceptions'].append({'table': path, 'removed': key})
                continue
            if columns is None or ov is None or tv is None:
                expected = tv if ov == bv else ov if tv == bv or ov == tv else missing
                checked += 1
                if expected is missing or (expected is None) != (mv is None):
                    errors.append({'key': key, 'reason': 'unresolved row/group existence'})
                    continue
                if columns is None:
                    if mv != expected:
                        errors.append({'key': key, 'reason': 'raw business group differs'})
                    continue
                if expected is None:
                    continue
            elif mv is None:
                errors.append({'key': key, 'reason': 'unexpected row loss'})
                continue
            for field in columns:
                bi, oi, ti = [v.get(field, missing) if v is not None else missing for v in (bv, ov, tv)]
                expected = ti if oi == bi else oi if ti == bi or oi == ti else None
                union_key = path + ':' + key + ':' + field
                if union_key in unions:
                    seen_unions.add(union_key)
                    if missing in (bi, oi, ti):
                        errors.append({'key': key, 'field': field, 'reason': 'union input missing'})
                        continue
                    members = list(dict.fromkeys(x for value in (oi, ti, bi)
                                                 for x in value.split('|') if x))
                    expected = '|'.join(members)
                    report['exceptions'].append({'table': path, 'row': key,
                        'field': field, 'decision': 'explicit three-parent union',
                        'members': len(members)})
                expected = '' if expected is missing else expected
                checked += 1
                if expected is None or mv.get(field, '') != expected:
                    errors.append({'key': key, 'field': field, 'reason': 'unexpected three-way value'})
        report['tables'][path] = {'checks': checked, 'unexpected': len(errors)}
        report['unexpected'].extend({'table': path, **e} for e in errors)
    for key in sorted(unions - seen_unions):
        report['unexpected'].append({'union_cell': key, 'reason': 'approved union cell not found'})
    report['passed'] = not report['unexpected']
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'passed': report['passed'], 'tables': len(report['tables']),
                      'exceptions': len(report['exceptions']), 'unexpected': len(report['unexpected'])}))
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
