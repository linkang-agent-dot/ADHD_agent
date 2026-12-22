---
name: atomic-write-and-escape-pitfalls
description: 脚本环境坑速查（一行一条：现象→做法）——原子写/截断、GBK 控制台与编码、BOM、Bash 工具/heredoc 转义吃反斜杠与反引号、MSYS 路径改写、hook 路径正斜杠、gws 中文 GBK 与角括号、HTML 内嵌动态路径；详情在下方各节
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 8e352cc4-7d37-4b01-b14c-02c0969a2111
  modified: 2026-11-10T03:24:59.956Z
---

# 脚本环境坑速查（一行一条：现象 → 做法；详情见下方原文各节）

**写盘 / 编码**
- python `open(p,'w')` 写中途抛异常 → 文件被截成 0 字节 → 重要产物原子写（tmp + `os.replace`）或用 Write/Edit；大改先留 .bak。
- `print` emoji/✅ 在 GBK 控制台 UnicodeEncodeError → 多文件脚本半完成 → stdout 文本纯 ASCII，或开头 `sys.stdout.reconfigure(encoding="utf-8", errors="replace")`；多文件先算完再统一写盘。
- 父进程打印子进程输出崩（GBK）看着像任务失败 → 先看产物在不在再决定是否重跑。
- `python xxx.py > out.txt` 按 GBK 写盘，Read 读出乱码 → 中文落盘一律脚本内 `io.open(...,encoding='utf-8')` 写，别用 shell 重定向。(原 gws_gbk_search)
- `python -I` 忽略 PYTHONIOENCODING/PYTHONUTF8 → 中文 print 乱码 → 写 utf-8 文件再读。
- 读 `utf-8-sig` 写回也用 `utf-8-sig` → `.cs` 凭空加 BOM → 写一律 `utf-8`。
- 含中文的 `.ps1` 无 BOM → PS5.1 按 GBK 读，报 "string is missing the terminator"/"Missing closing '}'"、定时任务 LastTaskResult=1 → 写完用 `$c | Out-File xxx.ps1 -Encoding utf8 -Force` 重存为带 BOM UTF-8（纯 ASCII 不受影响；与 .cs 相反）。(原 ps_script_needs_bom)
- `io.open(encoding=...)` 把共享文件 CRLF 静默转 LF，git diff 看不出 → 二进制逐行只换目标行、保留原行尾，按字节数/CRLF 数自检。
- X3 tsv 行尾逐行混合（表头 LF、数据 CRLF）→ 按 `\n` 切、每行记自己的行尾。
- Windows python 输出被 bash `while read` 读，末字段带 `\r` → 先 `tr -d '\r'` 或写文件 `newline="\n"`。
- `sed -i` 遇含非法代理对的 UTF-8 文件会整个清空 → 改长文档只用 `>>` 追加或先 cp 备份 + `wc -c` 对比；校验旧锚点还在。
- 写盘脚本跑第二次 = 插两遍 → 只跑一次、输出 `> out.txt` 再看；做幂等。

**转义层（Bash 工具 / heredoc / python 字面量）**
- Bash 工具 JSON 层吃一层反斜杠：`\uXXXX` 代理对变裸代理、`\n` 变真换行、`\r` `\a` `\b` `\f` `\0`-`\7` 八进制变控制字符、`\x3_` 报 truncated \xXX → 含反斜杠的内容用 Write/Edit 落 .py；路径用正斜杠或 `chr(92)` 拼；emoji 用字面字符。
- 扫控制字符：`ord(c)<32`（剥掉行尾 `\r\n\t`）∪ `0x7f<=ord(c)<0xa0`（八进制吞字会落 C1 区）；生成器跑 `-W error::SyntaxWarning` + `py_compile`。
- 反引号/`$`/`!` 在 `python -c "..."` 或双引号里被 shell 执行 → 含这些字符的文本用 Write/Edit。
- heredoc 里多撇号/f-string 内单引号/`'''` → bash "unexpected EOF" → 脚本一律 Write 落文件再跑。
- f-string 模板注入 JS 要双写花括号；HTML 属性用单引号；交互 HTML 用事件委托 + data 属性不写内联 onclick。
- 批量 replace 要收集并打印 MISS 清单，否则静默漏改。
- `grep -c error` 无匹配 exit 1 → 链尾加 `|| true`。

**Windows / MSYS / 进程**
- Bash 里 `cmd /c` 的 `/c` 被 MSYS 改成 `C:/`，进程挂着不动 → 用 PowerShell `& cmd.exe /c "..."` 或 `cmd //c`。
- `git sparse-checkout set '/server/...'` 被 MSYS 改写 → `export MSYS_NO_PATHCONV=1`。
- `subprocess(shell=True)` 让 cmd.exe 吃掉 git ref 的 `^` → `shell=False` + 参数列表。
- settings.json 的 hook `command` 用反斜杠路径 → bash 当转义吃掉，报 "Hook script appears to be missing"（报错路径反斜杠全没了，如 `ADHD_agent.claudequality-gate`）→ 先 Glob 确认脚本存在，路径一律改正斜杠 `C:/ADHD_agent/...`。(原 hook_path_forward_slash)
- scratchpad 脚本名撞标准库（bisect.py 等）→ 别的脚本 import 标准库失败 → 起名带业务前缀。
- `git status --porcelain` 带空格路径加引号 → 用 `-z` 按 `\0` 切。

**gws / GSheet**
- gws 读中文 GSheet stdout 是 GBK，`decode('utf-8','ignore')` 后中文乱码 → 关键词匹配全失败、误以为数据不存在 → 用用户给的行号范围/gid 直接读（`range='SHEET!A6503:D6526'`），或结果写 UTF-8 文件再用 Read 看；`decode('utf-8','ignore')` 只适合纯 ASCII 字段（实例：X2 占星节 LC key 实际在 EVENT!B6503:C6526）。(原 gws_gbk_search)
- `spreadsheets.get` 响应过大截断 → `json.loads`/`KeyError 'sheets'` → 必带 `fields`，如 `{"fields":"sheets.properties(sheetId,title)"}`。(原 gws_gbk_search)
- gws 建页签/格式 = `['sheets','spreadsheets','batchUpdate']` + `{"requests":[addSheet/repeatCell/updateDimensionProperties]}`；写值 `values.update` + `{values,majorDimension}`。(原 gws_gbk_search)
- gws.cmd 的 JSON body 含 `<` `>`（`<color=#...>` 等富文本）→ CMD.EXE 当重定向，rc=1「系统找不到指定的文件」→ 绕过 .cmd 直接 `subprocess.run(['node', r'C:\Users\linkang\AppData\Roaming\npm\node_modules\@googleworkspace\cli\run-gws.js', 'sheets', ..., '--params', p, '--json', body], encoding='utf-8', errors='replace')`；不含角括号的调用仍可用 gws.cmd。(原 gws_angle_bracket)
- 打开本机图片/文件 `cmd /c start ""` 常不弹窗 → 用 PowerShell `Start-Process 路径`。(原 gws_gbk_search)

