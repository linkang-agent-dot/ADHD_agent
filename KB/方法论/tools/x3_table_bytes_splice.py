# -*- coding: utf-8 -*-
"""共享主仓/本地服临时叠加：按 ID 把分支导出的几行「拼」进现有 ProtoGen/*.bytes，不整份覆盖（保住别人在途的行）。
2026-11-17 节日折扣券实机用。

表 bytes 结构（官方导表）：field1 = 行数(varint)，field2 = repeated {1: key(varint ID), 2: row(message)}，field3+ = 导表生成的二级索引（原样保留；
新增行进不了索引 ⇒ 只适合「替换已有行」或「只按 ID 查」的表，ActvTask/Reward 这类按索引查的表别用它加新行）。
i18n/<lang>.bytes：repeated field1 {1: key(string), 2: value(string)}。

用法
  table : python x3_table_bytes_splice.py table --base <现有.bytes> --patch <分支导出.bytes> --ids 1278,207104 --out <新.bytes>
  i18n  : python x3_table_bytes_splice.py i18n --base-dir <现有 i18n 目录> --tsv <Text__Text.tsv> --keys k1,k2 --out-dir <目录>
          （tsv 首列可为 'a|b' 合并键，按 | 拆开逐个写；已存在的 key 报错停）
  md5   : python x3_table_bytes_splice.py md5 --md5 <AllTableDataMd5.txt> --out <新md5> <相对名=新文件> ...
          （按「相对名 : md5」行替换，相对名如 Pack.bytes、i18n\\cn.bytes，两种斜杠都认）
"""
import argparse, hashlib, io, os


def rv(b, i):
    s = v = 0
    while True:
        c = b[i]; i += 1; v |= (c & 0x7F) << s; s += 7
        if c < 0x80:
            return v, i


def wv(v):
    o = bytearray()
    while v > 0x7F:
        o.append((v & 0x7F) | 0x80); v >>= 7
    o.append(v)
    return bytes(o)


def fields(b, raw=False):
    i = 0
    while i < len(b):
        st = i
        t, i = rv(b, i); f, w = t >> 3, t & 7
        if w == 0:
            v, i = rv(b, i)
        elif w == 2:
            n, i = rv(b, i); v = b[i:i + n]; i += n
        elif w == 1:
            v = b[i:i + 8]; i += 8
        elif w == 5:
            v = b[i:i + 4]; i += 4
        else:
            raise ValueError('wire %d' % w)
        yield (f, w, v, bytes(b[st:i])) if raw else (f, w, v)


def table_entries(b):
    """返回 (行数, [(ID, 行字节)], 其余顶层字段原始字节) —— 其余字段是导表生成的二级索引，原样保留。"""
    count, ents, rest = None, [], bytearray()
    for f, w, v, raw in fields(b, raw=True):
        if f == 1 and w == 0:
            count = v
        elif f == 2 and w == 2:
            key = next(x for x in fields(v) if x[0] == 1)[2]
            ents.append((key, bytes(v)))
        else:
            rest += raw
    return count, ents, bytes(rest)


def cmd_table(a):
    base = open(a.base, 'rb').read(); patch = open(a.patch, 'rb').read()
    bc, be, brest = table_entries(base); pc, pe, _ = table_entries(patch)
    assert bc == len(be) and pc == len(pe), (bc, len(be), pc, len(pe))
    pm = dict(pe); ids = [int(x) for x in a.ids.split(',')]
    # 保持原顺序（导表按字典序写出，不是按 ID 排序）：已有行原位替换，新行追加末尾 ⇒ 无改动时逐字节等于原文件
    order = [k for k, _ in be]; bm = dict(be); rep = add = 0
    for k in ids:
        assert k in pm, ('id not in patch', k)
        if k in bm:
            rep += 1
        else:
            add += 1; order.append(k)
        bm[k] = pm[k]
    out = bytearray(b'\x08' + wv(len(bm)))
    for k in order:
        e = bm[k]; out += b'\x12' + wv(len(e)) + e
    out += brest  # 二级索引原样接回
    open(a.out, 'wb').write(out)
    print('table', os.path.basename(a.base), 'rows', bc, '->', len(bm), 'replaced', rep, 'added', add, 'index_bytes_kept', len(brest))
    if add and brest:
        print('  WARN: 新增行不在二级索引里（按 ID 查得到，按索引列表查不到）')


LANGS = 'cn en sp fr id de kr zh ru ua jp it pl po tr th'.split()


def cmd_i18n(a):
    want = a.keys.split(',')
    rows = {}
    for l in io.open(a.tsv, encoding='utf-8').read().split('\n'):
        c = l.rstrip('\r').split('\t')
        for k in c[0].split('|'):
            if k in want:
                rows[k] = c
    miss = [k for k in want if k not in rows]
    assert not miss, ('keys not in tsv', miss)
    os.makedirs(a.out_dir, exist_ok=True)
    for i, lang in enumerate(LANGS):
        data = open(os.path.join(a.base_dir, lang + '.bytes'), 'rb').read()
        have = {bytes(next(x for x in fields(v) if x[0] == 1)[2]) for f, w, v in fields(data)}
        buf = bytearray()
        for k in want:
            assert k.encode() not in have, ('key already present', lang, k)
            c = rows[k]; val = (c[3 + i] or c[4] or c[3]).encode()
            e = b'\x0a' + wv(len(k.encode())) + k.encode() + b'\x12' + wv(len(val)) + val
            buf += b'\x0a' + wv(len(e)) + e
        open(os.path.join(a.out_dir, lang + '.bytes'), 'wb').write(data + bytes(buf))
    print('i18n appended', len(want), 'keys x', len(LANGS))


def cmd_md5(a):
    lines = open(a.md5, 'rb').read().decode('utf-8').split('\n')
    for spec in a.pairs:
        name, path = spec.split('=', 1)
        new = hashlib.md5(open(path, 'rb').read()).hexdigest()
        norm = name.replace('/', '\\')
        hit = [i for i, l in enumerate(lines) if l.split(' : ')[0].replace('/', '\\').strip() == norm]
        assert len(hit) == 1, (name, len(hit))
        i = hit[0]; head = lines[i].split(' : ')[0]; tail = '\r' if lines[i].endswith('\r') else ''
        lines[i] = head + ' : ' + new + tail
    open(a.out, 'wb').write('\n'.join(lines).encode('utf-8'))
    print('md5 updated', len(a.pairs))


if __name__ == '__main__':
    p = argparse.ArgumentParser(); s = p.add_subparsers(dest='c', required=True)
    t = s.add_parser('table'); t.add_argument('--base', required=True); t.add_argument('--patch', required=True); t.add_argument('--ids', required=True); t.add_argument('--out', required=True)
    n = s.add_parser('i18n'); n.add_argument('--base-dir', required=True); n.add_argument('--tsv', required=True); n.add_argument('--keys', required=True); n.add_argument('--out-dir', required=True)
    m = s.add_parser('md5'); m.add_argument('--md5', required=True); m.add_argument('--out', required=True); m.add_argument('pairs', nargs='+')
    a = p.parse_args(); {'table': cmd_table, 'i18n': cmd_i18n, 'md5': cmd_md5}[a.c](a)
