# -*- coding: utf-8 -*-
"""
workline_read.py —— 早 10:00「今日工作安排」的**读取侧**固化工具
（写入侧＝ workline_rollup.py，属 21:00 触点；本文件只读，不写任何文件）

为什么要有它：每天早上都在按 memory 里的散文重打同一串 grep/sed/awk/fold/date，
且这串命令里埋了 6 个已踩过的坑（见下）。结构性的坑固化一次就够。

用法：
    python workline_read.py                # 按今天跑
    python workline_read.py 2026-09-08     # 指定日期（补跑/回溯）
    python workline_read.py --scan-only    # 只跑全月日期扫描

输出分五块，直接照着写安排即可：
    [0] 星期复核    [1] 节标题行号    [2] 第五节 DDL 表
    [3] 昨天那一行全文（fold，不丢字符）    [4] 昨日日报「timeline 完成情况」节
    [5] 全月日期扫描（含误匹配预筛）

已固化的坑（改本文件前先读，别退化回去）：
  1. 工作line.md 单行极长，Read/sed+limit 都会撞 25k token 上限 → 一律按行切 + 截宽输出
  2. 第五节整行别只 cut -c1-500：要用的 ❌/⏰ 在**行尾** → 昨天那一行单独 fold 全文
  3. 第三节（各项目 timeline 长条目）安排里用不到 → 不整节输出，但日期扫描命中它时要留
  4. 日期扫描别用 alternation 一次跑（长单行回溯 120s+ 超时）→ 逐日期分开跑
  5. 正则量词必须 {0,80} 不能写定长 {80}：目标靠近行首/行尾时定长会**静默返回空**
  6. 「周X」标注是人手写的噪声，甘特图以**日期**为锚 → 星期一律用 date 复核
"""
import os
import re
import subprocess
import sys
from datetime import date, datetime, timedelta

KB = r"C:\ADHD_agent\KB\工作计划"
WORKLINE = os.path.join(KB, "工作line.md")
REPORT_DIR = os.path.join(KB, "每日日报")

WEEK_CN = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]

# 坑 5 的另一半：这些是工作line 里几乎必假命中的正文模式，扫描时预先标注为疑似误匹配
FALSE_HIT_HINTS = [
    ("月规划", "月份区间，如「9-12月节日规划表」"),
    ("LV", "等级占位，如 LV99/555"),
    ("$", "价格，如 $19.99/$9.99"),
    ("~", "日期区间编号，如「07-09/10」"),
]


def _lines(path):
    with open(path, encoding="utf-8") as f:
        return f.read().splitlines()


def weekday_cn(d):
    return WEEK_CN[d.weekday()]


def block0_weekdays(today, extra=()):
    """坑 6：今天/开工日/上线日的星期一律复核，别信文档里写的「周X」"""
    print("=" * 60)
    print("[0] 星期复核（甘特图以日期为锚，文档里的「周X」不可信）")
    print("=" * 60)
    days = [today + timedelta(days=i) for i in range(-1, 8)]
    for d in days:
        tag = ""
        if d == today:
            tag = "  <-- 今天"
        elif d.weekday() >= 5:
            tag = "  <-- 周末（近 6 个周末人工窗口均为 0）"
        print("  %s  %s%s" % (d.isoformat(), weekday_cn(d), tag))
    for s in extra:
        try:
            d = datetime.strptime(s, "%Y-%m-%d").date()
        except ValueError:
            continue
        print("  %s  %s   （里程碑，距今 %d 天）" % (
            d.isoformat(), weekday_cn(d), (d - today).days))
    print()


def block1_sections(lines):
    print("=" * 60)
    print("[1] 节标题行号")
    print("=" * 60)
    idx = {}
    for i, ln in enumerate(lines, 1):
        if ln.startswith("## "):
            print("  %5d  %s" % (i, ln.strip()))
            idx[ln.strip()] = i
    print()
    return idx


def block2_section5(lines, idx):
    """坑 1+2：整节按 500 宽截断拿全局；细节靠 block3"""
    start = None
    for title, ln in idx.items():
        if title.startswith("## 五"):
            start = ln
    print("=" * 60)
    print("[2] 第五节 DDL 速查（截宽 500，只拿全局；昨天那行看 [3]）")
    print("=" * 60)
    if start is None:
        print("  !! 未找到第五节，工作line 结构可能变了，人工确认")
        print()
        return
    for ln in lines[start - 1:]:
        print("  " + ln[:500])
    print()


