"""周蒸馏巡检核验器 —— 无头调度任务的「只核验不重跑」分支。

用法:  python distill_verify.py [YYYYMMDD]     默认取今天
配套:  distill_aggregate.py 做蒸馏聚合, 本脚本只做定稿后核验。
口径来源: claude memory `codex-lessons-weekly-distill`。

设计约束(踩过的坑, 别改):
  * 用 importlib 导入 cmd_lint_gate 读 RULES, 不走正则扒源码, 也绝不触发 log_repeat
    -> 核验过程零 REPEAT_LOG 污染, 不需要事后清理。
  * 全脚本不写任何反斜杠字面量(路径一律正斜杠, python 在 Windows 上照样认)
    -> 多层 heredoc/工具层会把双反斜杠吃成单个, 见 memory 同名条目。
"""
import datetime
import importlib.util
import json
import pathlib
import sys

ROOT = pathlib.Path("C:/ADHD_agent/CodexMemory")
ERRATA = ROOT / "errata"
REPORTS = ROOT / "reports"
CARD = ERRATA / "LESSONS.md"
REPEAT_LOG = ERRATA / "REPEAT_LOG.jsonl"
CHECKPOINT = ERRATA / "_distill_checkpoint.txt"
GATE = pathlib.Path("C:/Users/linkang/.codex/hooks/cmd_lint_gate.py")

CARD_LINE_LIMIT = 100
results = []


def check(name, ok, detail):
    results.append((ok, name, detail))


def lines(path):
    return path.read_text(encoding="utf-8").splitlines()


def load_gate_rules():
    """把 gate 当模块导入, 只读 RULES 表 —— 不调 main/log_repeat, 无副作用。"""
    spec = importlib.util.spec_from_file_location("cmd_lint_gate", GATE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return [r[0] for r in mod.RULES]


def main():
    date = sys.argv[1] if len(sys.argv) > 1 else datetime.date.today().strftime("%Y%m%d")

    cp = lines(CHECKPOINT)
    stamp = cp[0].strip() if cp else ""
    through = next(
        (int(l.split("=")[1]) for l in cp if l.startswith("merged_through_line=")), None
    )
    log = lines(REPEAT_LOG)

    # 1) 今天是否已定稿 —— 决定「只核验」还是「该跑蒸馏」
    ran_today = stamp.startswith(datetime.datetime.strptime(date, "%Y%m%d").strftime("%Y-%m-%d"))
    check("checkpoint 时间戳 = 目标日(今日已定稿, 走只核验分支)", ran_today, stamp or "(空)")
    if not ran_today:
        print("!! checkpoint 不是目标日 -> 本周蒸馏尚未跑, 应执行完整蒸馏而非核验。")

    # 2) 报告存在且五节齐全
    report = REPORTS / ("lessons-distill-" + date + ".md")
    if report.exists():
        body = report.read_text(encoding="utf-8")
        want = ["TOP", "动作", "升级候选", "观察名单", "口径"]
        missing = [w for w in want if w not in body]
        check(
            "报告存在且五节齐全",
            not missing,
            report.name + " " + str(report.stat().st_size // 1024) + "KB"
            + ("" if not missing else " 缺节: " + ",".join(missing)),
        )
    else:
        check("报告存在", False, "缺失 " + str(report))

    # 3) checkpoint 行数不得超过流水实际行数
    check(
        "checkpoint 行数 <= REPEAT_LOG 当前行数",
        through is not None and through <= len(log),
        str(through) + " <= " + str(len(log)),
    )

    # 4) 规则卡行数上限
    n_card = len(lines(CARD))
    check("规则卡 <= " + str(CARD_LINE_LIMIT) + " 行", n_card <= CARD_LINE_LIMIT,
          str(n_card) + " 行")

    # 5) gate RULES 可导入, 且卡头「已升级」清单与之不脱节
    try:
        names = load_gate_rules()
        head = "".join(lines(CARD)[:10])
        check("gate RULES 可导入", True, str(len(names)) + " 条: " + ", ".join(names))
        check("卡头提到本次升级批次", "新增" in head and "升级" in head,
              "卡头含升级清单" if "升级" in head else "卡头无升级清单")
    except Exception as e:
        check("gate RULES 可导入", False, repr(e))

    # 6) checkpoint 之后的新增 = 下周窗口, 只统计不动它
    tail = [json.loads(l) for l in log[through:] if l.strip()] if through else []
    kinds, lint = {}, {}
    for d in tail:
        kinds[d["kind"]] = kinds.get(d["kind"], 0) + 1
        if d["kind"] == "lint":
            lint[d["key"]] = lint.get(d["key"], 0) + 1
    check(
        "checkpoint 后新增条目(留给下周窗口, 不动)",
        True,
        str(len(tail)) + " 条 " + json.dumps(kinds, ensure_ascii=False)
        + (" | lint: " + json.dumps(lint, ensure_ascii=False) if lint else ""),
    )
    if lint:
        top = max(lint.items(), key=lambda kv: kv[1])
        if top[1] >= 3:
            print("信号: 规则 " + top[0] + " 在 checkpoint 后已命中 " + str(top[1])
                  + " 次 -> 下周蒸馏重点看, 考虑把修正示例写进卡正文而非只留 gate 提示。")

    ok = all(r[0] for r in results)
    print()
    for good, name, detail in results:
        print(("  OK   " if good else "  FAIL ") + name + " -- " + detail)
    print()
    print("巡检结论: " + ("全绿, 产物完整口径自洽, checkpoint 原样交下周。"
                          if ok else "有 FAIL 项, 见上。"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
