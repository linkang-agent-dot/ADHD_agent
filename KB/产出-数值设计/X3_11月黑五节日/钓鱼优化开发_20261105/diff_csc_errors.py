# -*- coding: utf-8 -*-
"""比较两份 x3_client_csc_check 日志的报错集合（去掉根路径和行列号），列出新增 / 消失的错误。
用法: python -X utf8 diff_csc_errors.py <baseline.log> <patched.log>"""
import re, sys, collections

SEP = chr(92)


def errs(path):
    out = collections.Counter()
    for line in open(path, encoding='utf-8', errors='replace'):
        m = re.search(r'(error [A-Z]+\d+)', line)
        if not m:
            continue
        p = line.split('(')[0].replace(SEP, '/')
        p = re.sub(r'^.*?/client/', 'client/', p)
        msg = line[line.index(m.group(1)):].strip()
        out[(p, msg)] += 1
    return out


b, w = errs(sys.argv[1]), errs(sys.argv[2])
print('baseline', sum(b.values()), 'patched', sum(w.values()))
new, gone = w - b, b - w
print('NEW', sum(new.values()))
for k, v in new.items():
    print('  +', v, k)
print('GONE', sum(gone.values()))
for k, v in list(gone.items())[:15]:
    print('  -', v, k)