**HTML 单文件内嵌**
- `KB\方法论\tools\html_inline_assets.py` 只内嵌静态 src；遇 JS 动态拼图片路径（`'+cells[i].tool.icon+'`）报「[阻止] 存在无法处理的引用」并中止不写（fail-safe，正确行为）→ 交互原型二选一：①`const ASSETS={"文件名":"data:..."}` 清单，静态+动态引用统一从清单取；②更省事：顶部隐藏资源池 `<div id="assetPool" hidden><img id="art_xxx" src="assets/..."></div>`，配置只填 key、渲染时 `el.src=document.getElementById(el.dataset.from).src`，静态工具照常内嵌资源池。验收=隔离目录打开 + grep 无 assets/ 与本机路径。纯静态报告仍走 html_inline_assets.py。(原 html_inline_dynamic_paths)
- 注释/模板串里出现 `src="${...}"` 字样也会触发中止（正则只认字面）→ 注释别写这种示例；工具不处理 `<video poster="...">` → poster 自己压 webp 替换。范式 `KB\产出-交互原型\X3_卡册优化\纪念卡Demo\新纪念卡预览界面\build-flow-final.py`；关联 `KB\方法论\交互原型素材化_工作流.md`。(原 html_inline_dynamic_paths)
- 本地 file:// 页 `navigator.clipboard` 静默失败 → 判 `isSecureContext` 降级 textarea + `execCommand('copy')`。

相关：[[feedback_x2_i18n_tsv_handedit]]

---

# 写文件截断 + 转义层事故（2026-07-14 帕鲁图鉴 HTML 被清零实录）

**事故**：用 python 对 84KB 的 HTML 做字符串替换后 `io.open(p,'w').write(s)`，s 里混入了裸代理字符 → write 时 UnicodeEncodeError → **目标文件已被打开截断，留下 0 字节**，整个产物没了（靠上下文里的内容重建才救回）。

**Why（两层根因）**：
1. **裸代理来源**：经 Bash 工具下发的 heredoc 脚本，**工具的 JSON 编码层会吃掉一层反斜杠**——脚本里写 `'\\ud83c\\udfed'`（期望 JS 收到字面 `\ud83c`），实际 python 收到 `'🏭'` 被解析成两个裸代理字符，写 utf-8 必崩。
2. **截断机制**：`open(p,'w')` 在打开瞬间就清空文件，write 抛异常=内容没写进去=文件留 0 字节。

---

## 第三坑：脚本里 `print` emoji 会在 GBK 控制台崩，把多文件改动截成半完成（2026-08-03 X3 接入点重写实录）

**事故**：一个改两个文件的 python 脚本，写完文件 1 后 `print('✅ 作用域自检…')` → Windows 控制台是 **GBK**，`UnicodeEncodeError` → **脚本当场中止，文件 2 根本没写**。表面看"脚本报错了"，实际留下**一半改完一半没改**的状态，编译报的错完全指向错误方向（以为类没生成，其实是文件没写）。同一天还因为 argparse 的 `help='⛔…'` 让工具 `--help` 直接崩。

**Why**：`sys.stdout` 在中文 Windows 下是 GBK，emoji/✅/⛔/🔴 都不在 GBK 码表里；`print` 抛异常又没被捕获 ⇒ 中止执行流。**跟第二坑同源但触发点不同**：那个是"写文件"崩，这个是"打印"崩。

**How to apply**：
- **脚本的 `print` / argparse `help` / 任何走 stdout 的文本一律纯 ASCII**（用 `[OK]` `[FAIL]` `!!` 代替 ✅❌🔴）。emoji 只允许出现在**写进文件的内容**里。
- 多文件改动的脚本：**先全部算完再统一写盘**（本轮的 `out.append(...)` 收集后统一 `os.replace` 就是对的姿势），别边算边写——中途崩就是半完成。
- 报错后**先确认每个目标文件的实际状态**再解读编译错误，别直接信"脚本报错=什么都没改"。

**往脚本/HTML 里塞 emoji**：**直接用字面字符（🏭🐎🥚），永远别用 `\uXXXX` 代理对转义**。
- 对**重要产物文件**做程序化改写：**原子写入**——`write(tmp)` 成功后 `os.replace(tmp, target)`；或改用 Write/Edit 工具（自带保护）。
- 改写前重要产物值得先留 `.bak`（大改时）。

---

## 第三坑：Bash 工具里 `cmd /c` 的 `/c` 被 MSYS 改写成 `C:/`（2026-07-29 实证，连踩 4 次）

**现象**：Bash 工具跑 `cmd /c "some.bat args"` → 报 `'some.bat' is not recognized as an internal or external command`，或者更隐蔽——**进程挂着不动、脚本压根没执行**。查进程命令行看到的是：
```
cmd.exe C:/ "start_local_server.bat skip-link"     ← /c 变成了 C:/
```

**Why**：Git Bash 的 MSYS 路径转换把**看起来像绝对路径的 `/c`** 自动翻成 Windows 路径 `C:/`。于是 cmd 收不到 `/c` 开关，把后面整串当普通参数，退化成一个什么都不干的交互式 shell 挂在那里——**不报错、不退出**，比直接报错更难发现。

**How to apply**：
- 在 Bash 工具里调 bat/cmd，一律**改用 PowerShell 工具**：`& cmd.exe /c "C:\完整\路径\x.bat"`（本次唯一跑通的姿势）。
- 非要在 Bash 里调，用 `cmd //c`（双斜杠是 MSYS 的转义写法）。
- **判据**：bat 迟迟没输出时，先 `Get-CimInstance Win32_Process` 看它真实的 CommandLine——参数被改写过一眼就看出来，别盲等超时。
- 同源坑：`.bat` 末尾常有 `pause`，非交互下会永久挂住；`start /wait` 调需要 UAC 提权的子脚本同理（见 [[reference_x3_local_server_truth]] 的 MakeLink 事故）。

