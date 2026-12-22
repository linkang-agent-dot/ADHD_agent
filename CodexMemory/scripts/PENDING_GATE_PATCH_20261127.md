# 待批闸门补丁 — 原定 2026-09-04，**至 2026-11-27 仍未落地（已逾期 84 天）**

> 🚨 **2026-11-27 周蒸馏复核（第 12 次）**：闸门 `~\.codex\hooks\cmd_lint_gate.py` 的 md5 仍为
> `90c1f1d0d49d279b7d7cfb33967ff19e`，与 .bak-0904 / 0918 / 0925 / 1002 / 1009 / 1016 / 1023 / 1030 / 1106 / 1113 / 1120 / 1127 十三份完全一致，十二周零改动。
>
> **本周新增成本**：11-27 窗口（REPEAT_LOG 第 3455-3925 行，471 条）68 次 lint 里 **55 次是误拦**：
> `rg-glob-after-path` 47 次（47/47 条 note 脚本逐条核过，路径段无通配符）；
> `ps-foreach-pipe` 8 次（8/8 管道在 foreach 体内的 if 体、Where-Object 或 @{...} 之后，合法）。
> 真违规 13 次：`rg-wildcard-path` 13（` Shop*`、` PayServer*`、` Module\*`、` runtime\*.py` 等）。本周零自责条目。
> **十二周累计误拦 513 次**（129 + 70 + 40 + 3 + 10 + 7 + 1 + 48 + 64 + 35 + 51 + 55）。
>
> 规则内容与修法**未变**，下文照旧有效。**最小止血 = 把 RULES 里这两个三元组整行注释掉**（fail-open）；
> 若只来得及动一条，先注释 `rg-glob-after-path`——它占本周 lint 的 69%。
>
> 上周疑点（`call-grfal-fake-flag` 在说明文字里命中参数名）：本窗口该规则 0 次 lint、没有新样本，关闭。
>
> **补丁落地后再评估的首个新闸门候选（现在不加）**：`git sparse-checkout add ... --no-cone`（11-20 窗口 3 次、11-27 窗口 4 次，可正则化、误伤面小）。
> 上周的 `awm ... --queue-timeout` 不带 `--wait` 本周 0 次，降级。

---

# 待批闸门补丁 — 原定 2026-09-04，**至 2026-11-20 仍未落地（已逾期 77 天）**

> 🚨 **2026-11-20 周蒸馏复核（第 11 次）**：闸门 `~\.codex\hooks\cmd_lint_gate.py` 的 md5 仍为
> `90c1f1d0d49d279b7d7cfb33967ff19e`，与 .bak-0904 / 0918 / 0925 / 1002 / 1009 / 1016 / 1023 / 1030 / 1106 / 1113 / 1120 十二份完全一致，十一周零改动。
>
> **本周新增成本**：11-20 窗口（REPEAT_LOG 第 2932-3454 行，523 条）54 次 lint 里 **51 次是误拦**：
> `rg-glob-after-path` 45 次（45/45 条 note 的路径段无通配符；其中 5 条 note 含 `*`，全部在正则模式里，如 `CreateInstance.*\(`）；
> `ps-foreach-pipe` 6 次（6/6 管道在 foreach 体内的 if/try 体或括号表达式里，合法）。
> 真违规 3 次：`rg-wildcard-path` 3（`GMDebug*.cs`、`UIActvMain*.cs`、`dnfile*`）。本周零自责条目。
> **十一周累计误拦 458 次**（129 + 70 + 40 + 3 + 10 + 7 + 1 + 48 + 64 + 35 + 51）。
>
> 规则内容与修法**未变**，下文照旧有效。**最小止血 = 把 RULES 里这两个三元组整行注释掉**（fail-open）；
> 若只来得及动一条，先注释 `rg-glob-after-path`——它占本周 lint 的 83%。
>
> **新疑点（未计入、不在本补丁范围）**：11-20 有 1 条 errata「CLI 禁用参数出现在禁止说明文本里仍被 lint 误拦」，
> 疑似 `call-grfal-fake-flag` 会在说明文字/heredoc 正文里命中禁用参数名。本窗口没有该规则的 lint 记录，样本只有 1 条，下周再看。
>
> **补丁落地后再评估的首个新闸门候选（现在不加）**：`awm ... --queue-timeout` 不带 `--wait`（本周约 19 次，可正则化）。

