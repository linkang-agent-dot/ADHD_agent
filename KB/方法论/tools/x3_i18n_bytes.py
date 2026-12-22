"""读 X3 多语言 bytes（ProtoGen/i18n/<lang>.bytes）为 dict。格式见 gdconfig/Tools/table_exporter/gen_i18n.py：
repeated Entry{string key=1; string value=2;} 外层 field=1。
  python x3_i18n_bytes.py <bytes路径> [key ...]   # 打条数，或查指定 key
"""
import sys


def _varint(b, i):
    v = s = 0
    while True:
        c = b[i]; i += 1
        v |= (c & 0x7F) << s; s += 7
        if c < 0x80:
            return v, i


def load(path):
    b = open(path, "rb").read()
    out, i = {}, 0
    while i < len(b):
        tag, i = _varint(b, i)
        ln, i = _varint(b, i)
        entry, i = b[i:i + ln], i + ln
        if tag >> 3 != 1:
            continue
        j, k, v = 0, "", ""
        while j < len(entry):
            t, j = _varint(entry, j)
            l, j = _varint(entry, j)
            s = entry[j:j + l].decode("utf-8", "replace"); j += l
            if t >> 3 == 1:
                k = s
            elif t >> 3 == 2:
                v = s
        out[k] = v
    return out


if __name__ == "__main__":
    d = load(sys.argv[1])
    print(len(d), "entries")
    for k in sys.argv[2:]:
        print(k, "=>", d.get(k))
