# -*- coding: utf-8 -*-
"""扫描 X3 gdconfig 所有 tsv 的首列(主键)重复行。"""
import sys, io, csv, subprocess
from collections import defaultdict, Counter
root = sys.argv[1]; ref = sys.argv[2]
names = subprocess.run(['git','-C',root,'ls-tree','-r','--name-only',ref],
                       capture_output=True, text=True, encoding='utf-8', errors='replace').stdout.split('\n')
names = [n.strip() for n in names if n.strip().startswith('tsv/') and n.strip().endswith('.tsv')]
total=0
for n in names:
    blob = subprocess.run(['git','-C',root,'show','%s:%s'%(ref,n)],
                          capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
    rows = list(csv.reader(io.StringIO(blob), delimiter='\t'))
    if len(rows) < 7: continue
    c = Counter()
    for r in rows[6:]:
        if r and r[0].strip(): c[r[0].strip()] += 1
    dups = {k:v for k,v in c.items() if v>1}
    if dups:
        total += len(dups)
        print('🔴 %-52s 重复主键 %d 个: %s' % (n, len(dups), list(dups.items())[:12]))
print('==== 合计重复主键: %d ====' % total)
