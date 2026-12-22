# -*- coding: utf-8 -*-
"""扫一组 MR 的 Text 改动：逐 key 查（以 df 现 tip 为准）16 语是否齐、是否中文/英文泄漏；改动行再查「中文改了、外语没跟着改」。
用法：python mr_i18n_scan.py <refs文件: iid base head merge> <df ref>"""
import subprocess, sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
REPO = 'C:/x3-project'
P = 'gdconfig/tsv/i18n/Text__Text.tsv'
L = ['cn', 'en', 'sp', 'fr', 'id', 'de', 'kr', 'zh', 'ru', 'ua', 'jp', 'it', 'pl', 'po', 'tr', 'th']
CJK = re.compile(r'[\u4e00-\u9fff]')


def git(*a):
    return subprocess.run(['git', '-C', REPO, *a], capture_output=True).stdout.decode('utf-8')


def table(ref):
    m = {}
    for l in git('show', f'{ref}:{P}').split('\n'):
        c = l.split('\t')
        if len(c) < 19:
            continue
        cells = [x[1:-1].replace('""', '"') if len(x) > 1 and x[0] == '"' and x[-1] == '"' else x for x in c]
        for k in cells[0].split('|'):
            if k.startswith(('TXT_', 'Text_', 'LC_')):
                m[k] = cells
    return m


refs = [l.split() for l in open(sys.argv[1], encoding='utf-8') if l.strip()]
df = table(sys.argv[2])
for iid, base, head, merge in refs:
    diff = git('diff', '-U0', base, head, '--', P)
    keys = sorted({k for l in diff.split('\n') if l.startswith('+') and not l.startswith('+++')
                   for k in l[1:].split('\t')[0].strip('"').split('|') if k.startswith(('TXT_', 'Text_', 'LC_'))})
    if not keys:
        print(f'!{iid}: 无 Text 改动')
        continue
    B, H = table(base), table(head)
    print(f'!{iid}: {len(keys)} 个 key')
    for k in keys:
        c = df.get(k)
        if c is None:
            print(f'   {k}: df 现 tip 已无此 key（被后续改掉/删掉）')
            continue
        empty = [l for i, l in enumerate(L) if not c[3 + i].strip()]
        cjk = [l for i, l in enumerate(L) if l not in ('cn', 'zh', 'jp') and CJK.search(c[3 + i])]
        enl = [l for i, l in enumerate(L) if l not in ('cn', 'en') and c[3 + i] == c[4] and CJK.search(c[3]) and not re.fullmatch(r'[\d%$.,:+\-x×/ ]+', c[4])]
        stale = []
        if k in B and k in H and B[k][3] != H[k][3]:
            stale = [l for i, l in enumerate(L[1:], 1) if B[k][3 + i] == H[k][3 + i] and B[k][3 + i].strip()]
        st = '齐' if not (empty or cjk or enl or stale) else ''
        bits = []
        if empty: bits.append('空:' + ','.join(empty))
        if cjk: bits.append('含中文:' + ','.join(cjk))
        if enl: bits.append('照抄英文:' + ','.join(enl))
        if stale: bits.append('中文改了外语没跟:' + ','.join(stale))
        print(f'   {k}: {st or " / ".join(bits)} | cn={c[3][:40]}')
