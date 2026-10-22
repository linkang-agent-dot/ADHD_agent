#!/usr/bin/env python3
"""周蒸馏第一步：按 checkpoint 行偏移聚合 REPEAT_LOG 再犯计数。

用法：python distill_aggregate.py
读 errata/_distill_checkpoint.txt 的 merged_through_line=N，聚合第 N+1 行起的条目，
按 kind(lesson/lint/errata) 分组输出 key 频次。聚合之后的判断（errata→规则行主题映射、
新规则提炼、gate 升级）是人工/模型工作，见 memory: codex-lessons-weekly-distill。
跑完蒸馏记得：①回写 checkpoint（时间戳 + 新 merged_through_line）；②若为验证 gate
跑过冒烟测试，把测试污染的 lint 条目从 REPEAT_LOG 清掉再定稿行数。
"""
import collections
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ERRATA = Path(r"C:\ADHD_agent\CodexMemory\errata")

ckpt = (ERRATA / "_distill_checkpoint.txt").read_text(encoding="utf-8")
m = re.search(r"merged_through_line=(\d+)", ckpt)
start = int(m.group(1)) if m else 0
if not m:
    print("!! checkpoint 无 merged_through_line（旧格式），从 0 行起——自行按日期截窗口")

lines = (ERRATA / "REPEAT_LOG.jsonl").read_text(encoding="utf-8").splitlines()
rows = [json.loads(l) for l in lines[start:] if l.strip()]
print(f"checkpoint 行偏移 {start}，本窗口 {len(rows)} 条（文件现共 {len(lines)} 行）")
kinds = collections.Counter(r["kind"] for r in rows)
print("分布：", dict(kinds))
for kind in ("lesson", "lint", "errata"):
    print(f"\n===== {kind}")
    c = collections.Counter(r["key"] for r in rows if r["kind"] == kind)
    for k, v in c.most_common(80):
        print(v, "|", k[:110])
