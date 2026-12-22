# -*- coding: utf-8 -*-
"""修复：船只技能战令-A组(CID2272) 引用被换号残留指向周年巡游W4礼包；并清掉我的重复孤儿 Pack 130070/130071"""
import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = sys.argv[1]
ORPHAN = {"130070", "130071"}

def readlines(p):
    with open(p, "rb") as f:
        raw = f.read()
    out = []
    i = 0
    while i < len(raw):
        j = raw.find(b"\n", i)
        if j < 0:
            out.append((raw[i:], b"")); break
        eol = b"\r\n" if j > i and raw[j-1:j] == b"\r" else b"\n"
        out.append((raw[i:j-len(eol)+1], eol)); i = j + 1
    return out

def write(p, lines):
    tmp = p + ".tmp"
    with open(tmp, "wb") as f:
        for body, eol in lines:
            f.write(body); f.write(eol)
    os.replace(tmp, p)

log = []

# 1) BattlePassScore 2272 col4 -> 130074|130075
p = os.path.join(ROOT, "tsv/ActvBattlePassScore__BattlePassScore.tsv")
L = readlines(p); done = 0
for k, (body, eol) in enumerate(L):
    c = body.decode("utf-8").split("\t")
    if c and c[0] == "2272":
        assert c[4] == "130070|130071", "意外的现值: %r" % c[4]
        c[4] = "130074|130075"
        L[k] = ("\t".join(c).encode("utf-8"), eol); done += 1
assert done == 1, "命中 %d 行" % done
write(p, L); log.append("BattlePassScore 2272 col4 -> 130074|130075")

# 2) Pack 删除孤儿行
p = os.path.join(ROOT, "tsv/Pack__Pack.tsv")
L = readlines(p)
keep = [x for x in L if x[0].decode("utf-8").split("\t")[0] not in ORPHAN]
assert len(L) - len(keep) == 2, "删了 %d 行" % (len(L) - len(keep))
write(p, keep); log.append("Pack 删除孤儿行 130070/130071")

# 3) AO 100601 col49 白名单剔除
p = os.path.join(ROOT, "tsv/ActvOnline__ActvOnline.tsv")
L = readlines(p); done = 0
for k, (body, eol) in enumerate(L):
    c = body.decode("utf-8").split("\t")
    if c and c[0] == "100601" and len(c) > 49 and c[49]:
        parts = c[49].split("|")
        new = [x for x in parts if x not in ORPHAN]
        assert len(parts) - len(new) == 2, "白名单命中 %d" % (len(parts) - len(new))
        c[49] = "|".join(new)
        L[k] = ("\t".join(c).encode("utf-8"), eol); done += 1
assert done == 1
write(p, L); log.append("AO 100601 累充白名单剔除 130070/130071")

# 4) i18n key 摘除
p = os.path.join(ROOT, "tsv/i18n/Text__Text.tsv")
L = readlines(p); out = []; touched = 0; dropped = 0
for body, eol in L:
    c = body.decode("utf-8").split("\t")
    if c and ("_130070" in c[0] or "_130071" in c[0]):
        keys = [x for x in c[0].split("|") if not (x.endswith("_130070") or x.endswith("_130071"))]
        removed = len(c[0].split("|")) - len(keys)
        if removed:
            touched += removed
            if not keys:
                dropped += 1; continue
            c[0] = "|".join(keys)
            body = "\t".join(c).encode("utf-8")
    out.append((body, eol))
write(p, out); log.append("i18n 摘除 %d 个 key（整行删除 %d 行）" % (touched, dropped))

for x in log:
    print(" ✔", x)
