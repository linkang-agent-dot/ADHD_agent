"""Offline, reversible working-tree integration. Never checkout, commit, or write .unity.

snapshot captures dirty files and target-delta originals, including their SHA256;
plan stages file-level three-way merges outside the live project;
verify checks that the baseline has not moved;
apply requires a conflict-free plan and ownership, then restores exact originals on request.
Build/Play/recording are separate bridge operations, deliberately never automatic here.
"""
import argparse
import datetime
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys


def run(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args])


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def safe_path(repo, relative):
    p = (repo / relative).resolve()
    if not p.is_relative_to(repo.resolve()) or p.suffix.lower() == '.unity':
        raise RuntimeError(f'Forbidden write/copy path: {relative}')
    return p


def status_paths(raw):
    entries = raw.split(b'\0')
    result = []
    i = 0
    while i < len(entries):
        entry = entries[i]
        i += 1
        if not entry:
            continue
        result.append(entry[3:].decode('utf-8'))
        if entry[:1] in (b'R', b'C') or entry[1:2] in (b'R', b'C'):
            result.append(entries[i].decode('utf-8'))
            i += 1
    return result


def current(repo):
    return run(repo, 'status', '--porcelain=v1', '-uall', '-z')


def owner_check(args):
    if not args.owner_file or not args.session:
        raise RuntimeError('apply/restore require --owner-file and --session')
    owner = str(load(pathlib.Path(args.owner_file)).get('current_owner', ''))
    if owner != args.session and owner != args.session[:8]:
        raise RuntimeError(f'Shared Unity belongs to {owner}, not {args.session}')


def verify_baseline(args, manifest):
    repo, root = pathlib.Path(args.repo), pathlib.Path(args.out)
    assert run(repo, 'rev-parse', 'HEAD').decode().strip() == manifest['head'], 'HEAD changed'
    assert current(repo) == (root / 'status_before.z').read_bytes(), 'porcelain changed'
    index = pathlib.Path(run(repo, 'rev-parse', '--path-format=absolute', '--git-path', 'index').decode().strip())
    assert sha(index.read_bytes()) == manifest['index_sha256'], 'git index changed'
    for relative, info in manifest['files'].items():
        p = repo / relative
        if info['exists']:
            assert p.is_file() and sha(p.read_bytes()) == info['sha256'], f'Baseline bytes changed: {relative}'
        else:
            assert not p.exists(), f'Previously absent path now exists: {relative}'
    for relative, digest in manifest['scene_sha256'].items():
        assert sha((repo / relative).read_bytes()) == digest, f'Scene changed: {relative}'


def snapshot(args):
    repo, root = pathlib.Path(args.repo), pathlib.Path(args.out)
    root.mkdir(parents=True, exist_ok=True)
    assert not (root / 'baseline.json').exists(), 'Use a fresh output directory'
    raw = current(repo)
    entries = [x for x in raw.split(b'\0') if x]
    assert len(entries) == args.expect_count, (len(entries), args.expect_count)
    head = run(repo, 'rev-parse', 'HEAD').decode().strip()
    target = run(repo, 'rev-parse', args.target).decode().strip()
    delta = run(repo, 'diff', '--name-only', '-z', head, target).decode().split('\0')
    # Docs and tool definitions do not belong in the running game overlay.
    delta = sorted(p for p in delta if p.startswith(('client/', 'server/', 'gdconfig/')))
    forbidden = [p for p in delta if pathlib.Path(p).suffix.lower() == '.unity']
    assert not forbidden, f'Target changes scenes; manual review required: {forbidden}'
    paths = sorted(set(status_paths(raw) + delta))
    index = pathlib.Path(run(repo, 'rev-parse', '--path-format=absolute', '--git-path', 'index').decode().strip())
    manifest = {'at': datetime.datetime.now().astimezone().isoformat(), 'repo': str(repo.resolve()),
                'head': head, 'branch': run(repo, 'branch', '--show-current').decode().strip(),
                'target': target, 'status_count': len(entries), 'index_sha256': sha(index.read_bytes()),
                'files': {}, 'delta': delta, 'scene_sha256': {}}
    (root / 'status_before.z').write_bytes(raw)
    for relative in paths:
        p = repo / relative
        if p.suffix.lower() == '.unity':
            if p.is_file():
                manifest['scene_sha256'][relative] = sha(p.read_bytes())
            continue
        safe_path(repo, relative)
        assert not p.is_symlink(), f'Symlink requires review: {relative}'
        info = {'exists': p.exists()}
        if p.exists():
            assert p.is_file(), f'Directory requires review: {relative}'
            raw_file = p.read_bytes()
            info.update(sha256=sha(raw_file), size=len(raw_file))
            destination = root / 'original' / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(raw_file)
        manifest['files'][relative] = info
    for name in run(repo, 'ls-files', '-z', '*.unity').decode().split('\0'):
        if name and (repo / name).is_file():
            manifest['scene_sha256'][name] = sha((repo / name).read_bytes())
    save(root / 'baseline.json', manifest)
    verify_baseline(args, manifest)
    print(f"Snapshot verified: {len(manifest['files'])} files, {len(entries)} status entries; no scene copied")


