# -*- coding: utf-8 -*-
"""2026-09-04 周蒸馏：把本周窗口计数合并进卡行的计数括号。只改括号，不动正文。"""
import sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
CARD = Path("C:/ADHD_agent/CodexMemory/errata/LESSONS.md")
t = CARD.read_text(encoding="utf-8")

PAIRS = [
    # (旧计数串, 新计数串, 说明)
    ("(×57；本周再犯 15)", "(×69；本周再犯 12)", "L11 errata README"),
    ("(×29；本周再犯 5)", "(×30；本周再犯 1)", "L12 memory 真源"),
    ("(×63；本周再犯 16，全卡第 4 高频)", "(×89；本周再犯 26，全卡第 2 高频)", "L13 路径先验证"),
    ("(×74；本周再犯 5)", "(×77；本周再犯 3)", "L19 退出码"),
    ("(×87；本周再犯 39，全卡第 2 高频；2026-08-28 新增硬拦截：表达式括号内嵌 git+分号)",
     "(×119；本周再犯 32，全卡第 3 高频，已硬拦截；lint 拦下 6 次均为真违规)", "L20 跨层引号"),
    ("(×3；本周再犯 2，已硬拦截)", "(×3；本周再犯 0，已硬拦截)", "L21 shell_command 解构"),
    ("(×22；本周再犯 10，已硬拦截)", "(×31；本周再犯 9，已硬拦截；本周 lint 0 次，靠提示已收住)", "L22 call_grfal"),
    ("(×48；本周再犯 26——其中 9 条实为 rg 通配符坑被 errata_add 误挂到本行，看 REPEAT_LOG note)",
     "(×67；本周再犯 19——错挂严重：本周 11 条 lesson 里仅 3 条真是编码坑，其余为 rg 通配符/PS 拆列/弯引号，看 REPEAT_LOG note)", "L23 编码"),
    ("(×33；本周再犯 17，已硬拦截，lint 拦下 5 次)",
     "(×53；本周再犯 20，已硬拦截，lint 拦下 12 次全为真违规——已复核本机确无 magick)", "L24 magick"),
    ("(×1；本周再犯 5，已硬拦截)", "(×6；本周再犯 0，已硬拦截且本周 lint 0 次——已收住)", "L26 exec tty"),
    ("(×30；本周再犯 11)", "(×35；本周再犯 5)", "L30 大仓禁全量扫描"),
    ("(×54；本周再犯 45，全卡第 3 高频，client.py 假接口已硬拦截)",
     "(×77；本周再犯 23，client.py 假接口已硬拦截——⚠️ 本行错挂最重：本周 12 条 lesson 里 11 条实为稀疏 worktree 坑，真属本行的只有 git 子命令参数迁移与 Unity eval typeof)", "L54 禁猜签名"),
    ("(×15；本周再犯 9)", "(×31；本周再犯 16，全卡第 4 高频)", "L55 GitLab token"),
    ("(×42；本周再犯 20)", "(×57；本周再犯 15)", "L78 长超时"),
    ("(×26；本周再犯 12，ConvertFrom-Csv 已硬拦截)",
     "(×32；本周再犯 6，ConvertFrom-Csv 已硬拦截，lint 拦下 4 次均为真违规)", "L79 X3 TSV"),
    ("(×14；本周再犯 8；2026-08-21 纠正文案)", "(×20；本周再犯 6)", "L80 ExportTable"),
    ("(×44；本周再犯 22)", "(×52；本周再犯 8)", "L82 Unity 窗口期"),
    ("(×34；本周再犯 21)", "(×46；本周再犯 12)", "L83 MCP eval"),
    ("(×18；本周再犯 11，已硬拦截)", "(×22；本周再犯 4，已硬拦截且本周 lint 0 次)", "L72 dev 直推"),
    ("(×9；本周再犯 2)", "(×10；本周再犯 1)", "L73 已 push 以远端为准"),
    ("(×1；本周再犯 6，已硬拦截)", "(×7；本周再犯 6，已硬拦截)", "Jenkins 匿名直触"),
    ("(×1；本周再犯 4)", "(×7；本周再犯 6)", "iGame 环境不猜"),
]

miss, amb = [], []
for old, new, tag in PAIRS:
    n = t.count(old)
    if n == 0:
        miss.append((tag, old)); continue
    if n > 1:
        amb.append((tag, old, n)); continue
    t = t.replace(old, new, 1)
    print("OK   %-24s %s -> %s" % (tag, old, new))

for tag, old in miss:
    print("MISS %-24s %s" % (tag, old))
for tag, old, n in amb:
    print("AMBIG(%d) %-20s %s" % (n, tag, old))

# Trino 行单独处理（计数串与 Jenkins 行重复，按行内特征定位）
lines = t.split(chr(10))
for i, l in enumerate(lines):
    if "Datain/Trino" in l and "(×1；本周再犯 6，已硬拦截)" in l:
        lines[i] = l.replace("(×1；本周再犯 6，已硬拦截)", "(×10；本周再犯 5，已硬拦截，lint 拦下 3 次均为真违规)")
        print("OK   Trino 行按行定位改写")
t = chr(10).join(lines)

CARD.write_text(t, encoding="utf-8")
print("\n卡当前行数：", len(t.splitlines()))
