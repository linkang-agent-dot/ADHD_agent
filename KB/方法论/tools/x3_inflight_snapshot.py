"""Read-only Git/workspace snapshot of porcelain entries, not a full repository backup.

Creates a new external directory only. No restore, cleanup, stash or ref mutation.
The copied files are authoritative; tracked.patch supplements them and omits untracked.
"""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(4 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def entries(raw):
    tokens, result, i = raw.split(b'\0'), [], 0
    while i < len(tokens):
        row = tokens[i]
        i += 1
        if not row:
            continue
        state, name = row[:2].decode('ascii'), row[3:].decode('utf-8')
        old = None
        if 'R' in state or 'C' in state:
            old = tokens[i].decode('utf-8')
            i += 1
        pp = PurePosixPath(name)
        assert not pp.is_absolute() and '..' not in pp.parts, name
        assert pp.parts[0] != '.git', name
        result.append({'status': state, 'path': name, 'original_path': old})
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--expect-count', required=True, type=int)
    ap.add_argument('--reserve-gib', type=float, default=8)
    a = ap.parse_args()
    repo, out = Path(a.repo).resolve(), Path(a.out).resolve()
    assert not out.is_relative_to(repo), 'backup must be outside source repository'
    assert not out.exists(), 'new backup directory required; existing backups are never overwritten'
    assert out.parent.is_dir(), 'backup parent must already exist'
    env = os.environ.copy()
    env['GIT_OPTIONAL_LOCKS'] = '0'

    def git(*args):
        return subprocess.check_output(['git', '-C', str(repo), *args], env=env)

    gitdir = Path(git('rev-parse', '--absolute-git-dir').decode().strip())
    for marker in ('MERGE_HEAD', 'CHERRY_PICK_HEAD', 'REVERT_HEAD', 'rebase-merge', 'rebase-apply'):
        assert not (gitdir / marker).exists(), 'active Git transaction: ' + marker
    head = git('rev-parse', 'HEAD').decode().strip()
    branch = git('branch', '--show-current').decode().strip()
    status = git('status', '--porcelain=v1', '-z', '-uall')
    rows = entries(status)
    assert len(rows) == a.expect_count, 'porcelain count changed'
    index_raw = (gitdir / 'index').read_bytes()
    stage_raw = git('ls-files', '--stage', '-z')
    source_bytes = 0
    for row in rows:
        src = repo / row['path']
        assert src.resolve().is_relative_to(repo), 'external junction target needs separate authorization: ' + str(src)
        assert not src.is_symlink(), 'symlink requires explicit link snapshot: ' + str(src)
        assert src.suffix.lower() != '.unity', 'scene copy is outside this snapshot authorization'
        row['exists'] = src.exists()
        if src.exists():
            assert src.is_file(), str(src)
            row['bytes'] = src.stat().st_size
            source_bytes += row['bytes']
        else:
            row['bytes'] = 0
    reserve = int(a.reserve_gib * 2**30)
    free_before = shutil.disk_usage(out.parent).free
    # File preimages + conservative binary patch allowance + index + operating reserve.
    budget = source_bytes * 3 + len(index_raw) + reserve
    assert free_before >= budget, 'insufficient space for preimages, patch allowance and reserve'
    out.mkdir()
    state = {
        'created_at': datetime.datetime.now().astimezone().isoformat(),
        'repo': str(repo), 'backup': str(out), 'HEAD': head, 'branch': branch,
        'count': len(rows), 'source_bytes': source_bytes,
        'free_before_bytes': free_before, 'budget_bytes': budget,
        'reserve_bytes': reserve, 'index_sha256': hashlib.sha256(index_raw).hexdigest(),
        'porcelain_sha256': hashlib.sha256(status).hexdigest(),
        'scope': 'porcelain file preimages + one tracked patch + index/Git state; excludes clean/ignored build outputs, Library and immutable Git objects',
        'formal_exclusive_snapshot': False, 'verified': False,
        'files': rows,
    }
    manifest = out / 'manifest.json'

    def save():
        manifest.write_text(json.dumps(state, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    try:
        save()
        meta = out / 'git-state'
        meta.mkdir()
        (meta / 'porcelain.nul').write_bytes(status)
        (meta / 'index').write_bytes(index_raw)
        (meta / 'ls-files-stage.nul').write_bytes(stage_raw)
        for name in ('HEAD', 'ORIG_HEAD'):
            source = gitdir / name
            state[name + '_file_present'] = source.is_file()
            if source.is_file():
                shutil.copy2(source, meta / name)
        for row in rows:
            if not row['exists']:
                row['sha256'] = None
                continue
            src, dst = repo / row['path'], out / 'files' / row['path']
            dst.parent.mkdir(parents=True, exist_ok=True)
            before = sha(src)
            shutil.copy2(src, dst)
            row['sha256'] = sha(dst)
            assert before == row['sha256'] == sha(src), 'source drift while copying: ' + row['path']
            assert dst.stat().st_size == row['bytes'], 'source size drift: ' + row['path']
        patch_cmd = ['git', '-C', str(repo), 'diff', '--binary', '--full-index', '--no-ext-diff', '--no-textconv', 'HEAD', '--']
        with (out / 'tracked.patch').open('wb') as f:
            subprocess.run(patch_cmd, stdout=f, stderr=subprocess.PIPE, check=True, env=env)
        state['patch_bytes'] = (out / 'tracked.patch').stat().st_size
        state['patch_sha256'] = sha(out / 'tracked.patch')
        proc = subprocess.Popen(patch_cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env)
        h = hashlib.sha256()
        while True:
            block = proc.stdout.read(4 * 1024 * 1024)
            if not block:
                break
            h.update(block)
        assert proc.wait() == 0 and h.hexdigest() == state['patch_sha256'], 'patch drift'
        for row in rows:
            src = repo / row['path']
            assert src.exists() == row['exists'], 'existence drift: ' + row['path']
            if row['exists']:
                assert sha(src) == row['sha256'], 'final source drift: ' + row['path']
        assert git('rev-parse', 'HEAD').decode().strip() == head, 'HEAD drift'
        assert git('branch', '--show-current').decode().strip() == branch, 'branch drift'
        assert git('status', '--porcelain=v1', '-z', '-uall') == status, 'porcelain drift'
        assert (gitdir / 'index').read_bytes() == index_raw, 'index drift'
        assert git('ls-files', '--stage', '-z') == stage_raw, 'staged entries drift'
        state['free_after_bytes'] = shutil.disk_usage(out.parent).free
        assert state['free_after_bytes'] >= reserve, 'reserve threshold crossed'
        state['verified'] = True
        state['verified_at'] = datetime.datetime.now().astimezone().isoformat()
        state['backup_payload_bytes'] = sum(f.stat().st_size for f in out.rglob('*') if f.is_file() and f != manifest)
        state['future_use'] = 'Before any live mutation, reacquire exclusivity and revalidate all source/status/index hashes; drift requires a new snapshot.'
        save()
        print(json.dumps({k: v for k, v in state.items() if k != 'files'}, ensure_ascii=False))
    except BaseException as exc:
        state['error'] = str(exc)
        save()
        raise


if __name__ == '__main__':
    main()
