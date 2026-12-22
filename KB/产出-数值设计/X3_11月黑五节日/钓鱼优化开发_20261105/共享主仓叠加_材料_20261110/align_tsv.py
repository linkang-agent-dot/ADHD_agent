r"""把候选里「钓鱼增量提交动过的 tsv 行」对齐成 tip 版本（防 driver col0 漂移修复撤掉整组重排）。
用法：python align_tsv.py <dry_wt> <tip_rev> <commits_file> [--apply]
"""
import io, subprocess, sys
wt, tip, cf = sys.argv[1:4]; apply = '--apply' in sys.argv
commits = [l.strip() for l in open(cf) if l.strip()]
def git(*a): return subprocess.run(['git', '-C', wt] + list(a), capture_output=True).stdout
only = [a for a in sys.argv[4:] if a.startswith('--only=')]
files = sorted({f for c in commits for f in git('diff-tree', '--no-commit-id', '-r', '--name-only', c).decode().split('\n') if f.startswith('gdconfig/tsv/') and f.endswith('.tsv')})
if only: files = [f for f in files if f.endswith(only[0][7:])]
total = 0
for f in files:
    ids = set()
    for c in commits:
        for l in git('show', '--format=', '-U0', c, '--', f).decode('utf-8', 'replace').split('\n'):
            if (l.startswith('+') or l.startswith('-')) and not l.startswith(('+++', '---')):
                k = l[1:].split('\t')[0]
                if k and not k.startswith(('#', '"')): ids.add(k)
    tipl = git('show', '%s:%s' % (tip, f)).decode('utf-8').replace('\r\n', '\n').split('\n')
    tiprows = {l.split('\t')[0]: l for l in tipl}
    p = '%s/%s' % (wt, f); raw = io.open(p, 'rb').read().decode('utf-8'); nl = '\r\n' if '\r\n' in raw else '\n'; L = raw.split(nl)
    hi = next(i for i, l in enumerate(L) if l.startswith('ID\t')) if any(l.startswith('ID\t') for l in L) else 0
    cur = {l.split('\t')[0]: i for i, l in enumerate(L) if i > hi}
    diff = [k for k in ids if (k in cur) != (k in tiprows) or (k in cur and L[cur[k]] != tiprows[k])]
    if not diff: continue
    total += len(diff); print('%s: %d 行与 tip 不一致 %s' % (f.split('/')[-1], len(diff), sorted(diff)[:8]))
    if not apply: continue
    keep = [l for i, l in enumerate(L) if not (i > hi and l.split('\t')[0] in ids)]
    add = [tiprows[k] for k in ids if k in tiprows]
    def key(l):
        k = l.split('\t')[0]; return int(k) if k.isdigit() else -1
    body = keep[hi + 1:]; tail = []
    while body and body[-1] == '': tail.append(body.pop())
    for row in sorted(add, key=key):
        kk = key(row); pos = len(body)
        for j, l in enumerate(body):
            if key(l) > kk: pos = j; break
        body.insert(pos, row)
    io.open(p, 'wb').write(nl.join(keep[:hi + 1] + body + tail).encode('utf-8'))
print('total mismatched rows:', total)
