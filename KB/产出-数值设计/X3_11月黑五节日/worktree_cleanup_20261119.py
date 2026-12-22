"""Explicitly approved five-worktree cleanup; inspect first, execute second."""
import argparse, datetime, hashlib, importlib.util, json, os, pathlib, shutil, subprocess, zipfile

BASE = pathlib.Path(r'D:\X3Worktrees')
REPO = pathlib.Path(r'C:\x3-project')
OUT = pathlib.Path(__file__).with_name('worktree清理_20261119_证据')
NAMES = ['elina-supreme-video-20261118', 'supreme-plates-df-20261118',
         'bf-bugfix-bundle-dev-20261118', 'regatta-merit-yaml-fix-20261118',
         'dig-memcard-preview-20261118']
spec = importlib.util.spec_from_file_location('cleanup', r'C:\ADHD_agent\KB\方法论\tools\disk_cleanup.py')
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)

def git(p, *args, allowed=(0,)):
    r = subprocess.run(['git', '-c', 'core.quotepath=false', '-C', str(p), *args],
                       capture_output=True, encoding='utf-8', errors='replace', timeout=180)
    if r.returncode not in allowed:
        raise RuntimeError(str(args) + ': ' + r.stderr)
    return r.stdout.strip()

def save(name, value):
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')

def inspect():
    remote = dict(line.split()[1:0:-1] for line in [])
    tips = {line.split()[1].removeprefix('refs/heads/'): line.split()[0]
            for line in git(REPO, 'ls-remote', '--heads', 'origin').splitlines()}
    rows = []
    for name in NAMES:
        p = BASE / name
        assert p.parent.resolve() == BASE.resolve() and p.resolve() == p.absolute()
        head = git(p, 'rev-parse', 'HEAD')
        branch = git(p, 'branch', '--show-current')
        status = git(p, 'status', '--porcelain=v1', '--untracked-files=all')
        proof = next((b for b in [branch, 'dev_festival', 'dev', 'master']
                      if b in tips and git(p, 'merge-base', '--is-ancestor', head, tips[b], allowed=(0,1)) == ''
                      and subprocess.run(['git','-C',str(p),'merge-base','--is-ancestor',head,tips[b]],
                                         capture_output=True).returncode == 0), None)
        meta = helper.walk_meta(str(p))
        assert not meta['errors'] and not meta['truncated']
        ignored = git(p, 'ls-files', '--others', '--ignored', '--exclude-standard', '-z').split('\0')
        ignored = [x for x in ignored if x]
        gd = pathlib.Path(git(p, 'rev-parse', '--absolute-git-dir'))
        markers = [x for x in ['MERGE_HEAD','CHERRY_PICK_HEAD','REVERT_HEAD','rebase-merge','rebase-apply','index.lock'] if (gd/x).exists()]
        links = [{'path': s, 'target': str(pathlib.Path(s).resolve())} for s in meta['reparse']]
        rows.append(dict(path=str(p), branch=branch, head=head, status=status,
                         remote_proof=proof, remote_head=tips.get(proof), markers=markers,
                         meta=meta, ignored=ignored, junctions=links,
                         eligible=not status and proof is not None and not markers))
    result = dict(time=datetime.datetime.now().isoformat(), rows=rows,
                  free={d:shutil.disk_usage(d+':\\').free for d in 'CDE'})
    save('inventory.json', result)
    print(json.dumps([{k:r[k] for k in ['path','branch','head','status','remote_proof','eligible']} |
                     {'bytes':r['meta']['bytes'],'ignored_count':len(r['ignored']),'junctions':r['junctions']}
                     for r in rows], ensure_ascii=False, indent=2))
    return result

def execute():
    inv = inspect()
    recovery = pathlib.Path(r'E:\CodexWorktreeEvidence\AutoCleanupRecovery\ApprovedCleanup_20261119')
    recovery.mkdir(parents=True, exist_ok=True)
    results=[]
    for r in inv['rows']:
        if not r['eligible']:
            results.append(dict(path=r['path'], removed=False, reason='dirty/unpushed/midstate'))
            continue
        p = pathlib.Path(r['path'])
        archive = recovery / (p.name + '.ignored.zip')
        assert not archive.exists()
        manifest=[]
        with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=1) as z:
            for rel in r['ignored']:
                src=p/rel
                assert src.resolve().is_relative_to(p.resolve()) and not src.is_symlink()
                if not src.is_file():
                    continue
                data=src.read_bytes()
                z.writestr(rel, data)
                manifest.append(dict(path=rel, bytes=len(data), sha256=hashlib.sha256(data).hexdigest()))
        with zipfile.ZipFile(archive) as z:
            for f in manifest:
                assert hashlib.sha256(z.read(f['path'])).hexdigest() == f['sha256']
        (recovery/(p.name+'.manifest.json')).write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
        assert git(p,'rev-parse','HEAD') == r['head']
        assert git(p,'status','--porcelain=v1','--untracked-files=all') == ''
        for f in manifest:
            assert hashlib.sha256((p/f['path']).read_bytes()).hexdigest() == f['sha256']
        log=[]
        helper.unlink_reparse_points(str(p),log)
        assert git(p,'status','--porcelain=v1','--untracked-files=all') == ''
        git(REPO,'worktree','remove',str(p))
        assert not p.exists()
        assert not any(line=='worktree '+p.as_posix() for line in git(REPO,'worktree','list','--porcelain').splitlines())
        assert all(pathlib.Path(s['target']).exists() for s in r['junctions']
                   if not pathlib.Path(s['target']).is_relative_to(p))
        results.append(dict(path=str(p),removed=True,bytes=r['meta']['bytes'],archive=str(archive),links=log))
        save('result.json',dict(results=results))
    git(REPO,'worktree','prune')
    result=dict(results=results,free={d:shutil.disk_usage(d+':\\').free for d in 'CDE'})
    save('result.json',result)
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--execute',action='store_true')
    args=ap.parse_args()
    execute() if args.execute else inspect()