## 追加：python 生成器里插 HTML 的两个坑（2026-07-29 各踩一次）
- **HTML 属性一律用单引号**：`<span style='color:#f87171'>`。往 python 双引号字符串里塞双引号属性会提前闭合 → SyntaxError；事后全局改单引号又会误伤模板里正常的 f-string 单引号，只能用正则精确修回。**写的时候用单引号，比事后修便宜一个数量级。**
- **批量 replace 必须收集并打印 MISS 清单**：匹配长中文串时，文案里一个「·」「限定」的差异就 miss；不打印就是静默漏改（本轮 12 条替换漏 1 条，靠 MISS 输出才发现）。模板：`if a in s: s=s.replace(a,b,1) else: miss.append(a[:36])`，收尾 `if miss: print("MISS:",miss)`。
- **生成器代码里禁止出现反斜杠转义**（2026-07-30 又踩）：往 heredoc/Bash 工具里写 python 时，`\\n` 会被转义层吃成真换行 → 写出去的文件里字符串被换行截断，报 `unterminated string literal`。**改用 `chr(10)`／`os.linesep` 代替一切 `\n` 字面量**（`chr(10).join(x)` 而不是 `"\n".join(x)`）；同理 `\t`、正则里的 `\d` 也要么走 `chr()`、要么用字符类 `[0-9]` 绕开。
- **往 f-string 模板里注入 JS必须双写花括号**（2026-07-30）：生成器的 HTML 模板是 f-string，注入的 JS 里每个 `{` `}` 都要写成 `{{` `}}`，否则 python 把 JS 的代码块当插值表达式 → `SyntaxError: invalid syntax`。**只有真正要插值的 `{VAR}` 保持单层。**批量修法：抽出注入段 → 先把 `{VAR}` 换占位符 → 全局 `{`→`{{`/`}`→`}}` → 还原占位符。
- **本地 file:// 页面的剪贴板要降级**：`navigator.clipboard` 在 file: 下不是 secureContext，直接用会静默失败；判 `window.isSecureContext` 再 fallback 到临时 textarea + `document.execCommand('copy')`。产物要本地打开就必须带这层。
- **用 grep 做"零错误检查"会把成功误判成失败**（2026-07-30）：`grep -c -i "error"` 在**无匹配时返回 exit 1**，放在命令链末尾会让整条命令 exit 1，后台任务直接报 `failed`——而无匹配恰恰是想要的结果（零错误）。修法：`grep -c ... || true`，或改用 `grep -c ... ; echo "count=$?"` 分开看，或用 python 统计。
- **生成可交互 HTML 的防御范式：事件委托 + data 属性，不写内联 onclick**（2026-08-06 排期明细页实证）：Bash 内嵌生成器把 JS 里 `pick(\'...\')` 的转义引号吃成 `pick(''...'')` → 整个 `<script>` 语法错误静默不执行，**页面渲染正常但所有交互点不动**（比报错更难发现）。根治不是修转义，是换写法：元素只挂 `data-*` 属性，脚本里一个 `document.addEventListener('click', ...)` 委托分发——代码里彻底没有需要转义的内联引号，对生成器转义层免疫。加两道验收：①生成后用 node 对含真实数据的完整 JS 做语法校验；②交付前实际点一下交互（渲染正常≠交互正常）。生成器本体一律 Write 落盘再执行，不走 Bash heredoc。
- **Python 字符串里的 Windows 路径别用普通引号写 `\a` `\t` 等**（2026-08-18 AIDocs overview 实证）：给 .md 写入含 `interactive-demo\assets` 的替换串时，普通字符串的 `\a` 被解析成铃符(BEL)，产物变成 `interactive-demo?ssets`——`\a\b\f\t\v` 以及 **`\0`-`\7` 开头的八进制**都是合法转义**不会**报 SyntaxWarning，比无效转义更隐蔽。修法=路径串一律 r'' 原始字符串或双反斜杠；写完用 python 扫一遍产物有没有 <32 的控制字符（别用 grep，见文末 2026-09-18 那条）。

## 用 Python 写 Python 时，非 raw 字符串会把 `\b` `\a` 静默写成**控制字符**（2026-08-24 一天踩两次）

生成脚本/文档时用 `s.replace(...)` 或三引号拼内容，如果外层是**非 raw 字符串**，
`\b`→0x08(BS)、`\a`→0x07(BEL)、`\t`/`\n` 也一样会被外层先解释掉：
- 实例1：写进正则的 `r"\b(ACTV_TYPE_\w+)"` 实际落盘成 `r"<0x08>(ACTV_TYPE_\w+)"`
  → 该正则**永不匹配**、解析恒为空 → 自查脚本报 15 条假阳性，而且**文件里肉眼看不出来**
- 实例2：写进台账的路径 `美术_周年头衔框\anniversary_...` 落盘成 `美术_周年头衔框nniversary_...`（`\a` 吃掉一个字符）

**做法**：
1. 生成含反斜杠的内容，外层一律用 **raw 字符串** `r"..."` 或**双写** `\b`；三引号同样适用
2. **写完必查控制字符**（这是唯一能抓到实例1 的手段，因为它不报错、不显形）：
```python
bad = [(i, hex(ord(c))) for i, c in enumerate(s) if ord(c) < 9 or 11 <= ord(c) <= 12 or 14 <= ord(c) < 32]
assert not bad, bad
```
3. 正则里能不用 `\b` 就不用（`ACTV_TYPE_` 这种已经够独特），少一个转义少一个坑
4. 修的时候别再用转义拼替换串（我第一次修就是这么把 `\b` 又写错成字面 `\b` 的），
   直接 `s.replace(chr(8), "")` 按码点删


## Git Bash heredoc 里带撇号的多语言文本会炸（2026-08-26）
`python - <<'PYEOF' ... PYEOF` 本该是字面量，但脚本里一旦出现较多 `'`（法语 `l'événement`、
意大利语 `dell'evento`、`s'améliorent` 这类），Git Bash 会报
`unexpected EOF while looking for matching '` 直接不执行。
⇒ **凡是要写多语言/含大量撇号的脚本，一律用 Write 工具落成 .py 文件再 `python file.py`**，别塞 heredoc。
（只读 dump 类无撇号的脚本用 heredoc 没问题。）

## `git status --porcelain` 带空格的路径会加引号 → awk/comm 静默漏报（2026-08-27 踩坑）

写「本地改动 vs 远端改动有没有重叠」这类脚本时，用
`git status --porcelain | awk '{print $2}'` 取路径是**错的**：
- 路径含空格（如 `Res/UI/Spirits/Role/Character Portraits/Img_C_H_43_Skin02.png`）时，
  git 会把整条路径用**双引号包起来**，`$2` 只截到第一个空格前；
- 结果 `comm` 比对报「零重叠」，实际有重叠 → merge 真跑起来才被 git 拦下，白折腾两轮。

**正确姿势**：`git status --porcelain -z` + 按 `\0` 切分，且**状态码固定占前 2 字符、路径从第 4 字符起**
（`code, path = e[:2], e[3:]`）；`git diff --name-only -z` 同理。重命名项形如 `R  old\0new\0`，要单独处理。

