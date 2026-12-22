"""无头巡检「同日二次进场」核验器 —— 蒸馏已定稿时跑这个, 不重跑蒸馏。

用法:  python headless_verify.py [YYYYMMDD]     默认取今天
定位:  distill_verify.py 核「产物/口径自洽」7 项; 本脚本再压三层
       (2026-09-04 16:35 手工做过一遍, 当场固化, 别再手敲):
         A. gate_matcher_selftest 的每一条 FAIL 必须落在「待批补丁范围」内
            -> 有待修缺陷时 selftest 是故意红的; 范围外出现 FAIL 才是真问题。
         B. 闸门文件与当日 .bak 做 md5 比对, 用盘上事实判定「待批未落地 / 已落地」
            -> 报告写「待批」就必须真的没动过; 一旦动过, selftest 必须全绿。
         C. 把 checkpoint 之后的新增条目连 note 打出来做归属判定,
            并标出「命中缺陷规则」的行 —— 那些是误拦/自责假账, 下周不许计入卡计数。

设计约束(同 distill_verify.py, 别改):
  * 不导入 gate 的 main/log_repeat, 全程零 REPEAT_LOG 污染。
  * 全脚本不写反斜杠字面量(路径一律正斜杠) —— 工具层会把双反斜杠吃成单个。
口径来源: claude memory `codex-lessons-weekly-distill`。
"""
import datetime
import hashlib
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path("C:/ADHD_agent/CodexMemory")
ERRATA = ROOT / "errata"
REPORTS = ROOT / "reports"
SCRIPTS = ROOT / "scripts"
REPEAT_LOG = ERRATA / "REPEAT_LOG.jsonl"
CHECKPOINT = ERRATA / "_distill_checkpoint.txt"
GATE = pathlib.Path("C:/Users/linkang/.codex/hooks/cmd_lint_gate.py")

results = []


def check(name, ok, detail):
    results.append((ok, name, detail))


def md5(path):
    return hashlib.md5(path.read_bytes()).hexdigest()


