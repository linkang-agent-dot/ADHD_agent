# -*- coding: utf-8 -*-
"""
工作line.md 夜间回写助手（21:00 日报闭环专用）
========================================================
固化的是「每晚结构相同、内容不同」的那部分：头部更新组滚动 + 三/五节定位插入。
正文每天不一样，由调用方传进来；容易错的定位与滚动由本脚本用断言兜住。

为什么要有它（别再现写一次性补丁脚本）：
  · 头部更新组是 5 行，只滚前 4 行，第 5 行「再早更新」是长期钉住的老锚点，不参与滚动
    —— 2026-08-24 曾因把它当成四条组而撞停。
  · grep -n 给的是 1-indexed，python 索引要减 1 —— 同日因此撞 assert。
  · 三节插入会让五节行号 +1 —— 所以必须从尾部往前改。
  · 正文含反引号会被 shell 吃掉、含反斜杠路径会被当八进制转义
    —— 所以禁止走 python -c，一律调用本模块并把正文作为 str 传入。

用法（写一个当日的小脚本 import 它，或直接改 __main__ 里的三段正文）：

    from workline_rollup import rollup
    rollup(
        new_top="> 最后更新：2026-08-25 21:20（……）",
        sec3_line="- **08-25 增量（21:00 回写）**：……",
        sec5_row="| ~~08-25~~ | X3 | …… |",
        prev_date="2026-08-24",   # 当前「最后更新」那行的日期，用于断言
        sec3_anchor="- **08-24 增量（21:00 回写）**",
        sec5_anchor="| ~~08-24~~ | X3 |",
    )

任何一条断言不过就整体不落盘（先备份、后校验、再写），失败时原文件不受影响。
"""

import os
import re
import shutil

WORKLINE = r"C:\ADHD_agent\KB\工作计划\工作line.md"

# 头部更新组：只滚前 4 行，第 5 行「再早更新」原样不动
ROLL_PREFIXES = ["> 最后更新：", "> 上次更新：", "> 前次更新：", "> 更早更新："]
PINNED_PREFIX = "> 再早更新："


def _find_line(lines, pred, what):
    for i, ln in enumerate(lines):
        if pred(ln):
            return i
    raise AssertionError("定位不到 %s —— 文件结构可能变了，先人工看一眼再跑" % what)


def scan_control_chars(text):
    """扫 0x7f–0xa0 区间字符：八进制转义/编码事故的痕迹，回写后必扫。"""
    return [(i, hex(ord(c))) for i, c in enumerate(text) if 0x7F <= ord(c) <= 0xA0]


def rollup(new_top, sec3_line, sec5_row, prev_date,
           sec3_anchor, sec5_anchor, path=WORKLINE, backup=True):
    """回写工作line：头部滚动 + 三节增量插入 + 五节 deadline 行插入。

    new_top     : 新的「> 最后更新：…」整行
    sec3_line   : 第三节新增的「- **MM-DD 增量（21:00 回写）**：…」整行
    sec5_row    : 第五节新增的「| ~~MM-DD~~ | X3 | … |」整行
    prev_date   : 当前最后更新行应含的日期（如 "2026-08-24"），断言用
    sec3_anchor : 第三节里上一条增量行的行首特征，新行插在它之后
    sec5_anchor : 第五节里上一条 deadline 行的行首特征，新行插在它之后
    """
    raw = open(path, encoding="utf-8").read()
    lines = raw.split("\n")

    # --- 定位（全部先算好，任何一条不过就不落盘）---
    idx = []
    for p in ROLL_PREFIXES:
        idx.append(_find_line(lines, lambda ln, p=p: ln.startswith(p), "头部 " + p))
    assert idx == list(range(idx[0], idx[0] + 4)), "头部更新组不连续，人工看一眼"
    assert lines[idx[0] + 4].startswith(PINNED_PREFIX), \
        "第 5 行不是『再早更新』锚点，结构变了；它不参与滚动，别丢"
    assert prev_date in lines[idx[0]], \
        "当前最后更新行不是 %s（实为 %s）——可能今天已回写过，别重复滚" % (
            prev_date, lines[idx[0]][:30])

    i3 = _find_line(lines, lambda ln: ln.startswith(sec3_anchor), "第三节锚点")
    i5 = _find_line(lines, lambda ln: ln.startswith(sec5_anchor), "第五节锚点")
    assert i5 > i3, "五节锚点应在三节锚点之后，定位串了"

    for name, body in (("sec3_line", sec3_line), ("sec5_row", sec5_row), ("new_top", new_top)):
        bad = scan_control_chars(body)
        assert not bad, "%s 含 0x7f-0xa0 区间字符 %s —— 八进制转义事故，检查正文来源" % (name, bad[:3])

    if backup:
        shutil.copyfile(path, path + ".bak")

    # --- 从尾部往前改，保行号稳定 ---
    lines.insert(i5 + 1, sec5_row)
    lines.insert(i3 + 1, sec3_line)

    t = idx[0]
    old = lines[t:t + 3]                      # 最后 / 上次 / 前次（更早那条被挤掉）
    lines[t] = new_top
    for k, ln in enumerate(old):
        lines[t + 1 + k] = ln.replace(ROLL_PREFIXES[k], ROLL_PREFIXES[k + 1], 1)

    out = "\n".join(lines)
    bad = scan_control_chars(out)
    assert not bad, "回写后全文扫出脏字符 %s，已中止（原文件未动，.bak 可对照）" % bad[:3]

    open(path, "w", encoding="utf-8").write(out)
    return {"sec3_at": i3 + 1, "sec5_at": i5 + 2, "top_at": t, "lines": len(lines)}