同一类：这次还两次踩到 **Bash heredoc 把 `\\` 吃成 `\`**（本文上文已记），
导致 python 源码里 `'C:\x3-project'` 变成非法转义 `\x`。
写含 Windows 路径的 python 时：要么全用正斜杠，要么用 `chr(92)` 拼，别在 heredoc 里写字面反斜杠。

## 补：非 raw 字符串里的 Windows 路径 —— `\x3` 会被当成十六进制转义（2026-09-02）
往 python 的普通三引号字符串里写 `KB\方法论\tools\x3_module_branch_diff.py`，
`\x3_` 被解释成 `\xXX` 转义 ⇒ `SyntaxError: truncated \xXX escape`。
本机 X3 项目**满地都是 `x3` 开头的文件名/目录名**（`x3_*.py`、`C:\x3\`、`\x3-project`），特别容易撞。
⇒ **凡字符串里含 Windows 路径就用 `r"""..."""`**；或者干脆把正/反斜杠统一成 `/`。
（同类还有 `\U`、`\N`、`\u`——`C:\Users\...` 里的 `\U` 也是雷。）

## ☠ 用 python 打补丁改 `.cs`：`encoding='utf-8-sig'` 写回会**凭空加 BOM**（2026-09-03 踩）

读的时候用 `utf-8-sig` 是对的（能兼容有无 BOM），但**写回也用 `utf-8-sig` 会给原本没 BOM 的文件加上 BOM**
⇒ `git diff` 里多出一行 `-using cspb;` / `+﻿using cspb;`（肉眼几乎看不出差别），把"纯新增"的补丁弄成"有删除"。
**判据**：`git diff --stat` 显示 `N insertions(+), 1 deletion(-)` 而你只加了行 ⇒ 十有八九是 BOM。
**修法**：读用 `utf-8-sig`、**写一律用 `utf-8`**；已经写坏了就 `raw[3:]` 去掉 `\xef\xbb\xbf` 再原子写回。
（注意跟 [[feedback_atomic_write_and_escape_pitfalls]] 反着：含中文的 `.ps1` **必须**带 BOM，`.cs` 则按原样保持。）

---

## 第四坑：Windows 路径的反斜杠在 heredoc 里被吃成真控制字符（2026-09-04 图池脚本实录）

**事故**：通过 Bash heredoc 下发的 python 脚本里，用非 raw 三引号拼一段要写进目标文件的代码：

```python
new = '''("file", os.path.join(KBART, r"主城特效\refs\P2源_xxx.png"))'''
```

期望写进文件的是 `r"主城特效\refs\P2源_xxx.png"`。实际 **Bash 工具的转义层吃掉一层反斜杠**（同第二坑同源），
python 的 `'''...'''` 拿到的是 `\refs`，`\r` 被解释成**真 CR 字节**写进了目标文件 →
目标脚本第 53 行变成 `r"主城特效<CR>efs\P2源..."` → `SyntaxError: unterminated string literal`。
`cat -A` 看才现形（显示 `^Mefs`），肉眼和普通 diff 都看不出来。

**Why**：`\r` `\n` `\t` `\b` `\f` `\v` 这些**常见字母**都是合法转义，被吃一层反斜杠后会静默变成控制字符，
不像 `\P` `\X` 那样只是抛个 SyntaxWarning 后保留原样。Windows 路径里 `\refs` `\新建` `\temp` 这类段落极易命中。

**How to apply**：
1. **要写进文件的 Windows 路径，一律用 `os.path.join("a","b","c")` 分段传，不写反斜杠字面**。这次的修法就是它。
2. 或者干脆**用 Write 工具落文件**，不经过 Bash 的转义层 —— 内容含路径／正则／反斜杠时首选这条。
3. 修的时候先 `s.replace(chr(13),'')` 清掉裸 CR，再用分段写法重建那几行；用 `cat -A` 确认没有 `^M`。
4. 同一轮里我还两次踩中第三坑（`print` 里带 `⚠️`／`★` 在 GBK 控制台崩），**导致同一脚本内后面的替换整段没执行、留下半完成状态**。
   ⇒ 脚本开头无脑加 `sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')`，
   或 print 只用 ASCII。**多处替换的脚本，崩在中间 = 前面已生效后面没生效**，报错后必须逐处复核。

## ☠ 反引号也会被 Bash 吃（2026-09-07 实测，与吃反斜杠同族）

在 Bash 工具里跑 `python -c "..."` 或双引号 heredoc 时，字符串里的**反引号会被 shell 当命令替换执行**。

实测两次连踩：
1. 往文件写 Markdown 的 ``AI`` 项目… → shell 报 `AI: command not found`，**写进文件的主语被静默吃掉**变成「- 项目是只进不出的记录池」；而 python 本身 exit 0、`ast.parse` 也通过 → **不盯输出根本发现不了**。
2. 想把这条教训写进 memory 时又原样踩一次，这次直接 `unexpected EOF while looking for matching` → 命令没跑成（这次反而是好事，报错了）。

**规矩**：要写「带反引号 / 反斜杠 / $ / !」的文本到文件时，**不许用 Bash 内联字符串承载**——
改用 Write 工具落一个 .py 补丁脚本再执行，或直接用 Edit 工具改。
真要在 python 里表达反引号，用 `chr(96)` 拼，别字面写。

**判据**：待写内容里只要出现 ` 、`\`、`$`、`!` 任一，就换 Write/Edit 路径。
☠ 危险等级：**静默损坏 > 报错**。报错还能发现，被吃掉的那次是内容错了但一路绿灯。

## ☠ 改共享文本文件：`io.open(encoding=...)` 会把 CRLF 静默转成 LF，而 `git diff` **看不出来**（2026-09-07 实踩）

**做法**：给别人在途工作区里的 `ProtoGen/AllTableDataMd5.txt`（490 行 `<表>.bytes : <md5>`）
只改自己 3 行。写法是
```python
lines = io.open(dst, encoding='utf-8')            # ← universal newline：CRLF 被读成 \n
...
io.open(dst+'.tmp','w',encoding='utf-8',newline='').write(''.join(out))   # ← 写出 LF
```
**结果：490 行行尾全从 CRLF 变成 LF**，只是「顺便」的副作用。

**🔴 为什么没被发现**：`git diff --numstat` 报的是 **29 行**（那 29 行是别人导表改的 26 + 我的 3）——
因为 git 按 `.gitattributes` 做了行尾归一化，**磁盘上的全文件行尾变更在 git 视角里是隐形的**。
只有直接按二进制比对才看得见。别人若用行尾敏感的工具/diff，会看到整份文件都变了。

**正解＝全程二进制，逐行只换目标行、行尾原样保留**：
```python
data = io.open(dst,'rb').read()
i=0; out=bytearray()
while i < len(data):
    j = data.find(b'\n', i)
    if j < 0: out += data[i:]; break
    line = data[i:j+1]
    body = line.rstrip(b'\r\n'); eol = line[len(body):]     # ← 保住这一行原本的行尾
    if b' : ' in body:
        k, v = body.split(b' : ', 1)
        if k in want and new.get(k) not in (None, v):
            out += k + b' : ' + new[k] + eol; i = j+1; continue
    out += line; i = j+1
