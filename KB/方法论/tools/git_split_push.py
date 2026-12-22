"""把 base→target 的树差异拆成若干提交（每批新 blob ≤ LIMIT），最后一个提交的树 == target。
用法：python -I split_push.py <repo> <base> <target_commit>   输出各提交 sha（不推送）"""
import subprocess, sys, os
repo, base, target = sys.argv[1:4]
LIMIT = 1.5 * 2**30
env = dict(os.environ, GIT_INDEX_FILE=os.path.join(os.environ.get('TEMP', '.'), 'split_idx'))

def git(*a, inp=None, e=None):
    return subprocess.run(['git', '-C', repo, *a], input=inp, capture_output=True, check=True, env=e or os.environ).stdout

def tree(ref):
    out = {}
    for line in git('ls-tree', '-r', '-l', '-z', ref).split(b'\0'):
        if not line: continue
        meta, path = line.split(b'\t', 1)
        mode, typ, sha, size = meta.split()
        out[path] = (mode, sha, int(size) if size != b'-' else 0)
    return out

b, t = tree(base), tree(target)
dels = [p for p in b if p not in t]
chg = [(p, t[p]) for p in t if b.get(p, (None, None))[1] != t[p][1]]
chg.sort(key=lambda x: x[0])
batches, cur, sz = [], [], 0
for p, v in chg:
    if cur and sz + v[2] > LIMIT:
        batches.append(cur); cur, sz = [], 0
    cur.append((p, v)); sz += v[2]
if cur: batches.append(cur)
print('dels', len(dels), 'changes', len(chg), 'batches', len(batches), file=sys.stderr)

parent = git('rev-parse', base).strip().decode()
git('read-tree', base, e=env)
if dels:
    git('update-index', '--force-remove', '-z', '--stdin', inp=b'\0'.join(dels) + b'\0', e=env)
commits = []
for i, bt in enumerate(batches, 1):
    info = b''.join(b'%s %s\t%s\0' % (v[0], v[1], p) for p, v in bt)
    git('update-index', '-z', '--index-info', inp=info, e=env)
    tr = git('write-tree', e=env).strip().decode()
    msg = 'sync: 2026-08-17~10-22 积压分批 %d/%d（剔除误收 worktrees/ 与 >50MB 文件）' % (i, len(batches))
    parent = git('commit-tree', tr, '-p', parent, '-m', msg).strip().decode()
    commits.append(parent)
    print(parent, '%.2fGB' % (sum(v[2] for _, v in bt) / 2**30))
final_tree = git('rev-parse', parent + '^{tree}').strip()
assert final_tree == git('rev-parse', target + '^{tree}').strip(), '最终树不等于目标'
print('OK final tree == target', file=sys.stderr)
