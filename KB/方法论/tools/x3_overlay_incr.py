r"""x3_overlay_incr.py — 把一个「候选提交」相对主仓 HEAD 的增量，临时叠加到共享主仓工作区；验完一键回到开工基线。

为什么有它：x3_controlled_integration.py 面向「主仓 ↔ 整个 df11」的大分叉；本工具只处理小增量
（几百个文件以内、候选 = 主仓 HEAD + 若干 cherry-pick），流程短、每步可核。2026-11-10 钓鱼 3749 首用。

子命令（全部要求 --repo 主仓、--run 运行目录（放 E: 等主仓外的盘）；脚本内全局 GIT_OPTIONAL_LOCKS=0）：
  snapshot  --candidate <rev> [--extra <路径清单文件>]
            记录基线：`git status --porcelain -z -uall` 原始字节 + SHA；touched = 候选相对 HEAD 改的文件 ∪ extra；
            touched 里每个现存文件备份原字节到 run/backup/files/<相对路径>，记 before_sha（不存在记 null）；
            另把 --mirror 指定的目录整份镜像到 run/backup/mirror/<序号>（ProtoGen 的 bin 副本、Hotfix\Debug 等）。
  apply     --candidate <rev>
            先比现场 status 字节 == 基线（不等就停，别人动过）；逐文件：
              · 主仓该文件不在在途列表 → 直接写候选版本（LFS 文件走 smudge）；
              · 在途列表里 → 三方合并（底=HEAD，我=现场，他=候选），有冲突就停、什么都不写；
            写完记 after_sha 到 run/applied.json。生成件（协议、ProtoGen）由调用方另跑生成后用 `record` 补登。
  record    --paths <清单文件>   把调用方后续生成/喂入改动的文件补登进 applied.json（必须已在 snapshot 的备份范围里）。
  restore   逐文件核 current_sha == after_sha（不等 = 叠加后又被人改过，列出来停）；before_sha 有值 → 拷回备份并验 SHA；
            null → 移到 run/removed/（不删），并清掉因此变空、且基线时不存在的目录（连同 Unity 给它生成的 .meta）；
            镜像目录用 robocopy /MIR 回原；最后比 status 字节 == 基线，打印结论。
  verify    只做最后一步比对。
退出码：0 通过；1 有阻断（看输出）；2 参数/环境错。
"""
import argparse, hashlib, json, os, shutil, subprocess, sys

os.environ['GIT_OPTIONAL_LOCKS'] = '0'
os.environ['GIT_TERMINAL_PROMPT'] = '0'   # 后台跑时别等交互输入（11-10 B4：子进程继承 stdin 卡死）


def sh(args, repo, input_=None, check=True):
    r = subprocess.run(['git', '-C', repo] + args, input=input_, capture_output=True, timeout=600) if input_ is not None else subprocess.run(['git', '-C', repo] + args, capture_output=True, stdin=subprocess.DEVNULL, timeout=600)
    if check and r.returncode != 0:
        raise SystemExit('git %s 失败: %s' % (' '.join(args), r.stderr.decode('utf-8', 'replace')))
    return r.stdout


def sha(path):
    if not os.path.isfile(path):
        return None
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def status_bytes(repo):
    return sh(['status', '--porcelain', '-z', '-uall'], repo)


def dirty_paths(raw):
    out, parts, i = set(), raw.split(b'\0'), 0
    while i < len(parts):
        e = parts[i]
        if len(e) > 3:
            out.add(e[3:].decode('utf-8'))
            if e[:1] in (b'R', b'C'):
                i += 1
        i += 1
    return out


def blob(repo, rev, path):
    data = sh(['show', '%s:%s' % (rev, path)], repo)
    if data.startswith(b'version https://git-lfs.github.com/spec/v1'):
        r = subprocess.run(['git', '-C', repo, 'lfs', 'smudge', path], input=data, capture_output=True, timeout=600)
        if r.returncode != 0:
            raise SystemExit('LFS smudge 失败 %s: %s' % (path, r.stderr.decode('utf-8', 'replace')))
        data = r.stdout
    return data


def exists_in(repo, rev, path):
    return subprocess.run(['git', '-C', repo, 'cat-file', '-e', '%s:%s' % (rev, path)], capture_output=True, stdin=subprocess.DEVNULL, timeout=600).returncode == 0


def load(run, name, default=None):
    p = os.path.join(run, name)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else default