io.open(dst+'.tmp','wb').write(bytes(out)); os.replace(dst+'.tmp', dst)
```
**自检（别信 git diff）**：改完按 `'rb'` 读，`data.count(b'\r\n')` 与改前一致、**总字节数一致**、
再跟备份逐行比对确认差异行数 == 你改的行数。本次修完：CRLF 490→490、27559→27559 字节、差异恰 3 行。

**推广**：凡是「在别人也在改的共享文本文件里只改自己几行」，都按这个二进制姿势；
`git diff` 的行数**不能**用来证明「我只动了 N 行」。

## ☠ heredoc 里写 Python 字符串：`\n` 会变成**真换行**，把字面量拆断（2026-09-09 一天踩三次）

在 `python - <<'PYEOF'` 里构造要写入文件的 Python 代码时，源码里的
`sys.exit("...:%s\n   下一行...")` —— 那个 `\n` 落到目标文件里**变成真的换行**，
于是目标文件出现 `SyntaxError: unterminated string literal`。
用 `\n` 也不行（同样被处理掉）。今天三次全是这个：
`x3_row_sync_branch.py` 的 sys.exit 多行提示、`x3_local_sync_config.py` 的两处。

✅ **正解：别在生成的代码里放转义符**，改成逐行 print / 行列表拼接：

    lines = [
      u'    print("第一行")',
      u'    print("    第二行")',
      u"    sys.exit(1)",
    ]
    # 再按行号 splice 进目标文件

✅ 另两个可靠替代：① 目标 docstring 里含 `\.` `\c` 等正则时，把它写成 `r"""`（raw）
——否则 Python 3.14 会报 `SyntaxWarning: invalid escape sequence`；
② 写完**必须**跑 `python -W error::SyntaxWarning -c "import ast; ast.parse(open(f).read())"` 验一刀，
别等下次调用才发现（我这三次都是靠这一刀当场抓到的）。

## ☠ scratchpad 里的脚本名撞标准库 = **遮蔽标准库**，报错指向完全无关的地方（2026-09-10）

我把一个定位删除点的脚本命名成 `bisect.py` 放在 scratchpad，之后**同目录另一个脚本**
`import urllib.request` 直接崩：
```
ImportError: cannot import name 'bisect' from 'bisect'
  (consider renaming '...\scratchpad\bisect.py' since it has the same name as
   the standard library module named 'bisect')
```
链路是 `urllib.request → tempfile → random → bisect`，**报错栈里根本没有我的脚本**，
只有 Python 自己那句 consider renaming 提示救了场。

⇒ **scratchpad / cwd 里的脚本一律别用标准库名**：
`bisect / random / json / types / copy / queue / select / socket / string / time / test / email / logging / platform / signal / stat / token / parser`…
起名带业务前缀（`find_deleting_commit.py`、`audit_keyloss.py`）就永不会撞。
症状识别：**某个脚本突然 import 标准库失败，而它自己一行没改** ⇒ 先 `ls` 同目录有没有同名 .py。
- **2026-09-14 补**：Bash heredoc 里喂 python 内联脚本，字符串里含 Windows 路径「反斜杠+x3_」「反斜杠+X3_」（如 tools 目录下的 x3_ 开头文件名、X3_ 开头案子目录）时，bash 先吃掉一层反斜杠，python 再把「反斜杠 x」当十六进制转义 → 直接 SyntaxError，连 raw 字符串也救不了（stdin 本身已被改写）。解法=脚本用 Write 工具落成 .py 文件再 `python -X utf8` 跑；文本里的路径改用正斜杠。本会话连撞三次。

## python heredoc 里写 Windows 路径 / 正则：一律 r-string（2026-09-15 一天踩 4 次）

`cat > /tmp/x.py <<'PYEOF'` 里 shell 不会动内容，**坑全在 python 字符串字面量**：
普通单引号/三引号串里的 `\方`、`\U`、`\x`、`\s`、`\d`、`\b` 会被当转义序列，
轻则 SyntaxWarning，重则直接 `SyntaxError: (unicode error) 'unicodeescape' codec can't decode`。
中文路径最毒 —— `KB\方法论\tools` 里的 `\方` 撞上 `\xXX` 解析规则当场炸。

**做法**：
- 任何含反斜杠的字面量（Windows 路径、正则、markdown 里的反斜杠）→ 用 raw 三引号串。
- 要拼单个反斜杠又不想用 raw → `BS = chr(92)` 再拼，别写双反斜杠去数层数。
- ☠ **raw 串的内容里不能再出现同款三引号**（比如正文想举例 raw 单引号三连），
  会提前截断字符串、报 `invalid syntax. Is this intended to be part of the string?`
  → 外层换另一种三引号（单双互换）即可。这次就是这么炸的第 4 次。
- 改文件的锚点串同理：从源文件复制来的 anchor 若含反斜杠，不用 raw 会**匹配不上**，
  然后 `assert s.count(old)==1` 报 anchor 失败 —— 看着像"锚点找不到"，实际是转义把串改了。

- ☠ **2026-09-20 补：`python -c "..."` 这种一行验证命令是重复犯案主力**。它在 shell 双引号里，
  没法安全用 raw 三引号（引号层数打不开），于是「改完顺手验一下路径还在不在」这一步自己炸成
  `SyntaxError: unicodeescape` —— 文件其实改对了，是验证脚本错，容易误判成"编辑失败"又去重改一遍。
  **验证也一律走 `python - <<'PY'` heredoc + r-string**，别用 `-c`。

附带：脚本里把 `io.open(p,'w')` 放最后一步是对的（前面 assert 失败就不落盘），
但**多处 replace 中途 assert 失败时前面的 replace 全白做** —— 重跑即可，别以为文件被改了一半。

## ☠☠ `sed -i` 会把含非法代理对的 UTF-8 文件整个清空（2026-09-16 实证，memory 文件从 76KB 变 1.3KB）

**现场**：给 `project_x3_digkeys_porting.md`（76684 字节）跑
`sed -i 's/配套：40 张 200×200 PNG 进/.../' file.md` 改两处规格值。
sed **没报错**、退出码 0，但文件被截成只剩随后 heredoc 追加的 1302 字节 —— **原有 76KB 全没了**。
判据：改完顺手 `grep -an` 校验时发现命中行号变成了 `2` 和 `6`（原本在 320 行附近），
一看 `wc -c` 就露馅。**没有这一步校验就会静默丢掉整个文件**。

**根因**：该文件里含**非法代理对字符**（历史上某次 Python 写入引入的，`io.open(...,'w',encoding='utf-8')`
再写这个文件会直接抛 `UnicodeEncodeError: surrogates not allowed`）。sed 在这种字节流上行为未定义，
它先截断再写，写失败就只剩个空壳。

**规矩（对所有 memory / KB 长文档）**：
1. **改已存在的长文档，一律只用 `>>` heredoc 追加**，不用 `sed -i`、不用 Python 整体重写。
   要"订正"旧值就**追加一段订正说明**（写明「▲实测订正，早前记的 X 是错值」），别原地改。
   订正段反而比原地改更有用 —— 接手人能看到"为什么以前是错的"。
2. 真要原地改：**先 `cp` 一份到 scratchpad**，改完立刻 `wc -c` 对比前后大小，差额不合理就还原。
3. **Python 整体重写同样危险**：同一个文件 `io.open(p,'w',encoding='utf-8').write(s)` 抛
   `UnicodeEncodeError: surrogates not allowed`（position 49371）—— 它是在 **write 阶段**炸的，
   此时文件已被 `'w'` 截断为 0，**炸了等于把文件删了**。要写就 `errors='surrogatepass'` 或先写临时文件再 rename。

**恢复途径（这次靠它救回来的）**：本会话早先 `cat` 过该文件，完整内容留在
`<session>\tool-results\<id>.txt`（76684 字节，与原文件同尺寸）。
⇒ **动 memory 长文档前先 cat 一次**不只是为了读，也是留了一份当次会话的快照。
同族见 [[reference_session_transcript_archaeology]]。

**连带**：改完必须校验，不只校验"新内容在不在"，还要校验**"旧内容还在不在"** ——
本次是靠 `grep -ac "接管摘要"` / `"模块终态一览"` 等老锚点确认恢复完整的。
只 grep 新写的串会 100% 通过，完全发现不了文件被清空。

## ☠ bash heredoc 写 Python：prompt 文本里的单引号会让 heredoc 解析失败（2026-09-16）
即使用了 `<<'PY'`（单引号定界符，本该 literal 传递），当脚本体里出现
**f-string 内嵌单引号的条件表达式**这类结构时，bash 仍会报
`unexpected EOF while looking for matching '` 并整条命令失败。

    # 炸掉的写法（简化）
    python - << 'PY'
    x = f"...{'A' if cond else 'B'}..."
    PY

**规矩**：凡是脚本体里含**英文 prompt 长文本、单引号、反斜杠路径**的（AI 出图脚本几乎全中），
**一律用 Write 工具落成 .py 文件，再 `python <file>` 执行**，不要走 heredoc。
好处不止规避转义：落了文件就能复用（本次那个批量生成器第 2/3 批直接改数据段再跑）。

同族见本文件上方「python heredoc 含反斜杠一律 raw 串」与 [[feedback_reuse_kb_tools_before_writing]]。

## ☠ Windows GBK 控制台：父进程打印子进程输出会崩，**看上去和「任务失败」一模一样**（2026-09-16）
批量轮询脚本 `poll_all.py` 用 subprocess 跑 `poll_grfal.py`，再把子进程 stdout 打印出来汇总。
子进程输出里带 `✔`（U+2714），Windows 控制台默认 GBK ⇒

    UnicodeEncodeError: 'gbk' codec can't encode character '\u2714' ... illegal multibyte sequence

整个父脚本 exit 1。**但子进程其实已经把文件全部下载成功了** —— 崩的只是父进程的汇总打印。
我一连收到 3 个「后台命令 failed exit 1」通知，差点当成轮询失败去重跑（重跑=白烧一次 gpt）。

**判据**：报 failed 后**先去看产物在不在**，再看日志尾部是不是 `UnicodeEncodeError`。
产物齐 + 崩在 print ⇒ 任务是成功的，只需修脚本，不要重跑。

**修法（所有会打印子进程输出 / 中文 / 符号的 Python 脚本，开头就加）**：

    for _s in ("stdout", "stderr"):
        try:
            getattr(sys, _s).reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

**同族坑**：`io.open(p,'w',encoding='utf-8')` 写含代理对的文件会炸（见本文上方）；
`print` 中文到 GBK 控制台、`grep` 中文输出乱码，都是同一个根源——
**本机控制台是 GBK，但工具链产出的是 UTF-8**。凡是跨进程传中文/符号，先把编码钉死。

## ☠ 写盘脚本跑第二次＝插两遍（2026-09-17 挖孔通行证实摔）
我为了先看开头再看结尾，对同一个**插行脚本**跑了两次：`python bp_levels.py | head -4` 然后 `python bp_levels.py | tail -2`
⇒ 20 级的 BP 等级表被插成 **40 行**，组号重复，靠事后 delrow 才清掉。
**纪律**：任何会写盘的脚本 —— 
1. **只跑一次**，输出要看全就 `> out.txt 2>&1` 再 `head`/`tail` 那个文件，**别重跑命令**；
2. 能做幂等就做幂等（写前先断言目标 ID 未占用，占用则退出）；
3. 跑完立刻用「按组/按段计数」校验落地行数是否等于预期（我这次是 `awk '$2==组号' | wc -l` 才发现 40≠20）。
同族：本文「重要产物原子写」；[[reference_x3_reward_table_rules]] 的落盘后必跑全表校验。


---

## 追加坑：heredoc 里的 Windows 路径 `\06_` `\17_` 会被吃成**控制字符**，且 grep 报 "Binary file" 而不是报错（2026-09-18 实录，一轮连中 5 处）

**事故**：用 Bash heredoc 下发 python，往 md 里写路径 `KB\产出-数值设计\X3_挖孔搬运\06_AI包装素材\`。
转义层吃掉一层反斜杠后，python 源码里剩 `\06` = **八进制转义**，`chr(6)` 直接写进了文件。
`\0`→NUL、`\1`→0x01、`\4`→0x04、`\v`→0x0b 同理。前面的 `\产出` 这种反斜杠+中文没事（非法转义 python 原样保留），
**只有反斜杠后跟数字 0-7 或 v/a/b/f 才会中招**——所以同一行里有的段完好、有的段被吃，最容易漏看。

（同源前坑：08-18 `\a`、08-24 `\b`；本次是同一个转义层，后果从「字符没了」升级成「路径整段错但看不见」。）

**Why 难发现（三层）**：
1. python **不报错**，`\06` 是合法八进制转义，静默产出 1 个字节。
2. 写盘成功，脚本 `print` 一切正常，看起来像做完了。
3. 事后 `grep -n` 命中含 NUL 的文件时只回一行 **`Binary file xxx matches`**，看着像文件坏了，
   而不含 NUL 的（0x01/0x06）grep 照常输出，肉眼看路径像是"少了两位数字"。

**How to apply**：
- **往文件里写 Windows 路径，一律不用 heredoc**：先 `cat > /tmp/x.py <<'PY'` 只放**不含反斜杠**的逻辑，
  路径用 `os.path.join(...)` 或 `B = chr(92)` 拼；要写字面反斜杠就用占位符 `{\}` 再 `.replace("{\}", chr(92))`。
- **写完必查控制字符**（比 grep 内容更可靠的收口）：
  `python -c "import io;t=io.open(P,encoding='utf-8').read();print([hex(ord(c)) for c in set(t) if ord(c)<32 and c not in chr(10)+chr(13)+chr(9)])"`
  → 非空就是中招了。
- **修的时候别照数字补**：`\1`+`8_ROI` 还原成 `\18_ROI` 只需补 1 位，
  我第一轮按 `\18` 补成了 `\188_ROI`（多一位）。正确做法=**拿目录 `ls` 的真实文件名对着改**，改完逐条 `-f` 验存在。
- 同源：这坑和上面「`\\n` 被吃成真换行」是**同一个转义层**，只是后果从"格式乱"升级成"写进不可见字节"。

## ☠ 又踩：`\26` 被当成**八进制转义**吃掉，且顺手把 MEMORY.md 弄断一行（2026-09-20 实测，差点静默丢条目）

给 MEMORY.md 加钩子时，钩子里写了路径 `KB\产出-数值设计\X3_挖孔搬运\26_*.md`，结果：

- `\26` 在 Python 非 raw 串里是**八进制转义** ⇒ 落盘变成单个控制字符 `\x16`，路径里的 `26_` 直接消失。
- 同一次编辑还在行中间插进一个裸 `\r`，把索引的 DigKeys 那行**劈成两行**，并挤掉了相邻的「马戏节限时抢购」那一行。
- **两个后果都不报错**：脚本打印 `chars 24628 -> 24782 (+154)` 一切正常，我还自己核对了"钩子已加"。

### 为什么自查一度也没抓到
我拿 `newline=""` 读 CRLF 文件后逐行判控制字符，**每一行都报 `has_ctrl=True`**（那是行尾的 `\r`）
⇒ 真的那个 `\x16` 被淹在 178 个假阳性里。
**判控制字符要先剥掉行尾 `\r`/`\n`**，否则这个检查等于没有。

### 纪律（三条，都很便宜）
1. **往 md/索引里写 Windows 路径，一律别带反斜杠**：写成 `挖孔搬运KB目录 26_` 这种描述式，或用正斜杠。
   钩子的作用是"能找到"，不是"能复制粘贴"。断言 `assert "\\" not in hook` 比事后排查便宜得多。
2. **改 MEMORY.md 这类索引文件，改完必做「集合对账」**：
   把改前备份和改后文件都按行读成 set，列出 `only_old` / `only_new`，
   逐条解释每一条差异（本次 old_only=3 / new_only=1，正好对上"两个碎片合成一行"+"被挤掉的那行"）。
   **只看总字符数变化对不上号**——我那次 +154 看着完全合理。
3. **CRLF 文件要么整篇按 CRLF 写回，要么别按行拼**。混进一个裸 `\n` 就会让后续按行编辑错位。

相关：[[reference_memory_index_archive]] · [[feedback_new_tool_announce]]

## 🔴 判据修正：扫「<32 控制字符」抓不到八进制吞字（2026-09-21 同一天连踩两次）

本文原来写「写完必扫 <32 字节」——**不够**。真实事故是 python 普通字符串里的
`...KB\产出-补发邮件\X3\2026-09-21_...`：`\20` 被当**八进制转义**吃成 `\x82`(=130)，路径静默变成 `X3\x826-09-21_...`。**130 > 32，`ord(c)<32` 的扫描全绿放行。**

✅ **正确判据 = 扫 `0x7f <= ord(c) < 0xa0`**（C1 控制区，正常中英文/标点都不落在这）：
```python
bad=[(i,hex(ord(c))) for i,c in enumerate(s) if 0x7f<=ord(c)<0xa0]
```
两条一起扫最稳：`ord(c)<32 and c not in '

	'` ∪ `0x7f<=ord(c)<0xa0`。

☠ **根治办法：写 Windows 路径一律用正斜杠** `KB/产出-补发邮件/X3/2026-...`，
或整段用 raw 串。别指望 `\` 写对——在多层 bash heredoc → python 字符串里很容易只剩一层。

☠ **另一个同源坑：heredoc 里别塞含 `'''`/`"""` 的 python 源码**（2026-09-21 实测
`cat > x.py <<'PYEOF'` 写一个带 `r'''docstring'''` 的脚本 → bash 报
`unexpected EOF while looking for matching '`）。**写脚本文件一律用 Write 工具，别用 heredoc。**

