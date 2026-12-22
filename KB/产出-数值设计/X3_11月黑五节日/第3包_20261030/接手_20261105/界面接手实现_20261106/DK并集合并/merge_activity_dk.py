"""Three-way Activity DK record merge; dry-run default, fixed refs, no index writes."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

FILES = {
    'Display': 'client/Assets/Editor/Config/DisplayKey/Display_Activity.asset',
    'Path': 'client/Assets/Res/Config/DisplayKey/Path_Activity.asset',
}
SHA = {
    'base': 'b776a1d4c8492dfc9d1315beaa7ed32cfc23c87e',
    'ours': '19b150d0ac6fde28247d39da8c4895d80497da9e',
    'theirs': '3cc61def0df120be16d53b48fe50c54344d50e94',
}

def digest(data):
    return hashlib.sha256(data).hexdigest()

def git(repo, *args, data=None):
    return subprocess.run(['git', '-C', str(repo), *args], input=data,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True).stdout

def parse(raw, kind):
    text = raw.decode('utf-8-sig').replace('\r\n', '\n')
    indent = '  ' if kind == 'Display' else '    '
    matches = list(re.finditer(r'^' + indent + r'- key: (.+)\n', text, re.M))
    assert matches, kind
    records = {}
    for i, match in enumerate(matches):
        key = match.group(1)
        block = text[match.start():matches[i+1].start() if i+1 < len(matches) else len(text)]
        assert key not in records, ('duplicate', kind, key)
        fields = dict(re.findall(r'^' + indent + r'  (\w+): ?(.*)$', block, re.M))
        if kind == 'Display':
            assert {'type', 'desc', 'guid'} <= set(fields) <= {'type', 'desc', 'guid', 'exportCode'}, (kind, key, fields)
        else:
            assert set(fields) == {'objPath'}, (kind, key, fields)
        records[key] = {'raw': block, 'fields': fields}
    header = text[:matches[0].start()]
    if kind == 'Path':
        header, keyblock = header.split('    keys:\n', 1)
        keyblock, end = keyblock.split('    values:\n', 1)
        assert not end
        keys = re.findall(r'^    - (.+)$', keyblock, re.M)
        assert len(keys) == len(set(keys)) == len(records)
        assert keys == list(records), 'Path keys[i] != values[i].key'
        assert all(k.startswith('DK_') for k in keys)
    return header, records

def delta(base, side):
    return {
        'added': [k for k in side if k not in base],
        'deleted': [k for k in base if k not in side],
        'modified': [k for k in base if k in side and base[k]['fields'] != side[k]['fields']],
    }

def merge(base, ours, theirs):
    result, decisions = {}, []
    order = list(ours) + [k for k in theirs if k not in ours]
    for key in order:
        b, o, t = (v.get(key) for v in (base, ours, theirs))
        fields = lambda r: None if r is None else r['fields']
        if fields(o) == fields(t):
            chosen, why = o, 'same'
        elif fields(o) == fields(b):
            chosen, why = t, 'theirs_delta'
        elif fields(t) == fields(b):
            chosen, why = o, 'ours_delta'
        else:
            raise ValueError(('unresolved_same_key', key, b, o, t))
        if chosen is not None:
            result[key] = chosen
        decisions.append({'key': key, 'decision': why, 'deleted': chosen is None})
    return result, decisions

def resource_audit(repo, results):
    out = []
    paths = results['Path']['merged']
    for key in results['Display']['changed_keys']:
        dk = 'DK_' + key
        assert dk in paths, ('missing paired Path', key)
        expected = results['Display']['merged'][key]['fields']['guid']
        obj = paths[dk]['fields']['objPath']
        row = {'key': key, 'guid': expected, 'objPath': obj, 'refs': {}}
        good = False
        for side in ('ours', 'theirs'):
            ref = SHA[side]
            spec = ref + ':client/' + obj
            checks = git(repo, 'cat-file', '--batch-check=%(objectname) %(objecttype) %(objectsize)', data=(spec+'\n'+spec+'.meta\n').encode()).decode().splitlines()
            item = {'asset_object': checks[0], 'meta_object': checks[1]}
            if not any(c.endswith(' missing') for c in checks):
                meta = git(repo, 'show', spec+'.meta').decode('utf-8-sig')
                found = re.search(r'^guid: (\w+)', meta, re.M)
                item['meta_guid'] = found.group(1) if found else None
                item['guid_matches'] = item['meta_guid'] == expected
                size = int(checks[0].rsplit(' ', 1)[1])
                if size <= 1024:
                    pointer = git(repo, 'show', spec).decode('utf-8', errors='replace')
                    item['original_lfs_pointer'] = pointer if pointer.startswith('version https://git-lfs.github.com/spec/v1') else None
                good |= item['guid_matches']
            row['refs'][side] = item
        assert good, ('resource chain missing or GUID mismatch', row)
        row['pass'] = good
        out.append(row)
    return out

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', required=True)
    p.add_argument('--out', default=str(Path(__file__).parent))
    p.add_argument('--apply', action='store_true')
    args = p.parse_args()
    repo, out = Path(args.repo), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    assert git(repo, 'rev-parse', 'HEAD').decode().strip() == SHA['ours']
    assert git(repo, 'rev-parse', 'MERGE_HEAD').decode().strip() == SHA['theirs']
    results, befores, payloads = {}, {}, {}
    for kind, path in FILES.items():
        sources = {s: git(repo, 'show', ref+':'+path) for s, ref in SHA.items()}
        parsed = {s: parse(raw, kind) for s, raw in sources.items()}
        headers = {s: v[0] for s, v in parsed.items()}
        assert len(set(headers.values())) == 1, ('header changed', kind)
        records = {s: v[1] for s, v in parsed.items()}
        merged, decisions = merge(records['base'], records['ours'], records['theirs'])
        changes = {s: delta(records['base'], records[s]) for s in ('ours', 'theirs')}
        changed = sorted(set(k for d in changes.values() for group in d.values() for k in group))
        body = ''.join(v['raw'] for v in merged.values())
        header = headers['ours']
        if kind == 'Path':
            header += '    keys:\n' + ''.join('    - '+k+'\n' for k in merged) + '    values:\n'
        text = header + body
        before = (repo/path).read_bytes()
        newline = '\r\n' if b'\r\n' in before else '\n'
        payload = text.replace('\n', newline).encode('utf-8')
        _, roundtrip = parse(payload, kind)
        assert roundtrip == merged
        unchanged = [k for k in records['base'] if all(k in records[s] and records[s][k] == records['base'][k] for s in ('ours','theirs'))]
        assert all(merged[k] == records['base'][k] for k in unchanged)
        for s in ('ours', 'theirs'):
            for k in changes[s]['added'] + changes[s]['modified']:
                assert merged[k] == records[s][k], ('side value not conserved', s, k)
            for k in changes[s]['deleted']:
                assert k not in merged
        results[kind] = {'path': path, 'source_sha256': {s:digest(v) for s,v in sources.items()},
            'before_sha256': digest(before), 'after_sha256': digest(payload),
            'counts': {**{s:len(v) for s,v in records.items()}, 'merged':len(merged), 'unchanged_preserved':len(unchanged)},
            'changes': changes, 'changed_keys': changed, 'decisions': decisions,
            'records': {**records, 'merged': merged}}
        befores[kind], payloads[kind] = before, payload
        for s, raw in sources.items():
            target = out/'snapshots'/(kind+'_'+s+'.asset')
            target.parent.mkdir(exist_ok=True)
            target.write_bytes(raw)
    displaykeys = {'DK_'+k for k in results['Display']['records']['merged']}
    pathkeys = set(results['Path']['records']['merged'])
    alignment = {'display_without_path':sorted(displaykeys-pathkeys), 'path_without_display':sorted(pathkeys-displaykeys)}
    # Keep historically unmatched records rather than silently changing unrelated entries.
    for kind in results:
        results[kind]['merged'] = results[kind]['records']['merged']
    resources = resource_audit(repo, results)
    for kind in results:
        del results[kind]['merged']
    report = {'refs':SHA, 'repo':str(repo), 'applied':args.apply, 'files':results,
              'cross_file_alignment':alignment, 'changed_resource_chain':resources,
              'resource_basis':'fixed Git objects; original LFS pointer, no hydration or local-file existence assumption'}
    if args.apply:
        for kind, path in FILES.items():
            assert (repo/path).read_bytes() == befores[kind], ('concurrent edit detected', path)
        for kind, path in FILES.items():
            snapshot = out/'snapshots'/(kind+'_write_before.asset')
            assert not snapshot.exists(), 'write-before evidence already exists; do not overwrite'
            snapshot.write_bytes(befores[kind])
            (repo/path).write_bytes(payloads[kind])
            assert digest((repo/path).read_bytes()) == results[kind]['after_sha256']
    (out/('merge_result.json' if args.apply else 'merge_preview.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n', encoding='utf-8')
    print(json.dumps({'applied':args.apply,'files':{k:{'counts':v['counts'],'changes':v['changes']} for k,v in results.items()},'alignment':alignment,'resource_chains_passed':len(resources)}, ensure_ascii=True))

if __name__ == '__main__':
    main()
