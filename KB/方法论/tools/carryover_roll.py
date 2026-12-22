# -*- coding: utf-8 -*-
"""早 10:00 今日工作安排的「⚠️ 挂账接续项」滚动工具：从前一天安排截出挂账区，「第 N 天 / 第 N 个工作日 / 连续 N 个工作日 / 已逾期 N 天」统一 +1，再按条号摘牌 / 整条替换 / 追加新条，输出成可直接拼进当天安排的一段。用法：python carryover_roll.py <前一份安排日期> <spec.json> <输出.txt> [今天日期]（中间缺安排文件时带上今天日期，日历/工作日增量自动按区间算，2026-10-26 补）

为什么要有它（2026-10-23）：挂账区已有 90+ 条、约 25KB，手抄会漏条、天数 +1 会漏改，
而且 Bash heredoc 塞长中文会撞引号坑（判定表恒定规则 8）。整段机械滚动交给本脚本，
agent 只需写「哪几条摘、哪几条改、新增什么」。

spec.json 字段（都可省略）：
  drop     : ["79", "91"]                    摘牌条号
  replace  : {"14": "14. 🔴 **...**"}         整条替换（替换文本自己写好天数，不再 +1）
  add      : ["102. 🆕 **...**"]              追加在「真正在恶化」那行之前
  header   : "（天数按日历 +1。本次摘牌 ...）"  替换区首的说明行
  trailer  : "（**真正在恶化的六条**：...）"    替换区尾的总结行
输出含挂账区上下两条 ═ 分隔线中的上一条与标题，不含「② 今天可做清单」。
其余节（一句话 / DDL / 清单 / 拍板 / 闸门 / 判据）每天内容不同，用 Write 写成文件后与本输出按序拼接即可。
"""
import json
import re
import sys
from datetime import date, timedelta

sys.stdout.reconfigure(encoding="utf-8")
BASE = "C:/ADHD_agent/KB/工作计划/每日安排/"


CAL = 1  # 日历天数增量（前一份安排到今天隔几天；10-26 补：中间缺安排文件时要 +2 以上）
WD = 1   # 工作日增量（区间内周一~周五的天数；2026-10-24 补周末不加）


def inc(s):
    wd = WD
    s = re.sub(r"第 (\d+) 天", lambda m: f"第 {int(m.group(1)) + CAL} 天", s)
    s = re.sub(r"第 (\d+) 个工作日", lambda m: f"第 {int(m.group(1)) + wd} 个工作日", s)
    s = re.sub(r"连续 (\d+) 个工作日", lambda m: f"连续 {int(m.group(1)) + wd} 个工作日", s)
    s = re.sub(r"已逾期 (\d+) 天", lambda m: f"已逾期 {int(m.group(1)) + CAL} 天", s)
    return s


def roll(prev_date, spec, today=None):
    global CAL, WD
    p = date.fromisoformat(prev_date)
    t = date.fromisoformat(today) if today else p + timedelta(days=1)
    CAL = (t - p).days
    WD = sum(1 for k in range(1, CAL + 1) if (p + timedelta(days=k)).weekday() < 5)
    lines = open(BASE + f"{prev_date}.txt", encoding="utf-8").read().split("\n")
    start = next(i for i, l in enumerate(lines) if l.startswith("⚠️ 挂账接续项"))
    end = next(i for i, l in enumerate(lines) if l.startswith("② 今天可做清单"))
    drop = set(spec.get("drop", []))
    rep = spec.get("replace", {})
    out = []
    out_has_header = [False]  # 11-01：区首说明行措辞每天不同，只按「区内第一条（…）行」匹配
    for l in lines[start - 1:end - 1]:
        m = re.match(r"^(\d+)\. ", l)
        if m:
            n = m.group(1)
            if n in drop:
                continue
            out.append(rep[n] if n in rep else inc(l))
        elif l.startswith("（") and not l.startswith("（**真正在恶化") and "header" in spec and not out_has_header[0]:
            out_has_header[0] = True
            out.append(spec["header"])
            continue
        elif False:
            out.append(spec["header"])
        elif l.startswith("（**真正在恶化"):
            out.extend(spec.get("add", []))
            out.append("")
            out.append(spec.get("trailer", inc(l)))
        else:
            out.append(l)
    return "\n".join(out).rstrip("\n") + "\n\n"


if __name__ == "__main__":
    prev, spec_path, out_path = sys.argv[1:4]
    today = sys.argv[4] if len(sys.argv) > 4 else None  # 可选：今天日期；前一份安排不是昨天时必填
    spec = json.load(open(spec_path, encoding="utf-8"))
    text = roll(prev, spec, today)
    open(out_path, "w", encoding="utf-8").write(text)
    print(f"写出 {out_path}，{len(text)} 字符，条目 {len(re.findall(r'(?m)^\d+\. ', text))} 条")
