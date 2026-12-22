# -*- coding: utf-8 -*-
"""修复 batch36 首次运行后排行榜 Reward 组行 ID 不连续的问题。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anniv_common import *

f = "Reward__Reward.tsv"
lines = read(f)
groups = [str(x) for x in range(2075, 2091)]
buckets = {}
for group_id in groups:
    rows = [ln.split("\t") for ln in lines
            if len(ln.split("\t")) > 14 and ln.split("\t")[1] == group_id]
    expected = 6 if group_id not in ("2082", "2090") else 5
    assert len(rows) == expected, "组%s 行数异常: %s" % (group_id, len(rows))
    rows.sort(key=lambda x: int(x[14]))
    assert [int(x[14]) for x in rows] == list(range(1, expected + 1)), \
        "组%s DisplayOrder异常" % group_id
    buckets[group_id] = rows

lines = [ln for ln in lines
         if not (len(ln.split("\t")) > 1 and ln.split("\t")[1] in groups)]
seq = reward_seq(lines)
out = []
for group_id in groups:
    start = seq
    for row in buckets[group_id]:
        row[0] = str(seq)
        out.append("\t".join(row))
        seq += 1
    assert seq - start == len(buckets[group_id])

append_block(f, lines, out)

check = read(f)
for group_id in groups:
    ids = sorted(int(ln.split("\t")[0]) for ln in check
                 if len(ln.split("\t")) > 1 and ln.split("\t")[1] == group_id)
    assert ids == list(range(ids[0], ids[0] + len(ids))), \
        "组%s 仍不连续: %s" % (group_id, ids)
print("Reward排行榜16组已整体搬到连续ID块: %s-%s" % (out[0].split("\t")[0], out[-1].split("\t")[0]))
