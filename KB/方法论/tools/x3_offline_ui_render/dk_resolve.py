# -*- coding: utf-8 -*-
"""DK → objPath（主仓 Path_*.asset），并报主仓文件是否在盘（不在则需从 WT / df 取）。"""
import glob, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
def resolve(root, dks):
    out = {}
    for p in glob.glob(os.path.join(root, r'client\Assets\Res\Config\DisplayKey\Path_*.asset')):
        s = open(p, encoding='utf-8').read()
        for dk in dks:
            m = re.search(r'- key: ' + re.escape(dk) + r'\s*\n\s*objPath: (.*)', s)
            if m and dk not in out:
                out[dk] = m.group(1).strip()
    return out
if __name__ == '__main__':
    dks = sys.argv[1:]
    for root in (r'C:\x3-project', r'D:\x3p-wt-discount-coupon-df-20261117'):
        r = resolve(root, dks)
        for dk in dks:
            op = r.get(dk)
            f = os.path.join(r'C:\x3-project\client', op) if op else None
            print(root[:14], dk, op, 'main_on_disk=%s' % (os.path.exists(f) and os.path.getsize(f) > 500) if f else '')
