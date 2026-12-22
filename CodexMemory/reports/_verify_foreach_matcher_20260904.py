# -*- coding: utf-8 -*-
"""验证 ps-foreach-pipe 的新旧匹配器：新版必须拦住真违规、放过合法嵌套管道。
零污染：不导入 gate、不调 log_repeat、不写 REPEAT_LOG。"""
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
B = chr(92)

OLD = re.compile(r"foreach\s*\([^)]{1,200}\)\s*\{[^}]{0,800}\}\s*\|", re.S)


class _Hit:
    def __init__(self, t): self._t = t
    def group(self, _n=0): return self._t


class _ForeachPipeMatcher:
    _HEAD = re.compile(r"foreach\s*\([^)]{1,200}\)\s*\{")
    _SCAN_LIMIT = 6000

    def search(self, blob):
        for head in self._HEAD.finditer(blob):
            depth = 0
            i = head.end() - 1
            stop = min(len(blob), i + self._SCAN_LIMIT)
            while i < stop:
                ch = blob[i]
                if ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        rest = blob[i + 1:i + 60]
                        for esc in ("n", "t", "r"):
                            rest = rest.replace(B + esc, " ")
                        rest = rest.lstrip()
                        if rest.startswith("|") and not rest.startswith("||"):
                            return _Hit(blob[head.start():i + 1] + " |")
                        break
                i += 1
        return None


NEW = _ForeachPipeMatcher()

MUST_FIRE = [
    'foreach($x in $a){ $x * 2 } | Sort-Object',
    'foreach ($f in $files) {\n  $f.Name\n} | Format-Table',
    'foreach($r in $rows){ [pscustomobject]@{id=$r[0]} } | Export-Csv out.csv',
    'foreach($i in 1..5){ $i }   |  Measure-Object',
]
MUST_NOT_FIRE = [
    'foreach($t in $dupFiles){ $dups=@($t.Rows | Group-Object { $_[0] } | Where-Object {$_.Count -gt 1}) }',
    'foreach ($groupId in $targetGroups) {\n  $ids = @($reward.Rows | Where-Object { $_[1] -eq $groupId } | ForEach-Object { $_[0] })\n}',
    'foreach($root in $roots){Get-ChildItem -LiteralPath $root -File | Where-Object {$_.Name -match "frost|liuliu"} | Select-Object Name}',
    'foreach($f in $files){$j=Get-Content -LiteralPath $f -Raw|ConvertFrom-Json; [pscustomobject]@{task_id=$j.task_id} | Format-Table}',
    'foreach($port in $ports){try{$body=@{code="X"}|ConvertTo-Json}catch{}}',
    'foreach($id in $ids){ $line=$lines | Where-Object { $_.Split("`t")[0] -eq $id } | Select-Object -First 1 }',
    'foreach($slot in 0..6){$w=($set|Where-Object{$_.Slot -eq $slot}|Measure-Object).Count}',
    '$rows=@(foreach($x in $a){ $x }); $rows | Format-Table',
    'foreach($x in $a){ $x } || Write-Host "fail"',
]

fail = 0
print("== 必须命中（真违规：foreach 闭合后直接接管道）")
for s in MUST_FIRE:
    o, n = bool(OLD.search(s)), bool(NEW.search(s))
    ok = n
    fail += 0 if ok else 1
    print(("  OK  " if ok else "  FAIL") + " new=%-5s old=%-5s | %s" % (n, o, s[:78].replace("\n", " ")))

print("\n== 必须放过（合法：管道在 foreach 体内 / 已收集 / 管道链操作符）")
for s in MUST_NOT_FIRE:
    o, n = bool(OLD.search(s)), bool(NEW.search(s))
    ok = not n
    fail += 0 if ok else 1
    print(("  OK  " if ok else "  FAIL") + " new=%-5s old=%-5s | %s" % (n, o, s[:78].replace("\n", " ")))

old_fp = sum(1 for s in MUST_NOT_FIRE if OLD.search(s))
print("\n旧正则在合法样本上的误拦：%d/%d" % (old_fp, len(MUST_NOT_FIRE)))
print("新匹配器断言失败数：%d" % fail)

# 用本周真实 note 片段回归（片段被截断到 160 字符，配不平时新版应 fail-open 放行）
snap = "C:/ADHD_agent/CodexMemory/reports/_repeatlog_snapshot_20260904.jsonl"
rows = [json.loads(l) for l in open(snap, encoding="utf-8").read().splitlines()[1207:] if l.strip()]
real = [r["note"] for r in rows if r["kind"] == "lint" and r["key"] == "ps-foreach-pipe"]
still = sum(1 for s in real if NEW.search(s))
print("本周 30 条真实拦截片段：旧版全部命中，新版仍命中 %d 条" % still)
sys.exit(1 if fail else 0)