_readers = {}


def blob(repo, ref, relative):
    # One streaming Git process avoids thousands of Windows process launches.
    key = str(repo.resolve())
    if key not in _readers:
        _readers[key] = subprocess.Popen(['git','-C',key,'cat-file','--batch'],
                                         stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    process = _readers[key]
    process.stdin.write(f'{ref}:{relative}\n'.encode('utf-8'))
    process.stdin.flush()
    header = process.stdout.readline()
    if header.endswith(b' missing\n'):
        return None
    parts = header.split()
    assert len(parts) == 3 and parts[1] == b'blob', f'Unexpected Git object: {header!r}'
    remaining = int(parts[2])
    chunks = []
    while remaining:
        part = process.stdout.read(remaining)
        assert part, 'Git batch stream ended unexpectedly'
        chunks.append(part)
        remaining -= len(part)
    assert process.stdout.read(1) == b'\n'
    return b''.join(chunks)


def materialize(repo, raw):
    if raw and raw.startswith(b'version https://git-lfs.github.com/spec/v1\n'):
        pointer = dict(line.split(' ',1) for line in raw.decode().splitlines())
        digest = pointer['oid'].removeprefix('sha256:')
        common = pathlib.Path(run(repo,'rev-parse','--path-format=absolute','--git-common-dir').decode().strip())
        override = subprocess.run(['git','-C',str(repo),'config','--path','--get','lfs.storage'],capture_output=True)
        storage = pathlib.Path(override.stdout.decode().strip()) if override.returncode == 0 else common/'lfs'
        if not storage.is_absolute():
            storage = common/storage
        local = storage/'objects'/digest[:2]/digest[2:4]/digest
        assert local.is_file(), f'LFS object not cached locally: {digest}; fetch explicitly outside offline plan'
        contents = local.read_bytes()
        assert sha(contents) == digest and len(contents) == int(pointer['size']), 'LFS object failed verification'
        return contents
    return raw


def msgid_union(base, ours, theirs):
    def parse(raw):
        byid, byname = {}, {}
        for line in raw.decode('utf-8-sig').splitlines():
            parts = line.split()
            assert len(parts) == 2 and parts[0].isdigit(), f'Unrecognized msgid line: {line}'
            number, name = int(parts[0]), parts[1]
            assert number not in byid or byid[number] == name, f'duplicate msgid {number}'
            assert name not in byname or byname[name] == number, f'renumbered message {name}'
            byid[number], byname[name] = name, number
        return byid, byname
    oi, on = parse(ours)
    ti, tn = parse(theirs)
    for number in oi.keys() & ti.keys():
        assert oi[number] == ti[number], f'STOP same msgid, different meaning: {number}'
    for name in on.keys() & tn.keys():
        assert on[name] == tn[name], f'STOP same message, different number: {name}'
    seen = set(tn)
    additions = [line for line in ours.decode('utf-8-sig').splitlines() if line.split()[1] not in seen]
    return theirs.rstrip(b'\r\n') + b'\n' + ('\n'.join(additions) + ('\n' if additions else '')).encode()


def plan(args):
    repo, root = pathlib.Path(args.repo), pathlib.Path(args.out)
    manifest = load(root / 'baseline.json')
    verify_baseline(args, manifest)
    result = {'head': manifest['head'], 'target': manifest['target'], 'files': [], 'conflicts': [],
              'tool_sha256': sha(pathlib.Path(__file__).read_bytes())}
    tmp = root / 'threeway'
    tmp.mkdir(exist_ok=True)
    for relative in manifest['delta']:
        safe_path(repo, relative)
        try:
            base = materialize(repo, blob(repo, manifest['head'], relative))
            theirs = materialize(repo, blob(repo, manifest['target'], relative))
        except AssertionError as exc:
            result['conflicts'].append({'path':relative,'reason':str(exc)})
            continue
        original = root / 'original' / relative
        ours = original.read_bytes() if original.is_file() else None
        method = ''
        if ours == theirs or base == theirs:
            continue
        if ours == base:
            merged, method = theirs, 'target-only change'
        elif relative.endswith('/msgid.def') and ours is not None and theirs is not None:
            try:
                merged, method = msgid_union(base, ours, theirs), 'semantic msgid union'
            except AssertionError as exc:
                result['conflicts'].append({'path': relative, 'reason': str(exc)})
                continue
        elif base is None or ours is None or theirs is None:
            result['conflicts'].append({'path': relative, 'reason': 'add/add or delete/modify requires review'})
            continue
        elif pathlib.Path(relative).suffix.lower() in {'.bytes','.png','.jpg','.jpeg','.mp4','.dll','.pdb','.fbx','.bin','.zip','.ttf','.otf'} or b'\0' in base + ours + theirs:
            result['conflicts'].append({'path': relative, 'reason': 'both sides changed binary'})
            continue
        else:
            for name, raw in [('base', base), ('ours', ours), ('theirs', theirs)]:
                (tmp / name).write_bytes(raw.replace(b'\r\n', b'\n'))
            proc = subprocess.run(['git', 'merge-file', '-p', str(tmp/'ours'), str(tmp/'base'), str(tmp/'theirs')], capture_output=True)
            merged, method = proc.stdout, 'git merge-file three-way'
            if proc.returncode:
                destination = root / 'conflicted' / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(merged)
                result['conflicts'].append({'path': relative, 'reason': 'three-way conflict', 'returncode': proc.returncode})
                continue
            if b'\r\n' in ours and ours.count(b'\r\n') == ours.count(b'\n'):
                merged = merged.replace(b'\n', b'\r\n')
        entry = {'path': relative, 'method': method, 'delete': merged is None,
                 'before_sha256': sha(ours) if ours is not None else None,
                 'after_sha256': sha(merged) if merged is not None else None}
        if merged is not None:
            destination = root / 'staged' / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(merged)
        result['files'].append(entry)
    verify_baseline(args, manifest)
    save(root / 'plan.json', result)
    print(f"Offline plan: {len(result['files'])} mergeable files, {len(result['conflicts'])} unresolved; main untouched")
    return 2 if result['conflicts'] else 0


def apply(args):
    owner_check(args)
    root, repo = pathlib.Path(args.out), pathlib.Path(args.repo)
    manifest, integration = load(root/'baseline.json'), load(root/'plan.json')
    assert integration.get('tool_sha256') == sha(pathlib.Path(__file__).read_bytes()), 'Plan predates current tool; rerun plan'
    assert not integration['conflicts'], 'Resolve every conflict offline first; no bulk side selection'
    assert integration['head'] == manifest['head'] and integration['target'] == manifest['target']
    verify_baseline(args, manifest)
    gate = load(root/'protocol_gate.json')
    assert gate['passed'] and not gate['conflicts'], 'Protocol number gate has not passed'
    assert gate['head'] == manifest['head'] and gate['target'] == manifest['target'], 'Stale protocol gate'
    assert gate['status_sha256'] == sha((root/'status_before.z').read_bytes()), 'Protocol gate uses another baseline'
    for relative, digest in gate['source_hashes'].items():
        source = repo/relative
        actual = sha(source.read_bytes()) if source.is_file() and source.stat().st_size else None
        assert actual == digest, f'Protocol changed after gate: {relative}'
    staged_gate = load(root/'protocol_staged_gate.json')
    assert staged_gate['passed'] and staged_gate['staged_verified'], 'Final staged protocol gate not passed'
    assert staged_gate['head'] == manifest['head'] and staged_gate['target'] == manifest['target']
    staged_entries = {entry['path']: entry for entry in integration['files']}
    for relative, digest in staged_gate['staged_source_hashes'].items():
        entry = staged_entries.get(relative)
        source = root/'staged'/relative if entry else repo/relative
        actual = None if entry and entry['delete'] else sha(source.read_bytes()) if source.is_file() and source.stat().st_size else None
        assert actual == digest, f'Staged protocol changed after gate: {relative}'
    # Crash recovery journal is durable before the first mutation.
    assert not (root/'applied.json').exists(), 'Existing application journal requires review'
    save(root/'applied.json', {'at': datetime.datetime.now().astimezone().isoformat(), 'files': integration['files']})
    for entry in integration['files']:
        owner_check(args)
        path = safe_path(repo, entry['path'])
        if entry['delete']:
            if path.exists():
                path.unlink()
        else:
            data = (root/'staged'/entry['path']).read_bytes()
            assert sha(data) == entry['after_sha256']
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    print('Applied staged merge. Build/Play require separate bridge verification; do not claim runtime success.')


def restore(args):
    owner_check(args)
    root, repo = pathlib.Path(args.out), pathlib.Path(args.repo)
    manifest, applied = load(root/'baseline.json'), load(root/'applied.json')
    # Fail before the first write if another window changed Git/scene state.
    assert run(repo, 'rev-parse', 'HEAD').decode().strip() == manifest['head'], 'HEAD changed; restore stopped before writes'
    index = pathlib.Path(run(repo, 'rev-parse', '--path-format=absolute', '--git-path', 'index').decode().strip())
    assert sha(index.read_bytes()) == manifest['index_sha256'], 'Index changed; restore stopped before writes'
    for relative, digest in manifest['scene_sha256'].items():
        assert sha((repo/relative).read_bytes()) == digest, f'Scene changed; restore stopped before writes: {relative}'
    applied_paths = {entry['path'] for entry in applied['files']}
    known_paths = set(manifest['files']) | applied_paths | set(manifest['scene_sha256'])
    assert set(status_paths(current(repo))) <= known_paths, 'New unrelated dirty path; restore stopped before writes'
    for relative, info in manifest['files'].items():
        if relative in applied_paths:
            continue
        path = repo/relative
        actual = sha(path.read_bytes()) if path.is_file() else None
        assert actual == info.get('sha256'), f'Unrelated baseline edit; restore stopped before writes: {relative}'
    # Any unrelated post-apply edit is protected; restore is never a blind overwrite.
    for entry in applied['files']:
        path = safe_path(repo, entry['path'])
        actual = sha(path.read_bytes()) if path.exists() else None
        assert actual in (entry['before_sha256'], entry['after_sha256']), f'Unrecognized later edit: {path}'
    for entry in reversed(applied['files']):
        owner_check(args)
        path = safe_path(repo, entry['path'])
        original = root/'original'/entry['path']
        if entry['before_sha256'] is None:
            if path.exists():
                path.unlink()
        else:
            data = original.read_bytes()
            assert sha(data) == entry['before_sha256']
            path.write_bytes(data)
    verify_baseline(args, manifest)
    save(root/'restored.json', {'at': datetime.datetime.now().astimezone().isoformat(), 'verified': True,
                              'head': manifest['head'], 'status_count': manifest['status_count']})
    print('Restored exact original bytes, porcelain, HEAD, index and scene hashes. Verify MVID/preferences via bridge separately.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['snapshot', 'plan', 'verify', 'apply', 'restore'])
    parser.add_argument('--repo', required=True)
    parser.add_argument('--out', required=True, help='Fresh external staging/backup directory')
    parser.add_argument('--target', default='origin/dev_festival_11')
    parser.add_argument('--expect-count', type=int, default=1318)
    parser.add_argument('--owner-file')
    parser.add_argument('--session')
    args = parser.parse_args()
    assert not pathlib.Path(args.out).resolve().is_relative_to(pathlib.Path(args.repo).resolve()), 'Output must be outside live repo'
    if args.action == 'verify':
        verify_baseline(args, load(pathlib.Path(args.out)/'baseline.json'))
        print('Exact baseline unchanged')
        return 0
    return globals()[args.action](args) or 0


if __name__ == '__main__':
    sys.exit(main())