## 2026-09-22 实例：heredoc 写 `\n` → 落盘成真换行，整个 .py 报 SyntaxError

`KB\方法论\tools\trino_q.py:111` 的 `sys.stderr.write("[WARN] 行数达 --limit(%d)，可能被静默截断\n" % a.limit)`
落盘后 `\n` 变成了**真换行**，字符串跨两行 ⇒ `SyntaxError: unterminated string literal`，
整个模块 import 不了，连带 `x3_server_merge_detect.py` 报 `[FAIL] 查询失败`（错误信息里才露出真因）。

- **诊断**：`sed -n '105,118p' <file> | cat -A` 看行尾；或直接 `py_compile.compile(path, doraise=True)`。
- **修的时候又踩一次**：用 `python - <<'PYEOF'` 写修复脚本，脚本里的 `'\\n'` 仍被吃掉；
  而且文件是 **CRLF**，按 `\n` split 会在每行尾留下真 `\r`，合并行时把 `\r` 也并了进去 ⇒ 修了等于没修。
- ✅ **正解**：这种「改一处字面量」的活直接用 **Edit 工具**做精确字符串替换，别绕 bash heredoc。
- ✅ **收口判据**：改完必须 `py_compile` 验一次；顺手对同目录全部 .py 扫一遍（本次扫了 60+ 个，无第二处）。

