# -*- coding: utf-8 -*-
"""列出 X3 ActvOnline 里所有配了 ItemRecycle 的活动：道具名 → 补偿 Reward 内容。
用法: python x3_itemrecycle_audit.py [分支=origin/dev_festival] [--grp-min N]
本脚本仅列引用，不自动判价值通过。2026-11-04用户新规则：抽奖道具→R2100（钻×1）；兑换道具→R82062012（1分钟通用加速11001×1）。
R2022（钻×100）是历史口径，不能当正确克隆源；实际余额敞口、结束补发及跨期例外另核（见 must-check.md「ItemRecycle 回收补偿别按钥匙价配」）。
"""
import csv, io, subprocess, sys
REPO = r'C:\x3-project'
args = sys.argv[1:]
gmin = 0
if '--grp-min' in args:
    k = args.index('--grp-min'); gmin = int(args[k + 1]); del args[k:k + 2]
ref = args[0] if args else 'origin/dev_festival'
def load(t):
    raw = subprocess.check_output(['git', '-C', REPO, 'show', f'{ref}:gdconfig/tsv/{t}.tsv'])
    return list(csv.reader(io.StringIO(raw.decode('utf-8-sig')), delimiter='\t'))
def hdr(rows, key):
    for i, r in enumerate(rows[:10]):
        if key in r: return i, {n: j for j, n in enumerate(r) if n}
ao = load('ActvOnline__ActvOnline'); hi, ix = hdr(ao, 'ItemRecycle')
it = load('Item__Item'); ihi, _ = hdr(it, 'ID'); items = {r[0]: r[1] for r in it[ihi+1:] if r and r[0]}
rw = load('Reward__Reward'); rhi, _ = hdr(rw, 'ID'); rews = {}
for r in rw[rhi+1:]:
    if len(r) > 6 and r[1]: rews.setdefault(r[1], []).append(f"{items.get(r[3], r[3])}x{r[5]}")
g = lambda r, k: r[ix[k]] if ix[k] < len(r) else ''
for r in ao[hi+1:]:
    if not r or not r[0].isdigit() or not g(r, 'ItemRecycle'): continue
    if int(g(r, 'GroupId') or 0) < gmin: continue
    parts = [f"{a}[{items.get(a, '?')}]->R{b}{rews.get(b)}" for a, b in (p.split(',') for p in g(r, 'ItemRecycle').split('|'))]
    print(r[0], r[1][:40], 'grp', g(r, 'GroupId'), 'IsOn', g(r, 'IsOn'), '\n   ', ' ; '.join(parts))
