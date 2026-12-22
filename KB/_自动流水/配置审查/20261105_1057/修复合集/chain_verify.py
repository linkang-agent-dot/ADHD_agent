# python chain_verify.py <wt> <c1> ... 每个被改的 key，worktree 现值 == 该串里最后一次改它之后的值（删行=不存在）
import subprocess, sys, os
R = r'C:\x3-project'; wt, cs = sys.argv[1], sys.argv[2:]
def sh(*a): return subprocess.run(['git', '-C', R] + list(a), capture_output=True).stdout.decode('utf-8', 'replace')
def parse(txt):
    d = {}
    for l in txt.split('\n'):
        k = l.split('\t', 1)[0]
        if k: d.setdefault(k, l)
    return d
last = {}
for c in cs:
    for f in sh('diff', '--name-only', c + '^', c, '--', 'gdconfig/tsv').split():
        b, h = parse(sh('show', f'{c}^:{f}')), parse(sh('show', f'{c}:{f}'))
        for k in set(b) | set(h):
            if b.get(k) != h.get(k): last[(f, k)] = h.get(k)
cache = {}; bad = 0
for (f, k), v in last.items():
    if f not in cache: cache[f] = parse(open(os.path.join(wt, f), 'rb').read().decode('utf-8'))
    if cache[f].get(k) != v: bad += 1; print('MISMATCH', f.split('/')[-1], k[:60])
print('keys', len(last), 'mismatch', bad)
