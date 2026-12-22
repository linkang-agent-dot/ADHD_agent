# -*- coding: utf-8 -*-
"""比对工作区 tsv 与某个 git ref 的同名文件，按第一列 ID 做行级三态判定。"""
import io, subprocess, sys, os

repo = sys.argv[1]
path = sys.argv[2]
ref = sys.argv[3] if len(sys.argv) > 3 else 'origin/dev_festival'


def rows(text):
    d = {}
    for ln in text.splitlines():
        if not ln.strip():
            continue
        c = ln.split('\t')
        k = c[0].strip()
        if not k or not k.lstrip('-').isdigit():
            continue
        d[k] = ln
    return d


remote = subprocess.run(['git', '-C', repo, 'show', '%s:%s' % (ref, path)],
                        capture_output=True)
R = rows(remote.stdout.decode('utf-8', 'replace'))
L = rows(io.open(os.path.join(repo, path), encoding='utf-8', errors='replace').read())

only_local = [k for k in L if k not in R]
only_remote = [k for k in R if k not in L]
changed = [k for k in L if k in R and L[k] != R[k]]

print('file =', path, ' ref =', ref)
print('  本地独有行 :', len(only_local))
print('  远端独有行 :', len(only_remote))
print('  同ID内容不同:', len(changed))


def show(title, keys, src):
    if not keys:
        return
    print('  ---', title, '---')
    for k in sorted(keys, key=lambda x: int(x))[:40]:
        print('   ', src[k][:150])
    if len(keys) > 40:
        print('    ... 另 %d 行' % (len(keys) - 40))


show('本地独有(未提交的新增行)', only_local, L)
show('远端独有(本地缺，说明本地是旧快照)', only_remote, R)
show('同ID内容不同', changed, L)