---

# 待批闸门补丁 — 原定 2026-09-04，**至 2026-11-13 仍未落地（已逾期 70 天）**

> 🚨 **2026-11-13 周蒸馏复核（第 10 次）**：闸门 `~\.codex\hooks\cmd_lint_gate.py` 的 md5 仍为
> `90c1f1d0d49d279b7d7cfb33967ff19e`，与 .bak-0904 / 0918 / 0925 / 1002 / 1009 / 1016 / 1023 / 1030 / 1106 / 1113 十一份完全一致，十周零改动。
>
> **本周新增成本**：11-13 窗口（REPEAT_LOG 第 2571-2931 行，361 条）48 次 lint 里 **35 次是误拦**：
> `rg-glob-after-path` 34 次（34/34 条 note 的路径段无通配符，均为合法的「路径在前、`-g` 在后」）；
> `ps-foreach-pipe` 1 次（11-09，`foreach($n in $notes){if(-not $n.system){[pscustomobject]@{...}|`，管道在 if 体内，合法）。
> 自责条目 2 条（11-13 lesson「rg glob须放路径前」、11-13 errata「只读检索仍须遵循rg选项」），未计入卡。
> 真违规 13 次：`rg-wildcard-path` 12、`call-grfal-fake-flag` 1（这两条规则有效，别动）。
> **十周累计误拦 407 次**（129 + 70 + 40 + 3 + 10 + 7 + 1 + 48 + 64 + 35）。
>
> 规则内容与修法**未变**，下文照旧有效。**最小止血 = 把 RULES 里这两个三元组整行注释掉**（fail-open）；
> 若只来得及动一条，先注释 `rg-glob-after-path`——它占本周 lint 的 71%。
>
> **顺带建议（不是新闸门，只改提示文案）**：`rg-wildcard-path` 本周在同一会话里被连犯 11 次，说明现有修正提示没教会改法。
> 建议把它的提示改成直接给出改写样例：「把 `rg pat C:\dir\Foo*.cs` 改成 `rg pat C:\dir -g 'Foo*.cs'`」。

---

# 待批闸门补丁 — 原定 2026-09-04，**至 2026-11-06 仍未落地（已逾期 63 天）**

> 🚨 **2026-11-06 周蒸馏复核（第 9 次）**：闸门 `~\.codex\hooks\cmd_lint_gate.py` 的 md5 仍为
> `90c1f1d0d49d279b7d7cfb33967ff19e`，与 .bak-0904 / 0918 / 0925 / 1002 / 1009 / 1016 / 1023 / 1030 / 1106 十份完全一致，九周零改动。
>
> **本周新增成本**：11-06 窗口（REPEAT_LOG 第 2157-2570 行，414 条）70 次 lint 里 **64 次是 `rg-glob-after-path` 误拦**
> （64/64 条 note 的路径段无通配符，均为合法的「路径在前、`-g` 在后」）；`ps-foreach-pipe` 本周 0 次。
> 另有 1 条 lesson（11-02「媒体 worker 的 rg 参数顺序命中现有门禁」）是误拦下游的自责条目。
> 真违规 6 次：`rg-wildcard-path` 5、`jenkins-anon-build` 1（这两条规则有效，别动）。
> **九周累计误拦 372 次**（129 + 70 + 40 + 3 + 10 + 7 + 1 + 48 + 64）。作业量本周 414 条（上周 162），误拦随作业量线性上涨。
>
> 规则内容与修法**未变**，下文照旧有效。**最小止血 = 把 RULES 里这两个三元组整行注释掉**（fail-open）；
> 若只来得及动一条，先注释 `rg-glob-after-path`——它占本周 lint 的 91%。
---

# 待批闸门补丁 — 原定 2026-09-04，**至 2026-10-23 仍未落地（已逾期 49 天）**