DELTA_MARK = "21:00 后增量"


def append_delta(date_mmdd, delta3, delta5, path=WORKLINE, backup=True, mark=DELTA_MARK):
    """把「21:00 之后才发生」的增量追加到当晚已写入的三/五节两行末尾。

    为什么要单独一个函数（2026-09-07 实证）：
      rollup() 的 prev_date 断言正是防同日重复滚，所以当晚已回写过之后，
      再拿新增量调 rollup() 必然整体不落盘。而「收工前重扫一次会话尾部」
      经常真能捞到增量（09-07 捞到两条），需要的是追加而不是重新滚动。

    date_mmdd : 当日的 MM-DD（如 "09-07"），用于定位当晚写入的那两行
    delta3    : 追加到第三节增量行末尾的正文（自带「**【21:00 后增量】**…」字样）
    delta5    : 追加到第五节 deadline 行的正文；本函数负责剥掉旧的尾部 "|"，
                所以 delta5 正文必须自带结尾的 " |" —— 忘了表格会散架。

    幂等：两行任一已含 mark 就断言失败，防同晚重复追加。
    """
    s3_anchor = "- **%s 增量（21:00 回写）**" % date_mmdd
    s5_anchor = "| ~~%s~~ | X3 |" % date_mmdd

    raw = open(path, encoding="utf-8").read()
    lines = raw.split("\n")

    def _uniq(prefix, what):
        hits = [i for i, ln in enumerate(lines) if ln.startswith(prefix)]
        assert len(hits) == 1, "%s 命中 %d 行（期望 1），人工看一眼再跑" % (what, len(hits))
        return hits[0]

    i3 = _uniq(s3_anchor, "第三节 %s 增量行" % date_mmdd)
    i5 = _uniq(s5_anchor, "第五节 %s deadline 行" % date_mmdd)
    assert mark not in lines[i3], "第三节该行已含「%s」，别重复追加" % mark
    assert mark not in lines[i5], "第五节该行已含「%s」，别重复追加" % mark
    assert lines[i5].rstrip().endswith("|"), "第五节行不以 | 结尾，表格结构异常"

    for name, body in (("delta3", delta3), ("delta5", delta5)):
        bad = scan_control_chars(body)
        assert not bad, "%s 含 0x7f-0xa0 区间字符 %s —— 八进制转义事故" % (name, bad[:3])

    if backup:
        shutil.copyfile(path, path + ".bak_delta")

    lines[i3] = lines[i3] + delta3
    lines[i5] = lines[i5].rstrip()[:-1].rstrip() + delta5   # 剥尾 | → 追加（正文自带补回）

    out = "\n".join(lines)
    bad = scan_control_chars(out)
    assert not bad, "追加后全文扫出脏字符 %s，已中止（原文件未动）" % bad[:3]

    open(path, "w", encoding="utf-8").write(out)
    return {"sec3_at": i3, "sec5_at": i5}


def insert_future_rows(after_prefix, rows, path=WORKLINE, backup=True):
    """在第五节某条已有行（按行首唯一命中）之后插入若干未来节点行。

    为什么要有它（2026-10-13 实证）：rollup() 只能在一个锚点后插行；当第五节
    已有今天的计划行和几条未来行时，划线结果行要跟在今天的计划行后面，而更远的
    未来行得排在最后一条已有未来行（如 10-16）之后——这是第二个锚点，需单独插。

    after_prefix : 锚点行的行首特征，如 "| 10-16 | X3 |"，必须唯一命中
    rows         : 要插入的整行列表，每行形如 "| 10-18 | X3 | …… |"
    幂等：任一新行的「| MM-DD | X3」前缀已存在就断言失败。
    """
    lines = open(path, encoding="utf-8").read().split("\n")
    hits = [i for i, ln in enumerate(lines) if ln.startswith(after_prefix)]
    assert len(hits) == 1, "锚点 %s 命中 %d 行（期望 1）" % (after_prefix, len(hits))
    for row in rows:
        assert row.startswith("| ") and row.rstrip().endswith("|"), "不是表格行：%s" % row[:30]
        key = "|".join(row.split("|")[:3])          # "| 10-18 | X3 "
        assert not any(ln.startswith(key) for ln in lines), "已存在：%s" % key
    bad = scan_control_chars("\n".join(rows))
    assert not bad, "rows 含 0x7f-0xa0 区间字符 %s" % bad[:3]

    if backup:
        shutil.copyfile(path, path + ".bak_future")
    for k, row in enumerate(rows):
        lines.insert(hits[0] + 1 + k, row)
    out = "\n".join(lines)
    assert not scan_control_chars(out), "插入后全文扫出脏字符，已中止"
    open(path, "w", encoding="utf-8").write(out)
    return {"after": hits[0], "inserted": len(rows)}


if __name__ == "__main__":
    print(__doc__)