def run_py(script, args):
    """跑同目录脚本, 回 (exit_code, stdout+stderr)。"""
    proc = subprocess.run([sys.executable, str(script)] + args,
                          capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    return proc.returncode, (proc.stdout or "") + (proc.stderr or "")


def pending_scope(date):
    """从 PENDING_GATE_PATCH_<date>.md 里抽出「待批规则名」集合。

    规则名一律以反引号代码跨出现, 且必须同时是 RULES 里的名字才算 —— 避免把
    文件名/命令名也吃进来。
    """
    patch = SCRIPTS / ("PENDING_GATE_PATCH_" + date + ".md")
    if not patch.exists():
        return None, patch
    text = patch.read_text(encoding="utf-8")
    # 优先只认「证据表」里的行: | `rule-name` | 次数 | 结论 |
    #   -> 这些才是本周体检判定有缺陷的规则; 正文里顺带提到的规则名(如「那类已由
    #      xxx 覆盖」)不算待批, 否则范围会被撑大到失去把关意义。
    rows = set(re.findall("^[|] *`([a-z0-9-]{4,40})` *[|]", text, re.M))
    if rows:
        return rows, patch
    return set(re.findall("`([a-z0-9-]{4,40})`", text)), patch


def gate_rule_names():
    """只读源码里的规则名字符串, 不导入模块(导入交给 distill_verify 去做)。"""
    src = GATE.read_text(encoding="utf-8")
    return set(re.findall('"([a-z0-9-]{4,40})",', src))


def parse_selftest_fails(out):
    """回 [(规则名, 那行原文)], 认 '  FAIL  <name> 期望...' 这种行。"""
    fails = []
    for line in out.splitlines():
        s = line.strip()
        if s.startswith("FAIL"):
            parts = s.split()
            if len(parts) >= 2:
                fails.append((parts[1], s))
    return fails


def new_entries():
    """checkpoint 之后的新增条目 (行号, dict)。"""
    n = 0
    for line in CHECKPOINT.read_text(encoding="utf-8").splitlines():
        if line.startswith("merged_through_line="):
            n = int(line.split("=", 1)[1].strip())
            break
    rows = REPEAT_LOG.read_text(encoding="utf-8").splitlines()
    out = []
    for i, raw in enumerate(rows[n:], start=n + 1):
        try:
            out.append((i, json.loads(raw)))
        except ValueError:
            out.append((i, {"kind": "?", "key": "?", "note": raw[:120]}))
    return n, len(rows), out


def main():
    date = sys.argv[1] if len(sys.argv) > 1 else datetime.date.today().strftime("%Y%m%d")
    names = gate_rule_names()
    scope, patch = pending_scope(date)

    # --- 0) 先让 distill_verify 的 7 项过一遍 ---
    code, out = run_py(SCRIPTS / "distill_verify.py", [date])
    check("distill_verify 7 项", code == 0,
          "退出码 " + str(code) + ("" if code == 0 else " -- 见下方原文"))
    if code != 0:
        print(out)

    # --- A) selftest 的 FAIL 必须全在待批范围内 ---
    st_code, st_out = run_py(SCRIPTS / "gate_matcher_selftest.py", [])
    fails = parse_selftest_fails(st_out)
    if scope is None:
        check("selftest 无待批补丁 -> 必须全绿", st_code == 0,
              "无 " + patch.name + "; FAIL " + str(len(fails)) + " 条")
    else:
        scoped = sorted(set(scope) & names)
        stray = [f for f in fails if f[0] not in scope]
        check("selftest FAIL 全落在待批范围内", not stray,
              "FAIL " + str(len(fails)) + " 条, 待批规则 " + (", ".join(scoped) or "无")
              + ("" if not stray else " -- 范围外: " + ", ".join(f[0] for f in stray)))
        if fails and not stray:
            print("  ..  提示: selftest 故意红(待修缺陷), 红 != harness 坏")
        for f in stray:
            print("  !!  范围外 FAIL: " + f[1])

    # --- B) 闸门是否真的没落地 ---
    bak = GATE.parent / (GATE.name + ".bak-" + date)
    if not bak.exists():
        check("当日闸门备份存在", False, "缺 " + bak.name + " -- 改闸门前先 cp 备份")
    else:
        same = md5(GATE) == md5(bak)
        if same:
            check("闸门未落地(与「待批」口径一致)", True,
                  "gate == " + bak.name + " (" + md5(GATE)[:8] + "), 报告可写「待批」")
        else:
            check("闸门已落地 -> selftest 必须全绿", st_code == 0,
                  "gate != " + bak.name + "; selftest FAIL " + str(len(fails)) + " 条")

    # --- C) checkpoint 之后新增条目的归属判定 ---
    n, total, rows = new_entries()
    defective = set(scope or ()) & names
    tainted = [r for r in rows if r[1].get("kind") == "lint" and r[1].get("key") in defective]
    check("checkpoint 行数 <= 流水", n <= total, str(n) + " <= " + str(total))
    print()
    print("checkpoint 后新增 " + str(len(rows)) + " 条(第 " + str(n + 1) + "-" + str(total)
          + " 行, 归下周窗口; 缺陷规则命中不计卡):")
    for i, d in rows:
        flag = " [缺陷闸门误拦, 不计卡]" if (d.get("kind") == "lint" and d.get("key") in defective) else ""
        print("  " + str(i) + " " + str(d.get("kind")) + " | " + str(d.get("key"))[:60]
              + " | " + str(d.get("note"))[:100] + flag)
    if tainted:
        print("  !!  上述 " + str(len(tainted)) + " 条系待批缺陷规则产生的假账, "
              "还会诱发自责 errata -> 催人工放行 " + patch.name)

    print()
    bad = 0
    for ok, name, detail in results:
        print(("  OK   " if ok else "  BAD  ") + name + " -- " + detail)
        bad += 0 if ok else 1
    print()
    if bad:
        print("无头核验: " + str(bad) + " 项不过, 别收工。")
        return 1
    print("无头核验: 全绿(7 项 + 范围内红 + 闸门口径 + 新增归属), 真源未动, 可收工。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
