# -*- coding: utf-8 -*-
r"""X3 共享主仓「切分支前」全量备份工作区改动（只读主仓，写到备份目录）。

为什么：主仓常年叠着几千项在途改动（别人临时叠加的 tsv / ProtoGen / 代码），切分支要 switch -f。
这里把它们原样存到 D 盘，并生成一键回退脚本；回退后 status SHA256 必须和备份时一致。

用法:
  python x3_main_repo_wip_backup.py backup <repo> <out_dir>
  python x3_main_repo_wip_backup.py verify <repo> <out_dir>      # 对照 manifest 逐个核 SHA256（备份后立刻跑）
  python x3_main_repo_wip_backup.py status-sha <repo>             # 打印当前 status 的 SHA256（回退后对照 refs.json）
产物: status_porcelain.txt / refs.json / wip.patch / files\ / manifest_sha256.tsv / deleted.txt / bin_protogen\ / rollback.ps1
"""
import hashlib, json, os, shutil, subprocess, sys

BIN_DIRS = [r'server\GameServer\bin\Debug\net8.0\Assets\Res\Config\ProtoGen',
            r'server\MapServer\bin\Debug\net8.0\Assets\Res\Config\ProtoGen',
            r'server\CenterServer\bin\Debug\net8.0\Assets\Res\Config\ProtoGen',
            r'server\Resource\Hotfix']


def git(repo, *a, raw=False):
    r = subprocess.run(['git', '-C', repo, '-c', 'core.quotepath=false', *a], capture_output=True, check=True)
    return r.stdout if raw else r.stdout.decode('utf-8', 'replace')


def status_entries(repo):
    out = git(repo, 'status', '--porcelain=v1', '-z', '-uall', raw=True)
    parts = out.split(b'\0')
    ents, i = [], 0
    while i < len(parts):
        p = parts[i]
        if not p:
            i += 1; continue
        xy, path = p[:2].decode(), p[3:].decode('utf-8')
        if xy[0] in 'RC':
            i += 1  # 跳过原路径
        ents.append((xy, path)); i += 1
    return ents


def status_sha(repo):
    txt = git(repo, 'status', '--porcelain=v1', '-uall', raw=True)
    return hashlib.sha256(txt).hexdigest(), txt


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def backup(repo, out):
    os.makedirs(out, exist_ok=True)
    s, txt = status_sha(repo)
    open(os.path.join(out, 'status_porcelain.txt'), 'wb').write(txt)
    head = git(repo, 'rev-parse', 'HEAD').strip()
    branch = git(repo, 'branch', '--show-current').strip()
    ents = status_entries(repo)
    with open(os.path.join(out, 'wip.patch'), 'wb') as f:
        f.write(git(repo, 'diff', '--binary', 'HEAD', raw=True))
    deleted, copied = [], []
    fdir = os.path.join(out, 'files')
    for xy, p in ents:
        src = os.path.join(repo, p)
        if 'D' in xy and not os.path.exists(src):
            deleted.append(p); continue
        if os.path.isfile(src):
            dst = os.path.join(fdir, p)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            copied.append((xy, p, sha(src)))
    with open(os.path.join(out, 'manifest_sha256.tsv'), 'w', encoding='utf-8') as f:
        for xy, p, h in copied:
            f.write(f'{xy}\t{h}\t{p}\n')
    open(os.path.join(out, 'deleted.txt'), 'w', encoding='utf-8').write('\n'.join(deleted) + '\n')
    for d in BIN_DIRS:
        src = os.path.join(repo, d)
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(out, 'bin_protogen', d), dirs_exist_ok=True)
    refs = dict(repo=repo, branch=branch, head=head, status_sha256=s, entries=len(ents),
                copied=len(copied), deleted=len(deleted),
                untracked=sum(1 for e in ents if e[0] == '??'))
    json.dump(refs, open(os.path.join(out, 'refs.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    write_rollback(out, refs)
    print(json.dumps(refs, ensure_ascii=False))


def write_rollback(out, refs):
    me = os.path.abspath(__file__)
    ps = f'''# 一键回退：把主仓恢复到备份时的分支 + 工作区（先关 Unity、停三服）
$ErrorActionPreference = "Stop"
$repo = "{refs['repo']}"; $bk = "{out}"
git -C $repo switch -f "{refs['branch']}"
git -C $repo clean -fd -- client server gdconfig   # 只清未跟踪，不碰 ignore 的 Library
robocopy "$bk\\files" $repo /E /NFL /NDL /NJH /NJS | Out-Null
Get-Content "$bk\\deleted.txt" -Encoding utf8 | ? {{ $_ }} | % {{ $p = Join-Path $repo $_; if (Test-Path -LiteralPath $p) {{ Remove-Item -LiteralPath $p -Force }} }}
robocopy "$bk\\bin_protogen" $repo /E /NFL /NDL /NJH /NJS | Out-Null
$now = python "{me}" status-sha $repo
if ($now -eq "{refs['status_sha256']}") {{ "ROLLBACK OK status sha 一致" }} else {{ "ROLLBACK MISMATCH: $now" ; exit 1 }}
# 然后按原命令行重起三服（见 refs / 方案.md）
'''
    open(os.path.join(out, 'rollback.ps1'), 'w', encoding='utf-8-sig').write(ps)


def verify(repo, out):
    bad = n = 0
    for line in open(os.path.join(out, 'manifest_sha256.tsv'), encoding='utf-8'):
        xy, h, p = line.rstrip('\n').split('\t', 2)
        n += 1
        b = os.path.join(out, 'files', p)
        if not os.path.isfile(b) or sha(b) != h:
            bad += 1; print('BAD', p)
    print(f'verify: {n} files, bad={bad}')
    return bad == 0


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'backup': backup(sys.argv[2], sys.argv[3])
    elif cmd == 'verify': sys.exit(0 if verify(sys.argv[2], sys.argv[3]) else 1)
    elif cmd == 'status-sha': print(status_sha(sys.argv[2])[0])
