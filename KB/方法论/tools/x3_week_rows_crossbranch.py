"""某人某段时间动过的 tsv 行，在多条分支上逐行比对，找漏同步/分叉。

用法：python x3_week_rows_crossbranch.py --since 2026-10-19 [--author linkang]
        [--src origin/dev_festival,origin/dev] [--cmp origin/dev_festival,origin/dev,origin/qa] [--out diff.json]
--src = 从哪些分支收集该作者的提交（取改动行首列 ID）；--cmp = 拿这些分支逐行比（同 ID 多行按排序后整体比）。
输出：每个不一致的 表/ID 及各分支行数；--out 落完整行内容。先 `git -C C:\\x3-project fetch` 再跑。
2026-10-22 周提交审查实证：31 张表里只抓出 109401 IsOn 只改了 df 一处漏同步。
"""
import argparse, collections, json, subprocess

R = r'C:\x3-project'


def g(*a):
    return subprocess.run(['git', '-C', R] + list(a), capture_output=True).stdout.decode('utf-8', 'replace')


ap = argparse.ArgumentParser()
ap.add_argument('--since', required=True)
ap.add_argument('--author', default='linkang')
ap.add_argument('--src', default='origin/dev_festival,origin/dev')
ap.add_argument('--cmp', default='origin/dev_festival,origin/dev,origin/qa')
ap.add_argument('--out')
a = ap.parse_args()

commits = set()
for b in a.src.split(','):
    commits |= set(g('log', b, '--since=' + a.since, '--author=' + a.author, '--no-merges', '--format=%H', '--', 'gdconfig/tsv').split())
touched = collections.defaultdict(lambda: collections.defaultdict(set))  # file -> key -> commits
for c in commits:
    cur = None
    for ln in g('show', c, '-U0', '--format=', '--', 'gdconfig/tsv').splitlines():
        if ln.startswith('+++ b/'):
            cur = ln[6:]; continue
        if ln.startswith('--- ') or ln.startswith('+++ '):
            continue
        if cur and ln[:1] in '+-':
            k = ln[1:].split('\t')[0]
            if k.strip():
                touched[cur][k].add(c[:11])

BR = a.cmp.split(',')
out = []
for f, keys in sorted(touched.items()):
    maps = {}
    for b in BR:
        m = collections.defaultdict(list)
        for ln in g('show', '%s:%s' % (b, f)).splitlines():
            m[ln.split('\t')[0]].append(ln)
        maps[b] = m
    for k, cs in sorted(keys.items()):
        v = [sorted(maps[b].get(k, [])) for b in BR]
        if any(x != v[0] for x in v[1:]):
            out.append(dict(f=f.split('/')[-1], k=k, c=sorted(cs), rows={b: x for b, x in zip(BR, v)}))

print('表数', len(touched), '不一致', len(out))
for o in out:
    st = lambda x: 'MISSING' if not x else '%drows' % len(x)
    print(o['f'], o['k'], ' '.join('%s=%s' % (b.split('/')[-1], st(o['rows'][b])) for b in BR), ','.join(o['c']))
if a.out:
    json.dump(out, open(a.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
