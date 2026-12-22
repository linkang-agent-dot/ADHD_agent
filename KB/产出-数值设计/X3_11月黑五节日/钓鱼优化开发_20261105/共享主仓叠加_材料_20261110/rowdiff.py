import subprocess, sys
wt, tip, f, ids = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(',')
def rows(rev):
    t = subprocess.run(['git', '-C', wt, 'show', '%s:gdconfig/tsv/%s.tsv' % (rev, f)], capture_output=True).stdout.decode('utf-8').replace('\r\n', '\n').split('\n')
    h = next(l for l in t if l.startswith('ID\t')).split('\t')
    return h, {l.split('\t')[0]: l.split('\t') for l in t}
h, c = rows('HEAD'); _, t = rows(tip)
for i in ids:
    a, b = c.get(i), t.get(i)
    if a is None or b is None: print(f, i, 'cand' if a else 'NO-cand', 'tip' if b else 'NO-tip'); continue
    d = [(h[k] if k < len(h) else k, a[k] if k < len(a) else '', b[k] if k < len(b) else '') for k in range(max(len(a), len(b))) if (a[k] if k < len(a) else '') != (b[k] if k < len(b) else '')]
    print(f, i, [(x, y[:40], z[:40]) for x, y, z in d][:6])