> 🚨 **2026-10-23 周蒸馏复核（第 7 次）**：闸门 `~\.codex\hooks\cmd_lint_gate.py` 的 md5 仍为
> `90c1f1d0d49d279b7d7cfb33967ff19e`，与 .bak-0904 / 0918 / 0925 / 1002 / 1009 / 1016 / 1023 八份完全一致——七周零改动。
>
> **本周新增成本**：10-23 窗口（REPEAT_LOG 第 1994 行，仅 1 条）即 1 次 `ps-foreach-pipe` 误拦
> （10-19，`foreach($root in $roots){ if(Test-Path ...){ Get-ChildItem ... | Where-Object {...}`——管道在 if 体内，合法）。
> **七周累计误拦 260 次**（129 + 70 + 40 + 3 + 10 + 7 + 1）。窗口仅 1 条是作业量低，不是规则修好（口径 7）。
>
> 规则内容与修法**未变**，下文照旧有效。**最小止血 = 把 RULES 里这两个三元组整行注释掉**（fail-open）。

---

# 待批闸门补丁 — 原定 2026-09-04，**至 2026-10-16 仍未落地（已逾期 42 天）**

> 🚨 **2026-10-16 周蒸馏复核（第 6 次）**：闸门 `~\.codex\hooks\cmd_lint_gate.py` 的 md5 仍为
> `90c1f1d0d49d279b7d7cfb33967ff19e`，与 .bak-0904 / 0918 / 0925 / 1002 / 1009 / 1016 七份完全一致——六周零改动。
>
> **本周新增成本**：10-16 窗口（REPEAT_LOG 第 1980-1993 行，14 条）8 次 lint 拦截里 **7 次是这两条规则误拦**
> （`ps-foreach-pipe` 5 次：3 次 note 可见体内 `$x | Group-Object {...}` 等合法嵌套、2 次截断；`rg-glob-after-path` 2 次、路径段无通配符）。
> 唯一真违规是 `ps-inline-git-in-expr` 1 次（规则有效，别动）。**六周累计误拦 259 次**（129 + 70 + 40 + 3 + 10 + 7）。
> **自责条目回来了**：上周 0 条，本周 1 条 errata + 1 条 lesson 自称 foreach 解析失败（当日无 foreach lint）——假账闭环仍在转。
>
> 规则内容与修法**未变**，下文照旧有效。**最小止血 = 把 RULES 里这两个三元组整行注释掉**（fail-open）。

---

# 待批闸门补丁 — 原定 2026-09-04，**至 2026-10-09 仍未落地（已逾期 35 天）**

> 🚨 **2026-10-09 周蒸馏复核（第 5 次）**：闸门 `~\.codex\hooks\cmd_lint_gate.py` 的 md5 仍为
> `90c1f1d0d49d279b7d7cfb33967ff19e`，与 .bak-0904 / 0918 / 0925 / 1002 / 1009 六份完全一致——五周零改动。
>
> **本周新增成本**：10-09 窗口（REPEAT_LOG 第 1968-1979 行，12 条）10 次 lint 拦截 **10/10 全是这两条规则误拦**
> （`rg-glob-after-path` 8 次、路径段均无通配符；`ps-foreach-pipe` 2 次、均为体内 `| Where-Object {...}` 嵌套）。
> **五周累计误拦 252 次**（129 + 70 + 40 + 3 + 10）。作业量从上周 6 条回升到 12 条，误拦随之回升——印证「少是因为活少」。
>
> 规则内容与修法**未变**，下文照旧有效。**最小止血 = 把 RULES 里这两个三元组整行注释掉**（fail-open）。

---

# 待批闸门补丁 — 原定 2026-09-04，**至 2026-10-02 仍未落地（已逾期 28 天）**

> 🚨 **2026-10-02 周蒸馏复核（第 4 次）**：闸门 `~\.codex\hooks\cmd_lint_gate.py` 的 md5 仍为
> `90c1f1d0d49d279b7d7cfb33967ff19e`，与 .bak-0904 / 0918 / 0925 / 1002 五份完全一致——四周零改动。
>
> **本周新增成本**：10-02 窗口（REPEAT_LOG 第 1962-1967 行，6 条）3 次 lint 拦截 **3/3 全是这两条规则误拦**
> （foreach 体内 `$ps | Where-Object {...}` 嵌套 2 次、`rg --files <目录1> <目录2> -g` 1 次），另 3 条 foreach lesson 无法核实。
> **四周累计误拦 242 次**（129 + 70 + 40 + 3）。本周 Codex 作业量骤降（6 条/周 vs 上周 55），误拦绝对数低≠规则修好。
>
> 规则内容与修法**未变**，下文照旧有效。**最小止血 = 把 RULES 里这两个三元组整行注释掉**（fail-open）。

