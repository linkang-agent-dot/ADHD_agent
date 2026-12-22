# python chain_check.py <dst_ref> <c1> <c2> ...  按顺序的一串源提交：每个被改的 key，目标现值应等于该串里第一次改它之前的值
import subprocess, sys, collections
R = r'C:\x3-project'; dst, cs = sys.argv[1], sys.argv[2:]
def sh(*a): return subprocess.run(['git', '-C', R] + list(a), capture_output=True).stdout.decode('utf-8', 'replace')
def rows(ref, f):
    d = {}
    for l in sh('show', f'{ref}:{f}').split('\n'):
        k = l.split('\t', 1)[0]
        if k: d.setdefault(k, l)
    return d
first = {}; files = collections.OrderedDict()
for c in cs:
    for f in sh('diff', '--name-only', c + '^', c, '--', 'gdconfig/tsv').split():
        b, h = rows(c + '^', f), rows(c, f)
        for k in set(b) | set(h):
            if b.get(k) != h.get(k) and (f, k) not in first:
                first[(f, k)] = b.get(k)
        files[f] = 1
bad = 0; cache = {}
for (f, k), v in first.items():
    if f not in cache: cache[f] = rows(dst, f)
    if cache[f].get(k) != v:
        bad += 1; print('DIFF', f.split('/')[-1], k[:60])
print('keys', len(first), 'bad', bad)
