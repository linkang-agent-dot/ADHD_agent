# -*- coding: utf-8 -*-
"""X3 tsv 的「逻辑行」安全读写。

☠ 为什么需要它：X3 的 tsv 表**普遍含多行单元格**（引号内有真换行），
一个逻辑行可能跨多个物理行。直接按物理行 split('\n') 处理会：
  · 用 len(lines[5].split('\t')) 算列数 → 算小 → 追加的行被截断（实证：item 1232 Type=0 导表失败）
  · 按列追加时追到逻辑行中间 → 表头列数错乱（实证：HeroSkin 29→17 列）
而 csv.writer 全量重写又会把引号风格重排、diff 从 3 行炸成上百行。

✅ 正确姿势：按**引号奇偶配对**把物理行归并成逻辑行，改动只落在该逻辑行的**最后一个物理行**，
   其余物理行原样不动 —— 既正确又保持 diff 最小。
"""
import csv, io


def load(path):
    """返回 (phys, groups, rows, tail_nl)。
    phys=物理行列表；groups[i]=第 i 个逻辑行占用的物理行下标列表；rows=csv 解析出的逻辑行。"""
    raw = open(path, encoding='utf-8', newline='').read()
    tail_nl = raw.endswith('\n')
    phys = raw.split('\n')
    if tail_nl:
        phys = phys[:-1]
    groups, cur, q = [], [], 0
    for i, l in enumerate(phys):
        cur.append(i)
        q += l.count('"')
        if q % 2 == 0:
            groups.append(cur)
            cur = []
    assert not cur, '%s: 引号不配对，文件可能已损坏' % path
    rows = list(csv.reader(io.StringIO(raw), delimiter='\t'))
    assert len(groups) == len(rows), '%s: 逻辑行数不一致 %d vs %d' % (path, len(groups), len(rows))
    return phys, groups, rows, tail_nl


def save(path, phys, tail_nl):
    open(path, 'w', encoding='utf-8', newline='').write('\n'.join(phys) + ('\n' if tail_nl else ''))


def cell(v):
    """按需加引号（含 tab/引号/换行才加），与表内既有风格一致。"""
    return '"%s"' % v.replace('"', '""') if ('\t' in v or '"' in v or '\n' in v) else v


def row_text(rows, groups, phys, li):
    """取第 li 个逻辑行的完整原文（多物理行用 \n 连回）。"""
    return '\n'.join(phys[i] for i in groups[li])


def append_logical_row(phys, cells):
    """把一个逻辑行（cells 列表）追加到文件末尾。"""
    phys.append('\t'.join(cell(c) for c in cells))


def append_column(phys, groups, rows, values_per_row):
    """给每个逻辑行追加若干列。values_per_row(li, row) -> list[str]。
    改动只落在该逻辑行的最后一个物理行。"""
    for li, g in enumerate(groups):
        vals = values_per_row(li, rows[li])
        phys[g[-1]] = phys[g[-1]] + '\t' + '\t'.join(cell(v) for v in vals)


def set_cells(phys, groups, rows, li, col_idx_to_val):
    """改第 li 个逻辑行的若干格。**仅支持该逻辑行只占一个物理行**（占多行时抛错，避免改坏）。"""
    g = groups[li]
    assert len(g) == 1, '逻辑行 %d 跨 %d 个物理行，不能按 tab 直接改格' % (li, len(g))
    f = phys[g[0]].split('\t')
    for j, v in col_idx_to_val.items():
        while len(f) <= j:
            f.append('')
        f[j] = cell(v)
    phys[g[0]] = '\t'.join(f)
