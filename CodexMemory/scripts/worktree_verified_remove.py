"""Guarded ordinary removal for a manually reviewed nightly candidate.

Read plan JSON from the evidence directory; candidate paths never appear in the
invoking process command line. Default is read-only; --execute copies every
ignored file outside the worktree, verifies SHA256, repeats all guards, then
uses ordinary git worktree remove. It never commits, pushes, restores or forces.
Plan: {"path": ..., "root": ..., "head": ..., "branch": ...,
       "remote_branch": ...}. Run: python -X utf8 this.py EVIDENCE [--execute]
"""
import argparse
import ast
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

ENV = dict(os.environ, GIT_OPTIONAL_LOCKS='0', GIT_TERMINAL_PROMPT='0',
           GIT_SSH_COMMAND='ssh -o BatchMode=yes -o ConnectTimeout=20')
MARKERS = ['MERGE_HEAD', 'CHERRY_PICK_HEAD', 'REVERT_HEAD', 'REBASE_HEAD',
           'rebase-merge', 'rebase-apply', 'sequencer', 'BISECT_LOG', 'index.lock']


def norm(p):
    return os.path.normcase(os.path.abspath(p))


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('evidence', type=Path)
    ap.add_argument('--execute', action='store_true')
    args = ap.parse_args()
    out = args.evidence.resolve(strict=True)
    plan = json.loads((out / 'removal-plan.json').read_text(encoding='utf-8'))
    p, root = Path(plan['path']), Path(plan['root'])
    inventory = json.loads((out / 'inventory.json').read_text(encoding='utf-8'))
    calls = []

    def save(name, value):
        (out / name).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')

    def run(cmd):
        proc = subprocess.run(cmd, capture_output=True, env=ENV, timeout=600,
                              creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
        r = dict(cmd=cmd, rc=proc.returncode, out=proc.stdout.decode('utf-8', 'replace'),
                 err=proc.stderr.decode('utf-8', 'replace'))
        logged = r
        if any('Get-CimInstance Win32_Process' in str(x) for x in cmd):
            logged = dict(r, out='[process command lines inspected in memory; not logged]')
        calls.append(logged)
        save('removal-commands.json', calls)
        return r

    def git(*cmd):
        return run(['git', '-c', 'core.quotepath=false', '-C', str(p), *cmd])

    assert p.drive.lower() in [x.lower() for x in inventory.get('allowed_drives', ['c:'])]
    assert norm(p) != norm(root)
    assert norm(p) not in {norm(x) for x in inventory['roots']}
    assert norm(out) != norm(p) and not norm(out).startswith(norm(p) + os.sep)
    assert p.resolve(strict=True) == p.absolute() and root.resolve(strict=True) == root.absolute()
    initial = next(w for w in inventory['worktrees'] if norm(w['path']) == norm(p))
    assert not initial['reasons'], 'Initial inventory was not clear'
    assert initial['head'] == plan['head'] and initial['branch'] == plan['branch']

    # Reuse the established metadata-only scanner without importing its runner.
    tree = ast.parse(Path(__file__).with_name('worktree_safety_inventory.py').read_text(encoding='utf-8-sig'))
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'metadata')
    ns = dict(os=os, dt=dt, CUTOFF=time.time() - 86400)
    exec(compile(ast.Module(body=[fn], type_ignores=[]), '<metadata helper>', 'exec'), ns)

    def guard(label):
        ns['CUTOFF'] = time.time() - 86400
        m = ns['metadata'](p)
        proc = run(['pwsh', '-NoProfile', '-Command',
                    'Get-CimInstance Win32_Process | Select-Object ProcessId,Name,CommandLine,ExecutablePath | ConvertTo-Json -Depth 3'])
        assert proc['rc'] == 0
        rows = json.loads(proc['out'])
        rows = rows if isinstance(rows, list) else [rows]
        needle = p.as_posix().lower()
        matches = [dict(pid=x['ProcessId'], name=x['Name']) for x in rows
                   if needle in ((x.get('CommandLine') or '') + ' ' + (x.get('ExecutablePath') or '')).replace('\\', '/').lower()]
        gd = git('rev-parse', '--absolute-git-dir')
        assert gd['rc'] == 0
        activity_files = [Path(gd['out'].strip()) / x for x in ['HEAD', 'logs/HEAD']]
        assert all(not x.exists() or x.stat().st_mtime < time.time() - 86400 for x in activity_files), 'Recent Git HEAD/reflog activity'
        mid = [x for x in MARKERS if (Path(gd['out'].strip()) / x).exists()]
        d = dict(time=dt.datetime.now().astimezone().isoformat(), metadata=m,
                 processes=matches, midstate=mid, identity=git('rev-parse', '--show-toplevel'),
                 head=git('rev-parse', 'HEAD'), branch=git('branch', '--show-current'),
                 status=git('status', '--porcelain=v1', '-uall'),
                 remote=git('ls-remote', '--exit-code', 'origin', 'refs/heads/' + plan['remote_branch']),
                 registration=run(['git', '-C', str(root), 'worktree', 'list', '--porcelain']))
        save(label + '-guard.json', d)
        assert not m['recent'] and not m['errors'] and not m['reparse'] and not matches and not mid
        assert d['identity']['rc'] == 0 and norm(d['identity']['out'].strip()) == norm(p)
        assert d['head']['rc'] == 0 and d['head']['out'].strip() == plan['head']
        assert d['branch']['rc'] == 0 and d['branch']['out'].strip() == plan['branch']
        assert d['status']['rc'] == 0 and not d['status']['out']
        assert d['remote']['rc'] == 0 and d['remote']['out'].split(), 'Remote verification failed'
        remote_head = d['remote']['out'].split()[0]
        if plan.get('remote_mode', 'exact') == 'ancestor':
            assert plan['remote_branch'] in ['dev', 'dev_festival', 'master', 'qa']
            ancestry = git('merge-base', '--is-ancestor', plan['head'], remote_head)
            save(label + '-ancestry.json', ancestry)
            assert ancestry['rc'] == 0, 'HEAD is not confirmed in the current remote main line'
        else:
            assert remote_head == plan['head']
        reg = d['registration']
        assert reg['rc'] == 0
        blocks = [b for b in reg['out'].split('\n\n') if b.splitlines() and norm(b.splitlines()[0].removeprefix('worktree ')) == norm(p)]
        assert len(blocks) == 1 and '\nlocked' not in blocks[0]
        return d

    def ignored():
        r = git('ls-files', '--others', '--ignored', '--exclude-standard', '-z')
        assert r['rc'] == 0
        return {x for x in r['out'].split('\0') if x}

    guard('preview' if not args.execute else 'before-backup')
    names = ignored()
    total = sum((p / x).lstat().st_size for x in names)
    save('ignored-summary.json', dict(count=len(names), bytes=total))
    if not args.execute:
        print(json.dumps(dict(eligible=True, ignored_count=len(names), ignored_bytes=total)))
        return
    assert shutil.disk_usage(out).free > total + 512 * 1024**2, 'Insufficient safe backup headroom'
    backup = out / 'preserved-ignored' / p.name
    manifest = []
    try:
        for rel in sorted(names):
            src, dst = p / rel, backup / rel
            assert norm(src).startswith(norm(p) + os.sep)
            assert src.is_file() and not src.is_symlink()
            assert not src.lstat().st_file_attributes & 1024
            dst.parent.mkdir(parents=True, exist_ok=True)
            assert not dst.exists(), 'Do not overwrite an earlier backup'
            before = digest(src)
            shutil.copy2(src, dst)
            assert before == digest(src) == digest(dst)
            manifest.append(dict(source=str(src), backup=str(dst), sha256=before, bytes=src.stat().st_size))
    finally:
        save('ignored-backup-manifest.json', manifest)
    assert names == ignored()
    for item in manifest:
        assert digest(item['source']) == item['sha256'] == digest(item['backup'])
    guard('pre-remove')
    result = run(['git', '-C', str(root), 'worktree', 'remove', str(p)])
    listing = run(['git', '-C', str(root), 'worktree', 'list', '--porcelain'])
    registered = any(norm(line.removeprefix('worktree ')) == norm(p)
                     for line in listing['out'].splitlines() if line.startswith('worktree '))
    verified = result['rc'] == 0 and listing['rc'] == 0 and not p.exists() and not registered
    save('removal-result.json', dict(result=result, listing=listing, path_exists=p.exists(),
                                    registered=registered, verified_removed=verified, plan=plan))
    print(json.dumps(dict(verified_removed=verified, rc=result['rc'], ignored_count=len(manifest))))
    assert verified, 'Ordinary removal incomplete; leave any residual directory untouched'


if __name__ == '__main__':
    main()