---

## ☠ 2026-09-22 新坑：Windows 下 `subprocess(shell=True)` 会把 git ref 的 `^` 吃掉

写跨 ref 比对脚本时踩到：`sh('git archive ... %s' % ref, shell=True)` 传 `<sha>^`（父提交），
**cmd.exe 把 `^` 当转义字符**，`^` 被静默去掉 ⇒ 解出来的是 `<sha>` 本身。
两个 ref 因此解成同一份，**差异恒为 0，全程零报错** —— 极易误判成"两边一样，没问题"。

✅ 解法：调 git 一律 `shell=False` + 参数列表 `['git','archive','--format=tar','-o',tar,ref,prefix]`。
✅ 自检：跨 ref 比对写完后，**先拿一个已知有差异的 ref 对跑一遍**（比如自己刚提交的 `<sha>^` vs `<sha>`），
   数字对得上 numstat 才敢用它下"没差异"的结论。本次就是靠这一步才发现工具是坏的。

同族：`tar -xf` 走 shell 时失败不抛错（我没检 returncode，解出 0 个文件还一路往下跑）
⇒ 解压改用 python `tarfile`，别依赖外部 tar。

工具已固化：`KB\方法论\tools\x3_tsv_tree_diff.py`（见 [[reference_x3_kb_tools_catalog]]）。
- 2026-09-23 又踩一次：在普通 Python 字符串里写 `...20260923\fig_...`，`\f` 变成了换页符（0x0C），memory 里的路径就被写坏了。**带反斜杠的路径一律用 raw 串或 `chr(92)` 拼**，写完用 `s.count(chr(12))` 扫一遍。
- 2026-09-23 又一坑：在 bash 双引号里跑 `python -c "..."`，字符串里的反引号会被 bash 当成命令替换执行，内容被吃掉（memory 路径又被写坏一次）。**含反引号/反斜杠的文本改动，一律写成 .py 文件、用 `<<'EOF'` 带引号的 heredoc 再运行**。