def block3_yesterday_row(lines, yday):
    """坑 2：❌/⏰ 固定在行尾，必须 fold 全文，不能 cut"""
    mmdd = yday.strftime("%m-%d")
    print("=" * 60)
    print("[3] 昨天（%s %s）那一行全文 —— ❌未动/⏰硬节点 在行尾" % (mmdd, weekday_cn(yday)))
    print("=" * 60)
    hit = False
    for ln in lines:
        if ln.startswith("| ~~%s~~" % mmdd) or ln.startswith("| %s" % mmdd):
            hit = True
            for i in range(0, len(ln), 200):
                print("  " + ln[i:i + 200])
    if not hit:
        print("  !! 未找到 %s 行（可能昨晚 21:00 未回写）→ 走 memory 里的 fallback 口径：" % mmdd)
        print("     用目录里最新一份日报的 timeline 节推导，昨日计划项一律按「未确认完成」进 P1")
    print()


def block4_yesterday_report(yday):
    path = os.path.join(REPORT_DIR, "%s.txt" % yday.isoformat())
    print("=" * 60)
    print("[4] 昨日日报「timeline 完成情况」节 + 21:00 后增量")
    print("=" * 60)
    if not os.path.exists(path):
        latest = None
        if os.path.isdir(REPORT_DIR):
            cands = sorted(x for x in os.listdir(REPORT_DIR)
                           if re.match(r"^\d{4}-\d{2}-\d{2}\.txt$", x))
            latest = cands[-1] if cands else None
        print("  !! 昨日日报缺档（%s 不存在）" % os.path.basename(path))
        print("  !! fallback：改用最新一份 %s，并在安排开头写一段数据源说明" % latest)
        print()
        return
    rows = _lines(path)
    start = None
    for i, ln in enumerate(rows):
        if "timeline 完成情况" in ln:
            start = i
            break
    if start is None:
        print("  !! 日报里没有 timeline 节，人工确认")
        print()
        return
    for ln in rows[start:]:
        print("  " + ln[:600])
    print("  ---")
    print("  ⚠️ 记得看本节里的「21:00 后增量」——它不在第五节 DDL 表里，")
    print("     但经常藏着当天的新 P0（如 qa 死功能、名单追加）")
    print()


def block5_scan(lines, today, span=24):
    """坑 4：逐日期分开跑；坑 5：量词写 {0,n} 不写定长"""
    text = "\n".join(lines)
    print("=" * 60)
    print("[5] 全月日期扫描（逐日期跑，含误匹配预筛）")
    print("=" * 60)
    real, empty = [], []
    for i in range(0, span):
        d = today + timedelta(days=i)
        mmdd = d.strftime("%m-%d")
        pat = re.compile(r".{0,80}" + re.escape(mmdd) + r".{0,140}")
        hits = pat.findall(text)
        if not hits:
            empty.append(mmdd)
            continue
        real.append(mmdd)
        print("  === %s %s （%d 命中）" % (mmdd, weekday_cn(d), len(hits)))
        for h in hits[:5]:
            sus = [why for kw, why in FALSE_HIT_HINTS if kw in h]
            mark = "  [疑似误匹配: %s]" % sus[0] if sus else ""
            print("      " + h.replace("\n", " ")[:200] + mark)
    print()
    print("  有命中：%s" % ", ".join(real))
    print("  零命中：%s  ⇒ 这些日子无隐藏硬节点" % ", ".join(empty))
    print()


def main(argv):
    # Windows 控制台默认 GBK，✅/❌/⏰ 这些字符会直接 UnicodeEncodeError（首跑即撞）
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass
    scan_only = "--scan-only" in argv
    args = [a for a in argv if not a.startswith("--")]
    today = datetime.strptime(args[0], "%Y-%m-%d").date() if args else date.today()
    yday = today - timedelta(days=1)

    if not os.path.exists(WORKLINE):
        print("!! 找不到 %s" % WORKLINE)
        return 1
    lines = _lines(WORKLINE)

    print("\n>>> 今日工作安排 · 读取侧数据包 · %s（%s）\n" % (today.isoformat(), weekday_cn(today)))
    if scan_only:
        block5_scan(lines, today)
        return 0
    block0_weekdays(today)
    idx = block1_sections(lines)
    block2_section5(lines, idx)
    block3_yesterday_row(lines, yday)
    block4_yesterday_report(yday)
    block5_scan(lines, today)
    print(">>> 数据齐了。接下来按「档位判定表」定今天是哪一档再写安排：")
    print("    C:\\ADHD_agent\\KB\\方法论\\每日安排_档位判定表.md")
    print(">>> 写完 {日期}.txt 后用 cp 覆盖 _latest.txt（Write 工具会被拒），即收工。\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