---

# 待批闸门补丁 — 原定 2026-09-04，**至 2026-09-25 仍未落地（已逾期 21 天）**

> 🚨 **2026-09-25 周蒸馏复核（第 3 次）**：闸门 `~\.codex\hooks\cmd_lint_gate.py` 的 md5 仍为
> `90c1f1d0d49d279b7d7cfb33967ff19e`，与 `.bak-20260904` / `.bak-20260918` / `.bak-20260925` 四者完全一致——三周零改动。
>
> **本周新增成本**：09-25 窗口（REPEAT_LOG 第 1907-1961 行，55 条）42 次 lint 拦截里 **40 次（95%）是这两条规则误拦**
> （rg -g 位置 31 次、foreach 体内嵌套管道 9 次，逐条核 note），另有 3 条确定 + 5 条疑似下游自责条目。
> **三周累计误拦 239 次**（129 + 70 + 40）。唯一真违规的 lint 是 ps-inline-git-in-expr 2 次（pwsh 实测确会 ParserError，该规则保留）。
>
> 规则内容与修法**未变**，下文照旧有效。验收命令末尾的 `distill_verify.py` 日期改用当日。
> 如果短期无法做完整替换，**最小止血 = 把 RULES 里这两个三元组整行注释掉**（fail-open，不会造成新误拦），括号配对匹配器可以之后再装。

---

# 待批闸门补丁 — 原定 2026-09-04，**至 2026-09-18 仍未落地（已逾期 14 天）**

> 🚨 **2026-09-18 周蒸馏复核**：闸门 `~\.codex\hooks\cmd_lint_gate.py` 的 md5 与
> `cmd_lint_gate.py.bak-20260904` **完全一致**（`90c1f1d0d49d279b7d7cfb33967ff19e`），两周零改动，本补丁一行未装。
>
> **逾期成本（实测，非估算）**：09-18 窗口（REPEAT_LOG 第 1781-1906 行，126 条）里
> **91 条 = 72% 是这两条缺陷规则的下游** —— 70 次误拦（`rg-glob-after-path` 55 + `ps-foreach-pipe` 15）、
> 21 条「自责 errata」（模型把误拦当成自己犯错写进流水）、3 条错挂 lesson。
> 两周累计误拦已达 **199 次**（09-04 窗口 129 + 本窗口 70）。
>
> 规则内容与修法**未变**，下文照旧有效；已在 ripgrep 14.1.1 上重测确认结论仍成立：
> `rg --files <目录> -g '*.md'` 与 `-g` 前置结果一致、均 exit 0；os error 123 只由「通配符拼进路径」触发。
> 验收命令末尾的 `distill_verify.py` 日期请改用当日（如 `20260918`）。

---
**状态：未落地。** 本次为无头巡检会话，写 `~\.codex\hooks\` 被安全分类器拒（Bash 写脚本 / Write / Edit
三种路径全被拒，改 lint/hook 属敏感操作），**没有做任何绕行**。备份已就位：
`~\.codex\hooks\cmd_lint_gate.py.bak-20260904`。

放行后按下面两步改 `~\.codex\hooks\cmd_lint_gate.py`，然后跑验收命令。

## 为什么改（证据）

本周 174 次 lint 拦截里 **129 次（74%）是误拦**：

| 规则 | 本周 | 结论 |
|---|---|---|
| `rg-glob-after-path` | 99（全闸门最高） | **规则本身是错的 → 退役** |
| `ps-foreach-pipe` | 30 | 正则咬错花括号 → 换括号配对匹配器 |

- `rg-glob-after-path`：实测 ripgrep 14.1.1，`rg --files <目录> -g '*.md'` 与 `-g` 前置**结果完全一致、均 exit 0**；
  内容搜索同样正常。os error 123 的真凶只是**把通配符拼进路径**（`rg pat C:\dir\*.md`），那类已由
  `rg-wildcard-path` 覆盖。79/99 条 note 明确是「路径在前、`-g` 在后」的合法命令，另诱发约 20 条自责 errata。
- `ps-foreach-pipe`：旧正则「非右花括号若干 + 右花括号 + 竖线」只能咬到 foreach 体内**第一个** `}`，于是体内合法
  嵌套管道（`Where-Object {...} |`、`Group-Object {...} |`、`[pscustomobject]@{...} |`）全被判违规。抽样 14 条
  **14/14 全为误拦**，且旧正则还**漏拦**了真违规 `foreach(...){ @{...} } | Export-Csv`。

## 第 1 步：退役 `rg-glob-after-path`

删掉 RULES 里这个三元组（原第 36–40 行），可留一条注释说明退役原因与日期。

## 第 2 步：`ps-foreach-pipe` 换括号配对匹配器

① 把该三元组里的 `re.compile(...)` **那一行**替换为：

```python
        _ForeachPipeMatcher(),