- 2026-10-08 再犯：用 bash heredoc 跑 python，往 .py 源码里写 Windows 路径 → `\b`/`\A` 被当转义（`\b` 变退格、`\A` 报 SyntaxWarning）。修法：python 里拼路径用 `chr(92)`，或改用 Write/Edit 工具；重跑生成器加 `python -W error::SyntaxWarning` 让它直接报错。
- 10-08 第三次：看板生成器 build_board.py 的 prompt 字符串里写 Windows 路径又触发 `\X` 转义（`-W error::SyntaxWarning` 当场拦住，没写坏产物）。规则：**生成器里给 prompt 的路径一律写正斜杠**（C:/ADHD_agent/...），Windows 和 Claude 都认。
- 10-08 第四次（heredoc 里 python 三引号长文本含 KB 反斜杠路径）。**根治写法**：长中文段落先用 Write 工具写到 scratchpad 的 .md，再用 python 读进来拼接；heredoc 里只放短逻辑，不放路径文本。

## 坑三：Windows python 输出的文件被 bash `while read` 读，末字段带 `\r`（2026-10-13）
python print 到文件在 Windows 是 CRLF ⇒ `IFS=$'\t' read a b last` 里 `$last` 实为 `True\r`，`[ "$last" = True ]` 恒假，静默跳过（万圣榜单 27 行末列自引用没改上，靠抽查才发现）。
**How to apply:** 喂给 bash 循环前先 `tr -d '\r' < plan.txt`，或 python 写文件时 `open(p, "w", newline="\n")`。
- 2026-11-02：在 Bash 工具里用 heredoc 喂 python 去改另一个 .py，替换串里写的 `\n` 落盘成了真换行（f-string 被截断，py_compile 报 unterminated）⇒ 生成代码里要的反斜杠用 `chr(92)` 拼，改完必 `py_compile`

- 2026-11-10 又踩: Bash工具里用python字符串写含反斜杠路径(如 互动QTE_20261106 后接 \00_摸底)时, 反斜杠+00 被解释成 NUL 字符, 文件变 Binary(grep 报 Binary file matches)。**写含路径的 md 一律用 Write/Edit 工具; 非用脚本时反斜杠写 chr(92)**; 写完用 python 数 bytes([0]) 检查 NUL（☠bash 里 `grep -c $'\x00'` 无效=空模式匹配全部行）。另：python -c 用双引号包时正文里的反引号会被 bash 当命令替换吃掉 ⇒ 正文含反引号必须用 Write/Edit。

- 2026-11-11 ☠Git Bash 里 `git sparse-checkout set --no-cone '/server/...'` 以 `/` 开头的规则会被 MSYS 改写成 `C:/Program Files/Git/server/...`（静默，checkout 出空目录）⇒ 前面加 `export MSYS_NO_PATHCONV=1`，设完 `git sparse-checkout list` 复核。


- ☠`python -I` 会忽略所有 PYTHON* 环境变量(含 PYTHONIOENCODING/PYTHONUTF8)⇒Windows 下中文 print 走 GBK 乱码;要输出中文就 io.open(...,"w",encoding="utf-8") 写文件再读(2026-11-17)。
- ☠X3 tsv 行尾**逐行混合**：表头/类型等前几行是 LF，数据行是 CRLF（Pack/ChainPack/Reward/Text 等 11-17 实证）；按 
 整体 split 会找不到表头。脚本改 tsv 要按 
 切、每行自己记 ，新插行跟模板行同尾；改完用「HEAD 与现在的 CR 行数差=新增行数」验。范例脚本=`KB\产出-数值设计\X3_11月黑五节日\第3包_20261030\老虎机正式数值_20261104	ools\slot_edit_v2_20261117.py`。
- 2026-11-18 补：别的窗口写的 `..\01_xxx` 被吃成 `..`+\x01（显示成 `.._xxx`），Edit 工具匹配不上。修中文路径文件用 PowerShell `[IO.File]::ReadAllText/WriteAllText`+`$s.Replace("..$([char]1)","..\01")`；Git Bash 下 python 读写中文路径的 heredoc/glob 改写这次没落盘，别信它打印的计数，改完用 Read 复核。
- 2026-11-30 补：media-worker 回填 x3-media task json 的 `saved_to` 时，`\101709`/`\104009` 被当八进制转义成 `A`/`D`（`v1A709_...`），文件实际在正确位置、只是 json 坏了→下游 cv2 读失败。修法=按 params.output_dir+output_filename 重算写正斜杠，并全量扫控制字符/`\[0-7]`/文件不存在；工具范例 `KB\产出-数值设计\X3_12月圣诞节\英雄换装_圣诞皮肤规划_20261125\区分度改稿_20261126\gpt优化_sbs_20261126\_补齐与进包_20261130\A_俱乐部\fix_task_paths.py`。凡是数字开头的目录名（皮肤号/日期）进 json 都要正斜杠。

- **2026-12-01 再踩**：heredoc 里给 md 写 Windows 路径，双写反斜杠也没用（Bash 工具先吃一层，`drafts`+反斜杠+`20261201` 被解析成八进制字符，产物乱码）。heredoc 内路径一律 `chr(92).join([...])` 拼，或者用 Write 工具落盘；写完 grep 回读核一遍。
