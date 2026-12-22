"""Replay only the fixed 44ab -> 3632 non-TSV delta; never touch the index.

Run plan first, inspect conflicts, then apply. Evidence and all pre-images stay
beside this script. Concurrent TSV writers are outside this script's ownership.
"""
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
WT = Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
BASE = '44ab0baacaa8875b9c6f7a45b32e8e61f51dde13'
TARGET = '3632a379b6e160a12cc19377ee3330d533cc080b'
ENV = dict(os.environ, GIT_OPTIONAL_LOCKS='0')


def git(*args):
    p = subprocess.run(['git', '-C', str(WT), *args], capture_output=True, env=ENV)
    if p.returncode:
        raise RuntimeError(p.stderr.decode('utf-8', 'replace'))
    return p.stdout


def sha(data):
    return hashlib.sha256(data).hexdigest() if data is not None else None


def read_work(path):
    p = WT / path
    return p.read_bytes() if p.is_file() else None


def blob(ref, path):
    p = subprocess.run(['git', '-C', str(WT), 'show', f'{ref}:{path}'],
                       capture_output=True, env=ENV)
    return p.stdout if p.returncode == 0 else None


def norm(data):
    return data.replace(b'\r\n', b'\n') if data is not None else None


def save_json(name, value):
    (ROOT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def index_path():
    p = Path(git('rev-parse', '--git-path', 'index').decode().strip())
    return p if p.is_absolute() else WT / p


def plan():
    assert git('rev-parse', 'origin/dev_festival').decode().strip() == TARGET, 'Target tip moved; reassign scope first'
    changes = git('diff', '--name-status', BASE, TARGET).decode('utf-8').splitlines()
    entries = []
    for line in changes:
        kind, path = line.split('\t', 1)
        if path.startswith('gdconfig/tsv/'):
            continue
        assert kind in ('A', 'M'), (kind, path)
        assert not any(x in path for x in ['/Protos/', '/CfgProtos/', '/Protobuf/']), path
        entries.append((kind, path))
    assert len(entries) == 13, len(entries)
    changed = set(git('diff', '--name-only', 'HEAD').decode('utf-8').splitlines())
    changed.update(git('ls-files', '--others', '--exclude-standard').decode('utf-8').splitlines())
    protect = {p: sha(read_work(p)) for p in sorted(changed) if not p.startswith('gdconfig/tsv/')}
    rows = []
    for i, (kind, path) in enumerate(entries):
        old, ours, theirs = blob(BASE, path), read_work(path), blob(TARGET, path)
        assert theirs is not None
        effective_ours = ours
        sparse_missing = False
        if old is not None and ours is None:
            flag = git('ls-files', '-v', '--', path).decode('utf-8')
            assert flag.startswith('S '), 'Missing non-sparse file is a real conflict: ' + path
            effective_ours, sparse_missing = old, True
        dest = ROOT / 'files' / f'{i:02d}'
        dest.mkdir(parents=True, exist_ok=True)
        for suffix, data in [('base', old), ('ours', ours), ('theirs', theirs)]:
            if data is not None:
                (dest / suffix).write_bytes(data)
        if sparse_missing:
            (dest / 'effective_ours').write_bytes(effective_ours)
        conflict = False
        if norm(effective_ours) == norm(old):
            result = theirs
            action = 'materialize_sparse_upstream' if sparse_missing else ('upstream_only_ours_matches_base' if old is not None else 'upstream_new_file')
            # Also run textual three-way for the modified existing files.
            if old is not None and b'\x00' not in old + effective_ours + theirs:
                q = subprocess.run(['git', 'merge-file', '-p', str(dest / ('effective_ours' if sparse_missing else 'ours')), str(dest / 'base'), str(dest / 'theirs')], capture_output=True, env=ENV)
                assert q.returncode == 0, (path, q.returncode)
                assert norm(q.stdout) == norm(theirs), path
        elif norm(ours) == norm(theirs):
            result, action = ours, 'already_upstream'
        else:
            assert old is not None and ours is not None and b'\x00' not in old + ours + theirs, path
            q = subprocess.run(['git', 'merge-file', '-p', str(dest / 'ours'), str(dest / 'base'), str(dest / 'theirs')], capture_output=True, env=ENV)
            assert q.returncode in range(0, 128), (path, q.returncode)
            result, conflict = q.stdout, q.returncode != 0
            action = 'conflict_requires_parent' if conflict else 'three_way_merged'
        (dest / 'result').write_bytes(result)
        lfs = result.startswith(b'version https://git-lfs.github.com/spec/v1\n')
        rows.append(dict(path=path, kind=kind, baseSHA256=sha(old), oursSHA256=sha(ours), theirsSHA256=sha(theirs),
                         resultSHA256=sha(result), resultPath=str(dest / 'result'), action=action,
                         conflict=conflict, lfsPointer=lfs, resultBytes=len(result), sparseMissing=sparse_missing))
    value = dict(time=datetime.datetime.now().astimezone().isoformat(), worktree=str(WT), base=BASE, target=TARGET,
                 branch=git('branch', '--show-current').decode().strip(), head=git('rev-parse', 'HEAD').decode().strip(),
                 indexSHA256=sha(index_path().read_bytes()), protectedNonTSV=protect, files=rows,
                 conflicts=[r['path'] for r in rows if r['conflict']], tsvOwnership='parent-only')
    save_json('plan.json', value)
    print(json.dumps({'files':len(rows), 'conflicts':value['conflicts'], 'actions':[{k:r[k] for k in ['path','action','lfsPointer']} for r in rows]},ensure_ascii=False))


def apply():
    p = json.loads((ROOT / 'plan.json').read_text(encoding='utf-8'))
    assert not p['conflicts'], 'Report conflicts before writing'
    assert git('branch', '--show-current').decode().strip() == p['branch']
    assert git('rev-parse', 'HEAD').decode().strip() == p['head']
    assert sha(index_path().read_bytes()) == p['indexSHA256'], 'Index concurrently changed; stop'
    assert all(sha(read_work(r['path'])) == r['oursSHA256'] for r in p['files']), 'Owned file concurrently changed; stop'
    assert all(sha(read_work(path)) == h for path,h in p['protectedNonTSV'].items()), 'Protected non-TSV file concurrently changed; stop'
    for r in p['files']:
        target = WT / r['path']
        content = Path(r['resultPath']).read_bytes()
        assert sha(content) == r['resultSHA256']
        assert not re.search(rb'^(?:<<<<<<< |=======\r?$|>>>>>>> )', content, re.M), r['path']
        if sha(read_work(r['path'])) == sha(content):
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
    owned = {r['path'] for r in p['files']}
    protected = {path:sha(read_work(path)) == h for path,h in p['protectedNonTSV'].items() if path not in owned}
    exact = {r['path']:sha(read_work(r['path'])) == r['resultSHA256'] for r in p['files']}
    upstream = {r['path']:norm(read_work(r['path'])) == norm(blob(TARGET,r['path'])) for r in p['files']}
    checks = {'owned_result_exact':all(exact.values()), 'upstream_delta_exact':all(upstream.values()),
              'protected_non_tsv_unchanged':all(protected.values()),
              'index_unchanged':sha(index_path().read_bytes()) == p['indexSHA256'],
              'head_unchanged':git('rev-parse','HEAD').decode().strip() == p['head'],
              'branch_unchanged':git('branch','--show-current').decode().strip() == p['branch']}
    save_json('verification.json',dict(time=datetime.datetime.now().astimezone().isoformat(), checks=checks,
              passed=all(checks.values()), exact=exact, upstream=upstream, protected=protected,
              writtenFiles=[r['path'] for r in p['files'] if r['oursSHA256'] != r['resultSHA256']],
              noTSVWrites=True, noGeneratedProtocolWrites=True, noIndexWrites=True, noCommitOrPush=True))
    print(json.dumps({'passed':all(checks.values()),'checks':checks,'written':sum(r['oursSHA256'] != r['resultSHA256'] for r in p['files'])},ensure_ascii=False))
    assert all(checks.values())


if __name__ == '__main__':
    assert len(sys.argv) == 2 and sys.argv[1] in ('plan', 'apply')
    {'plan':plan,'apply':apply}[sys.argv[1]]()
