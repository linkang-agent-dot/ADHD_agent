# -*- coding: utf-8 -*-
"""Unity 保存 prefab 会重排 YAML 对象顺序 → diff 里出现成百行假删除。按 git 基线的对象顺序重写，新增对象追加到末尾，
只留真实改动（新增节点 / 被改对象）。用法：python prefab_keep_order.py <repo> <ref> <prefab相对路径>"""
import re, subprocess, sys
repo, ref, P = sys.argv[1:4]
old = subprocess.run(['git', 'show', '%s:%s' % (ref, P)], capture_output=True, cwd=repo).stdout.decode('utf-8')
new = open('%s/%s' % (repo, P), encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in old else '\n'
def split(t):
    parts = re.split(r'(?=^--- !u!)', t.replace('\r\n', '\n'), flags=re.M); d = {}; order = []
    for blk in parts[1:]:
        k = re.match(r'--- !u!\d+ &(\d+)', blk).group(1); d[k] = blk if blk.endswith('\n') else blk + '\n'; order.append(k)
    return parts[0], d, order
ho, do, oo = split(old); hn, dn, on = split(new)
miss = [k for k in oo if k not in dn]
out = ho + ''.join(dn.get(k, do[k]) if k in dn else '' for k in oo) + ''.join(dn[k] for k in on if k not in do)
open('%s/%s' % (repo, P), 'w', encoding='utf-8', newline='').write(out.replace('\n', nl))
print('removed', len(miss), 'changed', len([k for k in oo if k in dn and do[k] != dn[k]]), 'added', len([k for k in on if k not in do]))