```

② 在 `RULES = [` **之前**插入两个类。鸭子类型即可——`main()` 只用 `.search()` 和 `.group(0)`，
`distill_verify.py` 只读 `RULES[i][0]`，故 RULES 元组形状与下游都不受影响：

```python
class _Hit:
    """最小 match 替身：main() 只用 m.group(0)。"""

    def __init__(self, text: str) -> None:
        self._t = text

    def group(self, _n: int = 0) -> str:
        return self._t


class _ForeachPipeMatcher:
    """只有 foreach 体的「真闭合右花括号」后紧跟单个 | 才算命中。

    2026-09-04 修：旧正则只能咬到体内第一个右花括号，把体内合法嵌套管道全判成违规，
    一周误拦 30 次（抽样 14/14）。改为从体的左花括号起做括号配对；配不平就放行
    （fail-open，宁漏不误拦）；|| 是 pwsh7 管道链操作符，不拦。
    """

    _HEAD = re.compile(r"foreach\s*\([^)]{1,200}\)\s*\{")
    _SCAN_LIMIT = 6000

    def search(self, blob: str):
        for head in self._HEAD.finditer(blob):
            depth = 0
            i = head.end() - 1  # 指向体的左花括号
            stop = min(len(blob), i + self._SCAN_LIMIT)
            while i < stop:
                ch = blob[i]
                if ch == '{':
                    depth += 1
                elif ch == '}':
                    depth -= 1
                    if depth == 0:
                        rest = blob[i + 1:i + 60]
                        # 载荷是 json.dumps 过的，换行/制表为字面两字符转义序列
                        for esc in ('n', 't', 'r'):
                            rest = rest.replace(chr(92) + esc, ' ')
                        rest = rest.lstrip()
                        if rest.startswith('|') and not rest.startswith('||'):
                            return _Hit(blob[head.start():i + 1] + ' |')
                        break
                i += 1
        return None
```

⚠️ `_HEAD` 那行的正则含反斜杠。**工具层会把双反斜杠吃成单个（连带引号的 heredoc 也吃）**——若用脚本写入，
一律在 python 里用 `chr(92)` 拼字符串再 `write_text`，写完 grep 复核。手工编辑器粘贴则无此问题。

## 验收（装完必跑）

```
python C:/ADHD_agent/CodexMemory/scripts/gate_matcher_selftest.py     # 应 18 条全绿、exit 0
python C:/ADHD_agent/CodexMemory/scripts/distill_verify.py 20260904   # 7 项全绿、exit 0
```

**装之前 selftest 是故意红的**（5 条 FAIL 精确描述上述两个缺陷）——那是待修证据，不是 harness 坏了。
装完应转全绿；`rg-glob-after-path` 的断言不存在（该规则退役后 RULES 里查不到即符合预期）。

## 装完的后续动作

1. 下周蒸馏**重测 foreach 真频次**（预期本周记的 37 掉到个位数）；若仍高再判断是否真需要拦。
2. 规则卡卡头「闸门反向体检」节与 rg / foreach 两行的「待装」字样改成已落地日期。
3. 规则卡 rg 行累计 ×42 里混着 `-g` 误拦诱发的自责 errata（17 次再犯 + 3 个新文件），核实是否回冲计数。
