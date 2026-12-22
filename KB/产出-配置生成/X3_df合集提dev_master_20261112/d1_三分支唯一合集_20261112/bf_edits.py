"""黑五 11-12 追加改值（d1）：在指定 worktree 上按 ID 精确改行，断言旧值，保留原字节/行尾。
用法: python bf_edits.py <wt_root>   （幂等：已是目标值则跳过）
"""
import sys, os
root = sys.argv[1]
T = os.path.join(root, 'gdconfig', 'tsv')
log = []

def load(name):
    p = os.path.join(T, name)
    b = open(p, 'rb').read()
    return p, b.split(b'\n')

def save(p, lines):
    open(p, 'wb').write(b'\n'.join(lines))

def find(lines, key):
    idx = [i for i, l in enumerate(lines) if l.split(b'\t', 1)[0] == key.encode()]
    assert len(idx) == 1, (key, idx)
    return idx[0]

def header(lines, name):
    for i, l in enumerate(lines[:2000]):
        cols = l.rstrip(b'\r').split(b'\t')
        if name.encode() in cols and cols[0] == b'ID':
            return cols.index(name.encode())
    raise SystemExit('no header ' + name)

def set_cell(fname, key, col_name, old, new):
    p, L = load(fname)
    c = header(L, col_name)
    i = find(L, key)
    cr = L[i].endswith(b'\r')
    cols = L[i].rstrip(b'\r').split(b'\t')
    cur = cols[c].decode()
    if cur == new:
        log.append(f'SKIP {fname} {key}.{col_name} already {new}'); return
    assert cur == old, (fname, key, col_name, cur)
    cols[c] = new.encode()
    L[i] = b'\t'.join(cols) + (b'\r' if cr else b'')
    save(p, L)
    log.append(f'SET  {fname} {key}.{col_name}: {old} -> {new}')

def insert_after(fname, anchor, template, newrow):
    p, L = load(fname)
    if any(l.split(b'\t', 1)[0] == newrow[0].encode() for l in L):
        log.append(f'SKIP {fname} {newrow[0]} exists'); return
    ti = find(L, template)
    cr = L[ti].endswith(b'\r')
    tcols = L[ti].rstrip(b'\r').split(b'\t')
    cols = [x.encode() for x in newrow] + tcols[len(newrow):]
    assert all(x == b'' for x in tcols[len(newrow):]), tcols
    ai = find(L, anchor)
    L.insert(ai + 1, b'\t'.join(cols) + (b'\r' if cr else b''))
    save(p, L)
    log.append(f'ADD  {fname} {newrow} after {anchor}')

set_cell('Skin__Skin.tsv', '1025', 'UnlockDate', '2026-11-06 00:00:00', '2026-11-13 00:00:00')
set_cell('Reward__Reward.tsv', '16120300', 'MinNum', '1500', '500')
set_cell('ActvOnline__ActvOnline.tsv', '102818', 'ItemRecycle',
         '1057,4200100|1058,4200101|1202,82062012', '1057,2100|1058,2100|1202,82062012')
# 集市：照万圣 P1 先例 135309（1 个 / 160×1202 / 限购30 / Sort996），用户已点头
insert_after('ActvExchange__ActvExchange.tsv', '135814', '135309',
             ['135815', '1358', '1', '1242', '黑五钥匙', '1', '1202', '160', '30', '996'])
insert_after('ActvExchange__ActvExchange.tsv', '136114', '135309',
             ['136115', '1361', '1', '3791001', '星璃老虎机币', '1', '1202', '160', '30', '996'])
print('\n'.join(log))
