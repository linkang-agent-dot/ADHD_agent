#!/usr/bin/env python3
"""闸门反向测试 harness：给 cmd_lint_gate.py 的每条规则配正/反向断言。

为什么要它（LESSONS 血债）：
  - 2026-08-28 放宽 rg-wildcard-path 的相对路径分支，上线 20 分钟就误拦合法正则；
  - 2026-09-04 查出 ps-foreach-pipe 咬错花括号、一周误拦 30 次合法代码，
    rg-glob-after-path 规则本身就是错的、误拦 99 次。
=> **改任何闸门正则（收紧/放宽/新增）都必须先在这里加断言，跑绿再上。**

用法：
  python gate_matcher_selftest.py            # 测线上 RULES
  python gate_matcher_selftest.py --pending  # 连带测「待装补丁」里的候选匹配器

零污染：importlib 只读 RULES，直接对 pattern.search() 断言，不经过 log_repeat，
不产生 lint 行，因此不用事后清 REPEAT_LOG（替代早期的冒烟测试+清理做法）。

维护：CASES 里每条 = (规则名, 样本, 应否命中, 说明)。样本里的反斜杠一律用 B 拼，
别写字面反斜杠 —— 工具层会把双反斜杠吃成单个（连带引号的 heredoc 也吃）。
"""
import importlib.util
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
B = chr(92)
GATE = Path("C:/Users/linkang/.codex/hooks/cmd_lint_gate.py")

# (规则名, 样本, 应否命中, 说明)
CASES = [
    # ---- ps-foreach-pipe：只有 foreach 体的真闭合右花括号后紧跟单个竖线才违规
    ("ps-foreach-pipe", "foreach($x in $a){ $x * 2 } | Sort-Object", True,
     "经典真违规：体闭合后直接接管道"),
    ("ps-foreach-pipe", "foreach($r in $rows){ [pscustomobject]@{id=$r[0]} } | Export-Csv out.csv",
     True, "真违规且旧正则漏拦（体内有哈希表花括号）"),
    ("ps-foreach-pipe",
     "foreach($t in $d){ $x=@($t.Rows | Group-Object { $_[0] } | Where-Object {$_.Count -gt 1}) }",
     False, "合法：管道全在体内，嵌套脚本块花括号不算体闭合"),
    ("ps-foreach-pipe",
     "foreach($root in $roots){Get-ChildItem $root -File | Where-Object {$_.Name -match 'a|b'} | Select Name}",
     False, "合法：体内管道 + 嵌套 Where-Object"),
    ("ps-foreach-pipe",
     "foreach($f in $files){$j=Get-Content $f -Raw|ConvertFrom-Json; [pscustomobject]@{a=$j.x} | Format-Table}",
     False, "合法：体内哈希表后接管道"),
    ("ps-foreach-pipe", "$rows=@(foreach($x in $a){ $x }); $rows | Format-Table", False,
     "合法：卡上推荐写法（先收集再管道）"),
    ("ps-foreach-pipe", 'foreach($x in $a){ $x } || Write-Host "fail"', False,
     "合法：|| 是 pwsh7 管道链操作符，不是管道"),

    # ---- rg-wildcard-path：路径里带通配符才违规（实测 os error 123）
    ("rg-wildcard-path", "rg -n 'pat' C:" + B + "dir" + B + "*.md", True,
     "真违规：通配符拼进绝对路径"),
    ("rg-wildcard-path", "rg -n -F '2093' C:" + B + "x3" + B + "tsv" + B + "ActvMarble*", True,
     "真违规：路径尾部通配符"),
    ("rg-wildcard-path", "rg -n '^" + B + "s*public' C:" + B + "x3" + B + "src", False,
     "合法：星号在正则里不在路径里（2026-08-28 误拦过）"),
    ("rg-wildcard-path", "rg --files -g '*.md' C:" + B + "ADHD_agent" + B + "CodexMemory", False,
     "合法：卡上推荐写法"),
    ("rg-wildcard-path", "rg --files C:" + B + "ADHD_agent" + B + "CodexMemory -g '*.md'", False,
     "合法：-g 放路径之后同样正常（2026-09-04 实测；rg-glob-after-path 已判定为错规则）"),

    # ---- magick-not-installed：本机确无 ImageMagick
    ("magick-not-installed", "magick identify -format '%wx%h' a.png", True, "真违规"),
    ("magick-not-installed", "Get-Command magick -ErrorAction SilentlyContinue", False,
     "合法：探测存在性本身不该被拦"),

    # ---- ps-inline-git-in-expr：PS 表达式括号内嵌 git+分号必报 Missing closing parenthesis
    ("ps-inline-git-in-expr", "(git -C $repo show-ref --verify --quiet 'refs/heads/x'; $?)", True,
     "真违规"),
    ("ps-inline-git-in-expr", "$r = git -C $repo show-ref --verify --quiet 'refs/heads/x'", False,
     "合法：不在表达式括号里"),

    # ---- ps-convertfrom-csv-x3tsv
    ("ps-convertfrom-csv-x3tsv", "$rows = Get-Content Item__Item.tsv | ConvertFrom-Csv", True,
     "真违规：X3 表头多行"),
    ("ps-convertfrom-csv-x3tsv", "$rows = Get-Content plain.csv | ConvertFrom-Csv", False,
     "合法：普通 csv"),
]


def load_rules():
    spec = importlib.util.spec_from_file_location("cmd_lint_gate", GATE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return {r[0]: r[1] for r in mod.RULES}, mod


def run(rules):
    fail = 0
    skipped = 0
    for name, sample, want, why in CASES:
        matcher = rules.get(name)
        if matcher is None:
            print("  SKIP  " + name + " （不在 RULES 表，可能已退役）-- " + why)
            skipped += 1
            continue
        got = bool(matcher.search(sample))
        ok = got == want
        fail += 0 if ok else 1
        print(("  OK    " if ok else "  FAIL  ") + name
              + " 期望" + ("拦" if want else "放") + "/实际" + ("拦" if got else "放")
              + " -- " + why)
        if not ok:
            print("         样本: " + sample[:110])
    return fail, skipped


def main():
    rules, mod = load_rules()
    print("gate: " + str(GATE))
    print("RULES: " + str(len(rules)) + " 条 -- " + ", ".join(rules))
    print()
    fail, skipped = run(rules)
    print()
    print("断言 " + str(len(CASES)) + " 条：失败 " + str(fail) + "，跳过 " + str(skipped))
    if fail:
        print("!! 有 FAIL —— 别上线，先修正则并回到本文件补断言。")
    else:
        print("全绿。改任何闸门正则前后都要跑这个。")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
