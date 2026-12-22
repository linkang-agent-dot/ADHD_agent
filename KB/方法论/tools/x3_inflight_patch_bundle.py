"""Create a raw-content Git binary patch including untracked snapshot files.

All temporary Git objects/index files live in --scratch; live repository is read only.
Tests application against HEAD using an isolated index and checks every SHA256.
Does not perform a live restore, checkout, merge, cleanup, or runtime operations.
"""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(4 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--snapshot', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--scratch', required=True)
    a = ap.parse_args()
    snap, out, scratch = (Path(v).resolve() for v in (a.snapshot, a.out, a.scratch))
    m = json.loads((snap / 'manifest.json').read_text(encoding='utf-8'))
    assert m['verified'], 'unverified snapshot'
    repo = Path(m['repo']).resolve()
    for path in (out, scratch):
        assert not path.exists(), 'new directories required'
        assert path.parent.is_dir()
        assert not path.is_relative_to(repo), 'no output inside live repository'
        assert not path.is_relative_to(snap), 'preserve snapshot'
    assert not out.is_relative_to(scratch) and not scratch.is_relative_to(out)
    rows = m['files']
    assert len({r['path'] for r in rows}) == len(rows)
    assert all(r['status'] in (' M', '??') and r['exists'] for r in rows), 'unsupported status; explicit handling required'
    assert all(not r['path'].lower().endswith('.unity') for r in rows), 'scene payload not authorized'
    env0 = os.environ.copy()
    env0['GIT_OPTIONAL_LOCKS'] = '0'

    def live(*args):
        return subprocess.check_output(['git', '-C', str(repo), *args], env=env0)

    gitdir = Path(live('rev-parse', '--absolute-git-dir').decode().strip())
    common = Path(live('rev-parse', '--git-common-dir').decode().strip())
    if not common.is_absolute():
        common = (repo / common).resolve()
    index_before = (gitdir / 'index').read_bytes()
    head_before = live('rev-parse', 'HEAD')
    branch_before = live('branch', '--show-current')
    status_before = live('status', '--porcelain=v1', '-z', '-uall')
    assert head_before.decode().strip() == m['HEAD'], 'HEAD changed since snapshot'
    assert hashlib.sha256(index_before).hexdigest() == m['index_sha256'], 'index changed'
    assert hashlib.sha256(status_before).hexdigest() == m['porcelain_sha256'], 'status changed'
    for r in rows:
        assert digest(snap / 'files' / r['path']) == r['sha256'], 'backup drift: ' + r['path']
    out.mkdir()
    scratch.mkdir()
    (scratch / 'objects').mkdir()
    env = env0.copy()
    env.update({
        'GIT_INDEX_FILE': str(scratch / 'index'),
        'GIT_OBJECT_DIRECTORY': str(scratch / 'objects'),
        'GIT_ALTERNATE_OBJECT_DIRECTORIES': str(common / 'objects'),
    })
    prefix = ['git', '--git-dir', str(gitdir), '--work-tree', str(scratch),
              '-c', 'core.autocrlf=false', '-c', 'core.safecrlf=false',
              '-c', 'filter.lfs.required=false', '-c', 'filter.lfs.process=',
              '-c', 'filter.lfs.clean=', '-c', 'filter.lfs.smudge=']

    def git(*args, data=None):
        return subprocess.check_output(prefix + list(args), input=data, env=env, stderr=subprocess.PIPE)

    git('read-tree', m['HEAD'])
    wanted = {r['path'] for r in rows}
    modes = {}
    for record in (snap / 'git-state' / 'ls-files-stage.nul').read_bytes().split(b'\0'):
        if not record:
            continue
        left, name = record.split(b'\t', 1)
        name = name.decode('utf-8')
        if name in wanted:
            mode, oid, stage = left.decode().split()
            assert stage == '0', 'unmerged snapshot index'
            modes[name] = mode
    lines = []
    for r in rows:
        path = str(snap / 'files' / r['path']).replace('\\', '/')
        assert '\n' not in path and '\r' not in path
        lines.append('"' + path.replace('"', '\\"') + '"')
    hashes = git('hash-object', '-w', '--no-filters', '--stdin-paths',
                 data=('\n'.join(lines) + '\n').encode('utf-8')).decode().splitlines()
    assert len(hashes) == len(rows)
    records = []
    for r, oid in zip(rows, hashes):
        mode = modes.get(r['path'], '100644')
        r['raw_git_blob'] = oid
        r['git_mode'] = mode
        records.append((mode + ' ' + oid + '\t' + r['path']).encode('utf-8') + b'\0')
    git('update-index', '-z', '--index-info', data=b''.join(records))
    expected_tree = git('write-tree').decode().strip()
    patch = out / 'all-inflight.patch'
    with patch.open('wb') as f:
        subprocess.run(prefix + ['diff', '--binary', '--full-index', '--no-ext-diff', '--no-textconv',
                                 m['HEAD'], expected_tree, '--'], stdout=f, stderr=subprocess.PIPE,
                       env=env, check=True)
    changed = [s.decode('utf-8') for s in git('diff', '--name-only', '-z', m['HEAD'], expected_tree, '--').split(b'\0') if s]
    assert set(changed).issubset(wanted), 'patch escaped snapshot scope'
    # Apply from the original baseline, using only temporary objects/index.
    git('read-tree', m['HEAD'])
    check_log = git('apply', '--cached', '--check', '--binary', str(patch))
    apply_log = git('apply', '--cached', '--binary', '--whitespace=nowarn', str(patch))
    actual_tree = git('write-tree').decode().strip()
    assert actual_tree == expected_tree, 'patch round-trip tree mismatch'
    # Independently decode the applied tree's blobs to SHA256; do not trust SHA1 alone.
    applied = {}
    for record in git('ls-files', '--stage', '-z').split(b'\0'):
        if not record:
            continue
        left, name = record.split(b'\t', 1)
        name = name.decode('utf-8')
        if name in wanted:
            mode, oid, stage = left.decode().split()
            assert stage == '0'
            applied[name] = (mode, oid)
    assert len(applied) == len(rows)
    proc = subprocess.Popen(prefix + ['cat-file', '--batch'], stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env)
    for r in rows:
        mode, oid = applied[r['path']]
        assert mode == r['git_mode']
        proc.stdin.write((oid + '\n').encode('ascii'))
        proc.stdin.flush()
        header = proc.stdout.readline().decode().strip().split()
        assert len(header) == 3 and header[1] == 'blob'
        remaining = size = int(header[2])
        h = hashlib.sha256()
        while remaining:
            block = proc.stdout.read(min(remaining, 4 * 1024 * 1024))
            assert block, 'truncated cat-file output'
            h.update(block)
            remaining -= len(block)
        assert proc.stdout.read(1) == b'\n'
        assert size == r['bytes'] and h.hexdigest() == r['sha256'], 'restored content mismatch: ' + r['path']
    proc.stdin.close()
    assert proc.wait() == 0
    shutil.copytree(snap / 'git-state', out / 'git-state')
    result = {
        'created_at': datetime.datetime.now().astimezone().isoformat(),
        'source_snapshot': str(snap), 'repo': str(repo), 'HEAD': m['HEAD'], 'branch': m['branch'],
        'file_count': len(rows), 'untracked_count': sum(r['status'] == '??' for r in rows),
        'patch_changed_paths': len(changed), 'patch_bytes': patch.stat().st_size,
        'patch_sha256': digest(patch), 'expected_tree': expected_tree, 'applied_tree': actual_tree,
        'all_files_roundtrip_sha256_passed': True, 'files': rows,
        'original_index_sha256': m['index_sha256'], 'original_porcelain_sha256': m['porcelain_sha256'],
        'scratch': str(scratch), 'live_restore_implemented': False,
        'scope': 'raw physical file bytes, including untracked and binary; clean baseline files from H remain unchanged; no Library/bin or runtime snapshot',
        'formal_exclusive_snapshot': bool(m.get('formal_exclusive_snapshot', False)),
    }
    assert (gitdir / 'index').read_bytes() == index_before
    assert live('rev-parse', 'HEAD') == head_before
    assert live('branch', '--show-current') == branch_before
    assert live('status', '--porcelain=v1', '-z', '-uall') == status_before
    result['live_HEAD_index_branch_status_unchanged'] = True
    (out / 'files-sha256.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (out / 'roundtrip.log').write_bytes(check_log + apply_log + ('\nTREE=' + actual_tree + '\nSHA256_PASS=' + str(len(rows)) + '\n').encode())
    print(json.dumps({k: v for k, v in result.items() if k != 'files'}, ensure_ascii=False))


if __name__ == '__main__':
    main()
