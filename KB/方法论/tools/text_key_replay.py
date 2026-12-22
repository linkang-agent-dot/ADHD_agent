# -*- coding: utf-8 -*-
"""按 key 重放 Text 行：把源分支 base..head 改动 / 新增的 Text 行，按业务键落到目标 worktree。
改动行：目标里同 key 行整行换成 head 版（先断言目标行 == base 行，或仅引号差异）。新增行：插在 head 里它前一行的 key 之后。
用法：python text_key_replay.py <repo> <base> <head> <目标Text.tsv>"""
import subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
repo, base, head, dst = sys.argv[1:5]
P = 'gdconfig/tsv/i18n/Text__Text.tsv'
CR, LF = chr(13), chr(10)


def show(ref):
    return subprocess.run(['git', '-C', repo, 'show', f'{ref}:{P}'], capture_output=True).stdout.decode('utf-8')


def unq(line):
    return [c[1:-1].replace('""', '"') if len(c) > 1 and c[0] == '"' and c[-1] == '"' else c for c in line.split('\t')]


def keymap(lines):
    return {l.split('\t')[0]: i for i, l in enumerate(lines) if l.split('\t')[0]}


b_raw, h_raw = show(base), show(head)
nl = CR + LF if (CR + LF) in h_raw else LF
B, Hh = b_raw.split(nl), h_raw.split(nl)
bk, hk = keymap(B), keymap(Hh)
raw = open(dst, 'rb').read().decode('utf-8')
dnl = CR + LF if (CR + LF) in raw else LF
D = raw.split(dnl)


def dkey(key):
    """目标里包含该 key 的行（首列可能被别人打包过）"""
    hit = [i for i, l in enumerate(D) if l.split('\t')[0] == key]
    return hit[0] if len(hit) == 1 else None


diff = subprocess.run(['git', '-C', repo, 'diff', '-U0', base, head, '--', P], capture_output=True).stdout.decode('utf-8')
KEYS = {l[1:].split('\t')[0] for l in diff.split('\n') if l.startswith('+') and not l.startswith('+++')}
print('diff 里的 key', len(KEYS), sorted(KEYS))
changed, added = 0, 0
for i, line in enumerate(Hh):
    k = line.split('\t')[0]
    if k not in KEYS:
        continue
    if k in bk and B[bk[k]] == line:
        continue
    if k in bk:  # 改动行（含首列打包追加）
        j = dkey(k)
        assert j is not None, ('目标缺行', k)
        assert unq(D[j]) == unq(B[bk[k]]), ('目标行已被别人实质改过，需人工合', k)
        D[j] = line
        changed += 1
    else:  # 首列 key 变了（打包追加）也落在这里：按 head 前一行锚点处理
        old_keys = [x for x in k.split('|')]
        base_key = next((x for x in [k.split('|')[0]] if x in bk), None)
        prev = Hh[i - 1].split('\t')[0]
        if base_key and '|' in k:
            j = dkey(B[bk[base_key]].split('\t')[0])
            assert j is not None and unq(D[j])[1:] == unq(B[bk[base_key]])[1:], ('打包行目标侧有变', k)
            D[j] = line
            changed += 1
            continue
        assert dkey(k) is None, ('目标已有该 key', k)
        a = dkey(prev)
        assert a is not None, ('锚点缺失', prev)
        D.insert(a + 1, line)
        added += 1
open(dst, 'wb').write(dnl.join(D).encode('utf-8'))
print('改', changed, '新增', added)