def save(run, name, obj):
    json.dump(obj, open(os.path.join(run, name), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def cmd_snapshot(a):
    os.makedirs(a.run, exist_ok=True)
    if os.path.exists(os.path.join(a.run, 'snapshot.json')):
        raise SystemExit('run 目录已有 snapshot.json，换新目录，别覆盖旧原像')
    raw = status_bytes(a.repo)
    open(os.path.join(a.run, 'baseline_status.nul'), 'wb').write(raw)
    head = sh(['rev-parse', 'HEAD'], a.repo).decode().strip()
    touched = set(sh(['diff', '--name-only', 'HEAD', a.candidate], a.repo).decode('utf-8').split('\n')) - {''}
    if a.extra:
        touched |= {l.strip().replace('\\', '/') for l in open(a.extra, encoding='utf-8') if l.strip()}
    files = {}
    for p in sorted(touched):
        full = os.path.join(a.repo, p)
        s = sha(full)
        files[p] = s
        if s:
            dst = os.path.join(a.run, 'backup', 'files', p)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(full, dst)
            if sha(dst) != s:
                raise SystemExit('备份校验失败 ' + p)
    mirrors = []
    for i, d in enumerate(a.mirror or []):
        dst = os.path.join(a.run, 'backup', 'mirror', str(i))
        r = subprocess.run(['robocopy', d, dst, '/MIR', '/NFL', '/NDL', '/NJH', '/NJS', '/R:1', '/W:1'], capture_output=True, stdin=subprocess.DEVNULL, timeout=600)
        if r.returncode >= 8:
            raise SystemExit('镜像失败 %s rc=%d' % (d, r.returncode))
        mirrors.append({'src': d, 'dst': dst})
    dirs_before = sorted({os.path.dirname(p) for p in touched if os.path.isdir(os.path.join(a.repo, os.path.dirname(p)))})
    save(a.run, 'snapshot.json', {'repo': a.repo, 'head': head, 'candidate': sh(['rev-parse', a.candidate], a.repo).decode().strip(),
                                 'status_count': raw.count(b'\0') and len(dirty_paths(raw)), 'status_sha256': hashlib.sha256(raw).hexdigest(),
                                 'files': files, 'mirrors': mirrors, 'dirs_existing': dirs_before})
    print('snapshot ok: touched=%d backed_up=%d new=%d mirrors=%d status=%d sha=%s' % (
        len(files), sum(1 for v in files.values() if v), sum(1 for v in files.values() if not v), len(mirrors),
        len(dirty_paths(raw)), hashlib.sha256(raw).hexdigest()[:16]))


def same_status(a):
    raw = status_bytes(a.repo)
    base = open(os.path.join(a.run, 'baseline_status.nul'), 'rb').read()
    return raw == base, raw, base


def cmd_apply(a):
    snap = load(a.run, 'snapshot.json')
    if sh(['rev-parse', 'HEAD'], a.repo).decode().strip() != snap['head']:
        raise SystemExit('主仓 HEAD 变了，停')
    ok, raw, _ = same_status(a)
    if not ok:
        raise SystemExit('主仓 status 与基线不一致（有人动过），停。现场 %d 条' % len(dirty_paths(raw)))
    dirty = dirty_paths(raw)
    cand = snap['candidate']
    plan, conflicts = {}, []
    for p in snap['files']:
        if not exists_in(a.repo, cand, p):
            if os.path.exists(os.path.join(a.repo, p)):
                conflicts.append(p + '  (候选删除该文件：本工具不处理删除，停)')
            continue
        theirs = blob(a.repo, cand, p)
        if p in dirty and exists_in(a.repo, 'HEAD', p):
            tmp = os.path.join(a.run, 'merge')
            os.makedirs(tmp, exist_ok=True)
            b, o, t = (os.path.join(tmp, n) for n in ('base', 'ours', 'theirs'))
            open(b, 'wb').write(blob(a.repo, 'HEAD', p))
            shutil.copyfile(os.path.join(a.repo, p), o)
            open(t, 'wb').write(theirs)
            r = subprocess.run(['git', 'merge-file', '-p', o, b, t], capture_output=True, stdin=subprocess.DEVNULL, timeout=600)
            if r.returncode != 0:
                conflicts.append('%s  (三方合并冲突 %d 处)' % (p, r.returncode))
                continue
            plan[p] = r.stdout
        elif p in dirty:
            conflicts.append(p + '  (主仓在途新增 + 候选也有，停)')
        else:
            plan[p] = theirs
    if conflicts:
        print('阻断，未写任何文件：')
        for c in conflicts:
            print('  ' + c)
        sys.exit(1)
    applied = {}
    for p, data in plan.items():
        full = os.path.join(a.repo, p)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        open(full, 'wb').write(data)
        applied[p] = {'before': snap['files'][p], 'after': sha(full)}
    save(a.run, 'applied.json', applied)
    print('apply ok: %d 文件（三方合并 %d）' % (len(applied), sum(1 for p in plan if p in dirty)))


def cmd_record(a):
    snap = load(a.run, 'snapshot.json')
    applied = load(a.run, 'applied.json', {})
    bad = []
    for l in open(a.paths, encoding='utf-8'):
        p = l.strip().replace('\\', '/')
        if not p:
            continue
        if p not in snap['files']:
            bad.append(p)
            continue
        applied[p] = {'before': snap['files'][p], 'after': sha(os.path.join(a.repo, p))}
    if bad:
        print('这些路径不在 snapshot 备份范围，不能登记（先别改它们）：\n  ' + '\n  '.join(bad))
        sys.exit(1)
    save(a.run, 'applied.json', applied)
    print('record ok: applied=%d' % len(applied))


def cmd_restore(a):
    snap = load(a.run, 'snapshot.json')
    applied = load(a.run, 'applied.json', {})
    changed = [p for p, v in applied.items() if sha(os.path.join(a.repo, p)) != v['after']]
    if changed and not a.force_paths:
        print('叠加后这些文件又被改过（可能是 Unity 重序列化 / 别人的编辑），未写回任何东西，逐个确认后用 --force-paths 列出放行：')
        for p in changed:
            print('  ' + p)
        sys.exit(1)
    allow = set()
    if a.force_paths:
        allow = {l.strip().replace('\\', '/') for l in open(a.force_paths, encoding='utf-8') if l.strip()}
        left = [p for p in changed if p not in allow]
        if left:
            print('未放行的变更：\n  ' + '\n  '.join(left))
            sys.exit(1)
    removed_root = os.path.join(a.run, 'removed')
    for p, v in applied.items():
        full = os.path.join(a.repo, p)
        if v['before']:
            shutil.copy2(os.path.join(a.run, 'backup', 'files', p), full)
            if sha(full) != v['before']:
                raise SystemExit('写回后 SHA 不符 ' + p)
        elif os.path.exists(full):
            dst = os.path.join(removed_root, p)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.move(full, dst)
    # 清掉叠加新建的空目录（以及 Unity 为它们生成的 .meta）
    existing = set(snap['dirs_existing'])
    for d in sorted({os.path.dirname(p) for p in applied}, key=len, reverse=True):
        cur = d
        while cur and cur not in existing:
            full = os.path.join(a.repo, cur)
            if os.path.isdir(full) and not os.listdir(full):
                os.rmdir(full)
                meta = full + '.meta'
                if os.path.exists(meta) and not exists_in(a.repo, 'HEAD', cur + '.meta'):
                    dst = os.path.join(removed_root, cur + '.meta')
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    shutil.move(meta, dst)
            cur = os.path.dirname(cur)
    for m in snap['mirrors']:
        r = subprocess.run(['robocopy', m['dst'], m['src'], '/MIR', '/NFL', '/NDL', '/NJH', '/NJS', '/R:1', '/W:1'], capture_output=True, stdin=subprocess.DEVNULL, timeout=600)
        if r.returncode >= 8:
            raise SystemExit('镜像回写失败 %s rc=%d' % (m['src'], r.returncode))
    print('restore 写回完成：文件 %d，镜像 %d' % (len(applied), len(snap['mirrors'])))
    cmd_verify(a)


def cmd_verify(a):
    ok, raw, base = same_status(a)
    if ok:
        print('verify OK：status 原始字节与基线一致（%d 条，sha %s）' % (len(dirty_paths(raw)), hashlib.sha256(raw).hexdigest()[:16]))
        return
    now, was = dirty_paths(raw), dirty_paths(base)
    print('verify FAIL：现场 %d 条 / 基线 %d 条' % (len(now), len(was)))
    for p in sorted(now - was)[:50]:
        print('  多出 ' + p)
    for p in sorted(was - now)[:50]:
        print('  少了 ' + p)
    sys.exit(1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['snapshot', 'apply', 'record', 'restore', 'verify'])
    ap.add_argument('--repo', required=True)
    ap.add_argument('--run', required=True)
    ap.add_argument('--candidate')
    ap.add_argument('--extra', help='snapshot: 额外纳入备份的相对路径清单（生成件、ProtoGen 等）')
    ap.add_argument('--mirror', action='append', help='snapshot: 整目录镜像（可多次）')
    ap.add_argument('--paths', help='record: 要补登的相对路径清单')
    ap.add_argument('--force-paths', help='restore: 放行「叠加后又被改过」的路径清单（逐个确认过）')
    a = ap.parse_args()
    if a.cmd in ('snapshot', 'apply') and not a.candidate:
        ap.error('--candidate 必填')
    {'snapshot': cmd_snapshot, 'apply': cmd_apply, 'record': cmd_record, 'restore': cmd_restore, 'verify': cmd_verify}[a.cmd](a)


if __name__ == '__main__':
    main()
