# -*- coding: utf-8 -*-
"""共享主仓客户端 i18n 只追加新 key（不整份重生成，避免冲掉别人的在途文本）：
16 个 i18n/*.bytes 末尾追加 repeated entry（map 字段拼接合法）+ AllTableDataMd5.txt 对应行换 md5。
key 来源 = 分支 Text__Text.tsv 里以 PREFIX 开头的行。
--override：key 已存在就**原地替换**那条 entry（其余字节不动），不存在的照常追加 ⇒ 改已有译文（11-17 星璃 L1~L3 缩句后的新译文）。
  ☠ 不能「重复 key 再追加一条」：客户端 LocalizationInnerDictMessage 读 map 用 Dictionary.Add，重复 key 抛
    「An item with the same key has already been added」，启动卡在 Tip 弹窗（11-17 实测）。"""
import io, hashlib, sys
P = r'C:\x3-project\client\Assets\Res\Config\ProtoGen'
# 用法：python x3_i18n_bytes_append.py <分支的 Text__Text.tsv> <key 前缀>   （叠加录屏用；还原靠 x3_overlay_incr 的 extra/record 备份）
TSV = sys.argv[1]
PREFIX = sys.argv[2]
OVERRIDE = '--override' in sys.argv[3:]
langs = 'cn en sp fr id de kr zh ru ua jp it pl po tr th'.split()
rows = [l.rstrip('\r') for l in io.open(TSV, encoding='utf-8').read().split('\n') if l.startswith(PREFIX)]


def vi(b, v):
    while v > 0x7F:
        b.append((v & 0x7F) | 0x80); v >>= 7
    b.append(v)


def ld(b, f, d):
    vi(b, (f << 3) | 2); vi(b, len(d)); b.extend(d)


def rv(d, i):
    v, sh = 0, 0
    while True:
        x = d[i]; i += 1; v |= (x & 0x7F) << sh; sh += 7
        if x < 0x80:
            return v, i


def entries(d):
    """顶层字段切片 [(field, start, end, key_or_None)]；只认 varint/LD，别的类型直接报错。"""
    out, i = [], 0
    while i < len(d):
        s0 = i; tag, i = rv(d, i); f, wt = tag >> 3, tag & 7
        if wt == 0:
            _, i = rv(d, i); out.append((f, s0, i, None))
        elif wt == 2:
            n, j = rv(d, i); body = d[j:j + n]; i = j + n; key = None
            if f == 1 and body[:1] == bytes([0x0A]):
                kl, k = rv(body, 1); key = bytes(body[k:k + kl])
            out.append((f, s0, i, key))
        else:
            raise SystemExit('unexpected wire type %d at %d' % (wt, s0))
    assert i == len(d)
    return out


md5p = P + r'\AllTableDataMd5.txt'
txt = open(md5p, 'rb').read().decode('utf-8')
outs, skipped = {}, []
for i, lang in enumerate(langs):  # 先全算、后统一写：任何一个语种出错都不留半截（11-17 旧版逐语种边算边写：cn、en 已写入，en 的清单断言才挂）
    bp = P + r'\i18n\%s.bytes' % lang
    data = open(bp, 'rb').read()
    ents = entries(data)
    idx = {}
    for k, (f, a, b, key) in enumerate(ents):
        if key is not None:
            assert key not in idx, ('源文件已有重复 key', lang, key); idx[key] = k
    repl, buf = {}, bytearray()
    for r in rows:
        c = r.split('	')
        e = bytearray(); ld(e, 1, c[0].encode()); ld(e, 2, (c[3 + i] or c[4] or c[3]).encode())
        ent = bytearray(); ld(ent, 1, e)
        if c[0].encode() in idx:
            if not OVERRIDE:
                raise SystemExit('key already present: ' + c[0])
            repl[idx[c[0].encode()]] = bytes(ent)
        else:
            buf += ent
    new = b''.join(repl.get(k, data[a:b]) for k, (f, a, b, key) in enumerate(ents)) + bytes(buf)
    chk = [x[3] for x in entries(new) if x[3] is not None]
    assert len(chk) == len(set(chk)), ('写后有重复 key', lang)
    outs[bp] = new
    old, nm = hashlib.md5(data).hexdigest(), hashlib.md5(new).hexdigest()
    n = txt.count(old)
    if n == 1:
        txt = txt.replace(old, nm)
    else:  # ☠ 共享主仓的清单可能早已和 bytes 对不上（11-17：16 语里 15 个不符，游戏照常跑）⇒ 不符的不动清单
        assert n == 0, (lang, n); skipped.append(lang)
for bp, new in outs.items():
    open(bp, 'wb').write(new)
open(md5p, 'wb').write(txt.encode('utf-8'))
print('replaced/appended', len(rows), 'keys x', len(langs), '; md5 清单原本就不符、未改:', skipped)
