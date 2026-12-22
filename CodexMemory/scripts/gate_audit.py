#!/usr/bin/env python3
"""闸门反向体检：每周蒸馏的第二步（第一步 distill_aggregate.py，收尾 distill_verify.py）。

背景（2026-09-04 立）：闸门是物理阻断，**规则错了就是每周上百次误拦**，还会诱发
「自责 errata」——模型把被误拦当成自己犯错写进流水，再抬高规则卡计数，形成假账闭环。
当周实测：174 次 lint 拦截里 129 次（74%）来自两条有缺陷的规则：
  - rg-glob-after-path：规则本身是错的（rg 的 -g 放在路径之后完全正常），99 次全是误拦；
  - ps-foreach-pipe：正则只咬到 foreach 体内第一个右花括号，体内合法嵌套管道全被误判。

用法：
  python gate_audit.py                                  # 审 checkpoint 之后的新增（周中抽查）
  python gate_audit.py <窗口快照.jsonl> --from 1207      # 审已冻结的本周窗口（周蒸馏用这个）
  python gate_audit.py --from 0                         # 审全量历史

输出=每条规则的命中数 + 去重样本 note + 零命中规则清单。**判定仍是人工/模型工作**：
拿着样本 note 逐条问「这是真违规吗」，可疑的当场在 shell 里跑正/反两种写法实测，
再决定「有效 / 收紧正则并配反向测试 / 规则本身错就退役」。
零污染：importlib 只读 RULES，不调 main/log_repeat，不写 REPEAT_LOG。
"""
import collections
import importlib.util
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ERRATA = Path("C:/ADHD_agent/CodexMemory/errata")
GATE = Path("C:/Users/linkang/.codex/hooks/cmd_lint_gate.py")
SAMPLES = 8
HIGH = 20


def load_gate_rule_names():
    """把 gate 当模块导入，只读 RULES 表 —— 不调 main/log_repeat，无副作用。"""
    spec = importlib.util.spec_from_file_location("cmd_lint_gate", GATE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return [r[0] for r in mod.RULES]


def checkpoint_offset():
    text = (ERRATA / "_distill_checkpoint.txt").read_text(encoding="utf-8")
    m = re.search("merged_through_line=([0-9]+)", text)
    return int(m.group(1)) if m else 0


def parse_args(argv):
    src, start = None, None
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--from":
            i += 1
            start = int(argv[i])
        elif a.startswith("--from="):
            start = int(a.split("=", 1)[1])
        else:
            src = Path(a)
        i += 1
    if src is None:
        src = ERRATA / "REPEAT_LOG.jsonl"
    if start is None:
        start = checkpoint_offset()
        origin = "checkpoint"
    else:
        origin = "命令行"
    return src, start, origin


def main():
    src, start, origin = parse_args(sys.argv[1:])
    lines = src.read_text(encoding="utf-8").splitlines()
    if start > len(lines):
        print("!! 窗口起点 " + str(start) + " 超过文件行数 " + str(len(lines))
              + " —— 口径不对，请显式传 --from。")
        return 1

    rows = [json.loads(l) for l in lines[start:] if l.strip()]
    lint = [r for r in rows if r.get("kind") == "lint"]
    print("源: " + str(src))
    print("窗口: 第 " + str(start + 1) + "-" + str(len(lines)) + " 行（起点来自"
          + origin + "），共 " + str(len(rows)) + " 条，其中 lint " + str(len(lint)) + " 条")
    if not rows:
        print("窗口为空 —— 若在周蒸馏流程里，说明该传冻结快照 + 上一次的 --from。")
        return 0

    try:
        names = load_gate_rule_names()
        print("gate RULES: " + str(len(names)) + " 条")
    except Exception as e:
        names = []
        print("!! gate 导入失败，只按流水统计: " + repr(e))

    hits = collections.Counter(r["key"] for r in lint)
    total = sum(hits.values()) or 1
    print()
    print("===== 逐条体检（按命中数降序；对样本 note 逐条判「是不是真违规」）")
    for key, n in hits.most_common():
        flag = "" if key in names else "   [已不在 RULES 表 —— 已退役?]"
        print()
        print("-- " + key + ": " + str(n) + " 次（占 lint "
              + str(round(100.0 * n / total, 1)) + "%）" + flag)
        seen = collections.Counter()
        for r in lint:
            if r["key"] == key:
                seen[(r.get("note") or "").strip().replace(chr(10), " ")[:150]] += 1
        for note, c in seen.most_common(SAMPLES):
            print("     [" + str(c) + "] " + note)
        if n >= HIGH:
            print("     ^^ 高频：先怀疑规则/正则本身，再怀疑模型 —— 去 shell 跑正/反两种写法实测。")

    zero = [n for n in names if n not in hits]
    print()
    print("===== 本窗口零命中规则（" + str(len(zero)) + " 条）—— 提示词层面已收住，别急着删")
    for n in zero:
        print("  " + n)
    print()
    print("结论写进：报告「动作」节 + 规则卡卡头「闸门反向体检」节。")
    print("规则若判为过严/错误，改完必须配反向测试（范本 scripts/gate_matcher_selftest.py）。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
