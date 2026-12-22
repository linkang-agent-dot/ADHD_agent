"""Journal-guarded source and runtime rollback for an approved X3 maintenance run.

No reset/clean/checkout. New files are quarantined, unknown writes are rejected.
Runtime commands are explicit argv/cwd records in the approved run journal.
"""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import uuid


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def file_sha(path):
    if not path.exists():
        return None
    assert path.is_file(), 'not a regular file: ' + str(path)
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(4194304), b''):
            h.update(block)
    return h.hexdigest()


def save(path, data):
    tmp = path.with_name(path.name + '.writing')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    os.replace(tmp, path)


class Reader:
    def __init__(self, prefix, env):
        self.p = subprocess.Popen(prefix + ['cat-file', '--batch'], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env)

    def get(self, spec):
        self.p.stdin.write((spec + '\n').encode('utf-8'))
        self.p.stdin.flush()
        raw_header = self.p.stdout.readline()
        if raw_header.endswith(b' missing\n'):
            return None
        header = raw_header.split()
        assert len(header) == 3 and header[1] == b'blob', header
        size = int(header[2])
        chunks = []
        while size:
            block = self.p.stdout.read(min(size, 4194304))
            assert block, 'truncated Git object'
            chunks.append(block)
            size -= len(block)
        assert self.p.stdout.read(1) == b'\n'
        return b''.join(chunks)

    def close(self):
        self.p.stdin.close()
        assert self.p.wait() == 0


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--patch-bundle', required=True)
    ap.add_argument('--journal', required=True)
    ap.add_argument('--run-id', required=True)
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--fixture-mode', action='store_true')
    ap.add_argument('--fault-after-files', type=int, default=0)
    ap.add_argument('--fault-stage', choices=['source-temp-half', 'index-temp-half'])
    a = ap.parse_args()
    bundle, jp = Path(a.patch_bundle).resolve(), Path(a.journal).resolve()
    m = json.loads((bundle / 'files-sha256.json').read_text(encoding='utf-8'))
    j = json.loads(jp.read_text(encoding='utf-8'))
    repo = Path(j['repo']).resolve()
    assert j['run_id'] == a.run_id
    assert j['original_head'] == m['HEAD'] and j['branch'] == m['branch']
    assert not bundle.is_relative_to(repo) and not jp.is_relative_to(repo)
    if a.fixture_mode:
        assert (repo / '.rollback-fixture').is_file(), 'fixture marker required'
        assert str(repo).lower() != r'c:\x3-project'
    else:
        assert a.fault_after_files == 0 and a.fault_stage is None
        assert all(j.get('runtime', {}).get(k) for k in ('stop', 'build', 'start', 'verify')), 'runtime rollback profile incomplete'
    owner = json.loads(Path(j['owner_file']).read_text(encoding='utf-8-sig')).get('current_owner')
    assert owner in (j['session'], j['session'][:8]), 'ownership lost'
    assert file_sha(bundle / 'all-inflight.patch') == m['patch_sha256'], 'patch corruption'
    assert file_sha(bundle / 'git-state/index') == m['original_index_sha256'], 'index backup corruption'
    assert file_sha(bundle / 'git-state/porcelain.nul') == m['original_porcelain_sha256'], 'status backup corruption'
    env0 = os.environ.copy()
    env0['GIT_OPTIONAL_LOCKS'] = '0'

    def live(*args):
        return subprocess.check_output(['git', '-C', str(repo), *args], env=env0)

    gitdir = Path(live('rev-parse', '--absolute-git-dir').decode().strip())
    common = Path(live('rev-parse', '--git-common-dir').decode().strip())
    if not common.is_absolute():
        common = (repo / common).resolve()
    assert live('branch', '--show-current').decode().strip() == j['branch'], 'branch changed'
    current_head = live('rev-parse', 'HEAD').decode().strip()
    assert current_head in set(j['allowed_heads']) | {m['HEAD']}, 'unexpected HEAD'
    current_stage = live('ls-files', '--stage', '-z')
    original_stage = (bundle / 'git-state/ls-files-stage.nul').read_bytes()
    assert sha(current_stage) in set(j['allowed_stage_sha256']) | {sha(original_stage)}, 'unexpected staged edits'
    root = jp.parent / 'rollback'
    root.mkdir(exist_ok=True)
    statefile = root / 'state.json'
    state = json.loads(statefile.read_text(encoding='utf-8')) if statefile.exists() else {'run_id': a.run_id, 'events': []}
    assert state['run_id'] == a.run_id

    def event(phase, **data):
        state['phase'] = phase
        state['events'].append({'at': datetime.datetime.now().astimezone().isoformat(), 'phase': phase, **data})
        save(statefile, state)

    def safe(relative):
        assert '\\' not in relative and ':' not in relative, 'noncanonical Windows path'
        pp = PurePosixPath(relative)
        assert not pp.is_absolute() and '..' not in pp.parts and pp.parts
        assert all(p == p.rstrip(' .') and p.casefold() != '.git' for p in pp.parts)
        reserved = {'CON', 'PRN', 'AUX', 'NUL'} | {'COM' + str(n) for n in range(1, 10)} | {'LPT' + str(n) for n in range(1, 10)}
        assert all(p.split('.')[0].upper() not in reserved for p in pp.parts)
        p = repo / relative
        assert p.suffix.lower() != '.unity', 'scene writes prohibited'
        resolved = p.resolve()
        assert resolved.is_relative_to(repo), 'path escaped repository'
        assert all(s.casefold() != '.git' for s in resolved.relative_to(repo).parts)
        return p

    def own_temporaries():
        result = []
        for item in state.get('temporary_files', []):
            tmp, destination = Path(item['path']), Path(item['destination'])
            assert tmp.parent == destination.parent and tmp.name.startswith('.rollback-' + a.run_id + '-')
            if item['kind'] == 'source':
                assert destination == safe(item['relative'])
            else:
                assert destination.parent == gitdir and destination.name in ('HEAD', 'index', 'ORIG_HEAD')
            result.append(tmp)
        return result

    own_tmp = own_temporaries()

    for name, digest in j.get('scene_sha256', {}).items():
        assert file_sha(repo / name) == digest, 'scene changed; refuse rollback writes: ' + name
    paths = j['paths']
    assert len({r['path'] for r in paths}) == len(paths)
    # Reject every unknown write before restoring even one file.
    for r in paths:
        p = safe(r['path'])
        assert file_sha(p) in set(r['allowed_after_sha256']) | {r['before_sha256']}, 'unknown later edit: ' + r['path']
    known = {r['path'] for r in paths} | {t.relative_to(repo).as_posix() for t in own_tmp if t.is_relative_to(repo) and not t.is_relative_to(gitdir)}
    tokens = live('status', '--porcelain=v1', '-z', '-uall').split(b'\0')
    i = 0
    while i < len(tokens):
        row = tokens[i]
        i += 1
        if not row:
            continue
        name = row[3:].decode('utf-8')
        assert name in known, 'unknown dirty path: ' + name
        if b'R' in row[:2] or b'C' in row[:2]:
            assert tokens[i].decode('utf-8') in known
            i += 1
    metadata = j.get('transaction_metadata', {})
    for name, item in metadata.items():
        assert name in ('MERGE_HEAD', 'MERGE_MSG', 'MERGE_MODE', 'AUTO_MERGE', 'ORIG_HEAD')
        assert file_sha(gitdir / name) in set(item['allowed_after_sha256']) | {item['before_sha256']}, 'unknown transaction metadata: ' + name

    def recheck():
        current_owner = json.loads(Path(j['owner_file']).read_text(encoding='utf-8-sig')).get('current_owner')
        assert current_owner in (j['session'], j['session'][:8]), 'ownership changed'
        assert live('branch', '--show-current').decode().strip() == j['branch'], 'branch changed'
        head = live('rev-parse', 'HEAD').decode().strip()
        assert head in set(j['allowed_heads']) | {m['HEAD']}, 'HEAD changed outside journal'
        assert sha(live('ls-files', '--stage', '-z')) in set(j['allowed_stage_sha256']) | {sha(original_stage)}, 'staged state changed outside journal'
        for r in paths:
            assert file_sha(safe(r['path'])) in set(r['allowed_after_sha256']) | {r['before_sha256']}, 'unknown later edit: ' + r['path']
        for name, digest in j.get('scene_sha256', {}).items():
            assert file_sha(repo / name) == digest, 'scene changed'
        for name, item in metadata.items():
            assert file_sha(gitdir / name) in set(item['allowed_after_sha256']) | {item['before_sha256']}, 'metadata changed: ' + name
        allowed_dirty = {r['path'] for r in paths} | {t.relative_to(repo).as_posix() for t in own_temporaries() if t.is_relative_to(repo) and not t.is_relative_to(gitdir)}
        chunks = live('status', '--porcelain=v1', '-z', '-uall').split(b'\0')
        n = 0
        while n < len(chunks):
            row = chunks[n]
            n += 1
            if not row:
                continue
            assert row[3:].decode('utf-8') in allowed_dirty, 'new unrelated dirty path'
            if b'R' in row[:2] or b'C' in row[:2]:
                assert chunks[n].decode('utf-8') in allowed_dirty
                n += 1
        return head
    # Reconstruct solely from H and the binary patch, independent of old scratch.
    objects = root / 'objects'
    objects.mkdir(exist_ok=True)
    env = env0.copy()
    env.update({'GIT_INDEX_FILE': str(root / 'recovery.index'), 'GIT_OBJECT_DIRECTORY': str(objects),
                'GIT_ALTERNATE_OBJECT_DIRECTORIES': str(common / 'objects')})
    prefix = ['git', '--git-dir', str(gitdir), '--work-tree', str(root), '-c', 'core.autocrlf=false',
              '-c', 'core.safecrlf=false', '-c', 'filter.lfs.required=false', '-c', 'filter.lfs.process=',
              '-c', 'filter.lfs.clean=', '-c', 'filter.lfs.smudge=']

    def isolated(*args):
        return subprocess.check_output(prefix + list(args), env=env, stderr=subprocess.PIPE)

    isolated('read-tree', m['HEAD'])
    isolated('apply', '--cached', '--binary', '--whitespace=nowarn', str(bundle / 'all-inflight.patch'))
    recovery_tree = isolated('write-tree').decode().strip()
    assert recovery_tree == m['applied_tree'], 'reconstructed tree mismatch'
    snapshot_rows = {r['path']: r for r in m['files']}
    reader = Reader(prefix, env)

    def original(r):
        if not r['before_exists']:
            return None
        if r['path'] in snapshot_rows:
            raw = reader.get(recovery_tree + ':' + r['path'])
        else:
            raw = reader.get(m['HEAD'] + ':' + r['path'])
            assert raw is not None, 'missing original baseline object: ' + r['path']
            if raw.startswith(b'version https://git-lfs.github.com/spec/v1\n'):
                pointer = dict(l.split(' ', 1) for l in raw.decode().splitlines())
                oid = pointer['oid'].removeprefix('sha256:')
                p = Path(j.get('lfs_storage', str(common / 'lfs'))) / 'objects' / oid[:2] / oid[2:4] / oid
                raw = p.read_bytes()
                assert sha(raw) == oid and len(raw) == int(pointer['size'])
            if r.get('before_transform') == 'crlf':
                raw = raw.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')
        assert raw is not None and sha(raw) == r['before_sha256'], 'original data cannot be reproduced: ' + r['path']
        return raw

    # Validate every recovery preimage before any source writes.
    for r in paths:
        original(r)
    for r in m['files']:
        raw = reader.get(recovery_tree + ':' + r['path'])
        assert raw is not None and len(raw) == r['bytes'] and sha(raw) == r['sha256']
    event('dry_run_pass', recovery_tree=recovery_tree, files=len(paths))
    if a.dry_run:
        reader.close()
        print(json.dumps({'dry_run': True, 'recovery_tree': recovery_tree, 'files': len(paths)}))
        return

    def hooks(phase):
        for n, cmd in enumerate(j.get('runtime', {}).get(phase, [])):
            assert isinstance(cmd['argv'], list) and all(isinstance(v, str) for v in cmd['argv'])
            logfile = root / (phase + '-' + str(n) + '-' + str(len(state['events'])) + '.log')
            with logfile.open('wb') as f:
                result = subprocess.run(cmd['argv'], cwd=cmd['cwd'], stdout=f, stderr=subprocess.STDOUT, env=env0)
            event(phase + '_command', index=n, exit_code=result.returncode, log=str(logfile))
            assert result.returncode == 0, 'runtime rollback failed: ' + phase

    def atomic_bytes(destination, raw, kind, relative=None):
        # Journal the name BEFORE creating it, so even a half-written file can be
        # recognized and quarantined on the next invocation without damaging index.
        tmp = destination.with_name('.rollback-' + a.run_id + '-' + uuid.uuid4().hex + '.tmp')
        item = {'path': str(tmp), 'destination': str(destination), 'kind': kind}
        if relative is not None:
            item['relative'] = relative
        state.setdefault('temporary_files', []).append(item)
        event('temporary_registered', path=str(tmp))
        with tmp.open('xb') as f:
            if (kind == 'index' and a.fault_stage == 'index-temp-half') or (kind == 'source' and a.fault_stage == 'source-temp-half'):
                f.write(raw[:max(1, len(raw) // 2)])
                f.flush()
                os.fsync(f.fileno())
                raise RuntimeError('fixture interruption during atomic temporary write')
            f.write(raw)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, destination)

    def quarantine_temporaries():
        for n, tmp in enumerate(own_temporaries()):
            if tmp.exists():
                dest = root / 'interrupted-temporaries' / (str(n) + '-' + tmp.name)
                assert dest.resolve().is_relative_to(root.resolve()) and not dest.exists()
                dest.parent.mkdir(exist_ok=True)
                shutil.move(str(tmp), str(dest))
                event('interrupted_temporary_retained', path=str(dest))

    try:
        recheck()
        hooks('stop')
        # Stop hooks can take time or fail; repeat the complete guard immediately
        # before the first source mutation, rather than discovering a late path later.
        recheck()
        quarantine_temporaries()
        changed = 0
        for r in paths:
            p = safe(r['path'])
            actual = file_sha(p)
            assert actual in set(r['allowed_after_sha256']) | {r['before_sha256']}, 'edit after preflight: ' + r['path']
            if actual == r['before_sha256']:
                continue
            raw = original(r)
            if raw is None:
                dst = root / 'quarantine' / r['path']
                assert dst.resolve().is_relative_to(root.resolve())
                dst.parent.mkdir(parents=True, exist_ok=True)
                assert not dst.exists(), 'quarantine collision'
                shutil.move(str(p), str(dst))
            else:
                p.parent.mkdir(parents=True, exist_ok=True)
                atomic_bytes(p, raw, 'source', r['path'])
            assert file_sha(p) == r['before_sha256']
            changed += 1
            event('file_restored', path=r['path'])
            if a.fault_after_files and changed >= a.fault_after_files:
                raise RuntimeError('fixture interruption after file restore')
        current_head = recheck()
        if current_head != m['HEAD']:
            live('update-ref', 'refs/heads/' + j['branch'], m['HEAD'], current_head)
        event('ref_restored')
        recheck()
        # Quarantine only metadata explicitly recorded by this maintenance run.
        for name, item in metadata.items():
            path = gitdir / name
            if name == 'ORIG_HEAD' and (bundle / 'git-state/ORIG_HEAD').is_file():
                atomic_bytes(path, (bundle / 'git-state/ORIG_HEAD').read_bytes(), 'metadata')
            elif not item['before_exists'] and path.exists():
                dest = root / 'transaction-metadata' / name
                dest.parent.mkdir(exist_ok=True)
                if not dest.exists():
                    shutil.move(str(path), str(dest))
                else:
                    assert dest.read_bytes() == path.read_bytes()
                    # A duplicate is retained under an event-specific name, never deleted.
                    shutil.move(str(path), str(dest) + '.' + str(len(state['events'])))
            elif item['before_exists']:
                assert file_sha(path) == item['before_sha256'], 'existing metadata has no original payload: ' + name
        recheck()
        atomic_bytes(gitdir / 'HEAD', (bundle / 'git-state/HEAD').read_bytes(), 'metadata')
        atomic_bytes(gitdir / 'index', (bundle / 'git-state/index').read_bytes(), 'index')
        event('metadata_restored')

        def source_verify():
            recheck()
            assert live('rev-parse', 'HEAD').decode().strip() == m['HEAD']
            assert live('branch', '--show-current').decode().strip() == m['branch']
            for r in paths:
                assert file_sha(safe(r['path'])) == r['before_sha256'], 'source restore mismatch: ' + r['path']
            for r in m['files']:
                assert file_sha(repo / r['path']) == r['sha256']
            for name, digest in j.get('scene_sha256', {}).items():
                assert file_sha(repo / name) == digest
            assert live('status', '--porcelain=v1', '-z', '-uall') == (bundle / 'git-state/porcelain.nul').read_bytes()
            assert (gitdir / 'index').read_bytes() == (bundle / 'git-state/index').read_bytes()

        source_verify()
        event('source_verified')
        hooks('build')
        # Rebuilding must not change protected source; ignored outputs may differ.
        source_verify()
        hooks('start')
        hooks('verify')
        source_verify()
        event('complete', source_verified=True, runtime_profile_verified=not a.fixture_mode or bool(j.get('runtime')))
        reader.close()
        print(json.dumps({'restored': True, 'HEAD': m['HEAD'], 'status_sha256': m['original_porcelain_sha256'],
                          'runtime_hooks': bool(j.get('runtime')), 'state': str(statefile)}))
    except BaseException as exc:
        event('failed', reason=str(exc))
        reader.close()
        raise


if __name__ == '__main__':
    main()
