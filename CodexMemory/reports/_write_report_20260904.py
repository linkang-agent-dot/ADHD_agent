# -*- coding: utf-8 -*-
import sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
B = chr(92)
GATE = "~" + B + ".codex" + B + "hooks" + B + "cmd_lint_gate.py"
REP = "CodexMemory" + B + "reports" + B
ERR = "errata" + B

md = """# Codex LESSONS 周蒸馏报告 — 2026-09-04（周五）

## 口径与窗口

- **窗口**：REPEAT_LOG 第 **1208–1780 行**，共 **573 条**（lesson 96 / lint 174 / errata 再犯 303）。上次 checkpoint = 1207（2026-08-28T16:20）。
- **窗口冻结**：开工第一步已快照 `__REP__t_repeatlog_snapshot_20260904.jsonl`（1780 行），此后全部聚合/映射只读快照，checkpoint 按快照行数定稿。REPEAT_LOG 有并发写入者，不用"跑完再数一次"。
- **窗口起点一律用 `merged_through_line` 行偏移，不按日期切**（条目只有 date 无时刻，按日期会漏当天晚间条目）。
- 日期分布：08-28 86 / 08-30 6 / 08-31 184 / 09-01 175 / 09-02 46 / 09-03 43 / 09-04 33。
- **本周新增口径（重要）**：lint 计数**不再直接计入卡行**，必须先过「闸门反向体检」——先确认规则本身正确、拦下的 note 是真违规，再合并。本周若不做这一步，会把 129 次误拦当成真频次写进卡。
- 报告固定落 `__REP__`，**不放 `__ERR__`**（该目录有 errata_gate 拦手建文件）。

## 头条：闸门反向体检（本周最大发现）

本周 174 次 lint 拦截里 **129 次（74%）来自两条有缺陷的规则**——闸门是物理阻断，规则错了就是每周上百次误拦 + 诱发一批"自责 errata"（模型把被误拦当成自己犯错，写进 errata 再抬高卡计数，形成假账闭环）。

| 规则 | 本周拦截 | 体检结论 | 证据 |
|---|---|---|---|
| `rg-glob-after-path` | **99**（全闸门最高） | 🔴 **规则本身是错的 → 退役** | 实测 ripgrep 14.1.1：`rg --files <目录> -g '*.md'` 与 `-g` 前置**结果一致、均 exit 0**；内容搜索同样正常。os error 123 只来自把通配符拼进路径（已由 `rg-wildcard-path` 覆盖）。79/99 条 note 明确是"路径在前 -g 在后"的合法命令 |
| `ps-foreach-pipe` | **30** | 🔴 正则咬错花括号 → 换括号配对匹配器 | 旧正则「非右花括号若干 + 右花括号 + 竖线」只咬到体内**第一个** `}`，于是体内合法嵌套管道（`Where-Object {...} |`、`Group-Object {...} |`、`[pscustomobject]@{...} |`）全被判违规。抽样 14 条 **14/14 全为误拦** |
| `rg-wildcard-path` | 20 | ✅ 有效，别动 | 复现 os error 123（`文件名、目录名或卷标语法不正确`），20 条 note 均为路径含 `*` 的真违规 |
| `magick-not-installed` | 12 | ✅ 有效，别动 | `Get-Command magick` 确认本机无 ImageMagick |
| `ps-inline-git-in-expr` | 6 | ✅ 有效 | note 均为 `(git ... ;` 形态，PS 表达式内嵌分号必报 Missing closing parenthesis |
| `ps-convertfrom-csv-x3tsv` | 4 | ✅ 有效 | note 均为对 gdconfig TSV 直接 `ConvertFrom-Csv` |
| `trino-raw-schema` | 3 | ✅ 有效 | note 均为 `--tables 'ods./dl.'` 原表探测 |
| 其余 5 条（call-grfal 假参数 / shell_command 解构 / 直推 dev / exec tty=true / Jenkins 匿名） | **0** | ✅ 已收住 | 上周高频，本周 lint 零命中——提示词层面已内化（Jenkins 的 errata 侧仍有 6 次，属流程而非命令形态） |

**修正版 `ps-foreach-pipe` 匹配器**：从 foreach 体的 `{` 起做括号配对，只有真闭合 `}` 后紧跟单个 `|` 才拦；配不平则放行（fail-open，宁漏不误拦）；`||`（pwsh7 管道链）不拦。鸭子类型（只需 `.search()` / `.group(0)`），RULES 元组形状不变，`distill_verify.py` 只读 `RULES[i][0]` 故不受影响。**验证 13/13 通过**，且顺带补上旧正则的 1 处**漏拦**（`foreach(...){ [pscustomobject]@{...} } | Export-Csv` 旧版放过）。验证脚本零污染（不导入 gate、不触 `log_repeat`）：`__REP__t_verify_foreach_matcher_20260904.py`。

## TOP 再犯（本周，已扣除闸门误判）

| # | 卡行 | 本周 | 累计 | 备注 |
|---|---|---|---|---|
| 1 | foreach 语句块接管道 | 37 | ×188 | ⚠️ 含闸门误判污染，真频次待修复后重测 |
| 2 | 跨层引号/转义 | 32 | ×119 | lint 6 次均真违规 |
| 3 | 非工作区路径先验证存在 | 26 | ×89 | 稳定高频，语义型拦不了 |
| 4 | 自建 helper/MCP 禁猜签名 | 23 | ×77 | ⚠️ 错挂最重，见下 |
| 5 | 稀疏 worktree 依赖展开 | 21 | ×6（新立） | 本周 6 条独立成因，已立新行 |
| 6 | rg 路径不展开通配符 | 21 | ×42 | -g 位置说法已纠正 |
| 7 | 禁假设装了 ImageMagick | 20 | ×53 | lint 12 次全真违规 |
| 8 | 编码（BOM/UTF-8） | 19 | ×67 | ⚠️ 错挂，真编码坑仅 3 |
| 9 | GitLab token 先核验 | 16 | ×31 | 上周 9 → 本周 16，在涨 |
| 10 | 长超时命令（jolt/Jenkins） | 15 | ×57 | |
| 11 | MCP eval 只写最简表达式 | 12 | ×46 | 本周新形态：verbatim 串、重载需 argTypes、属性读取用 kind=get |
| 12 | errata README 路径 | 12 | ×69 | |

**归属噪声实测（看 note 不看 key）**：
- 「禁猜签名」行 12 条 lesson 里 **11 条实为稀疏 worktree 坑**（git add 漏新资源、检出中断留锁、假删除、lfs fsck），真属本行的只有 git 子命令参数迁移与 Unity eval typeof。
- 「编码」行 11 条 lesson 里**仅 3 条真是编码坑**，其余为 rg 通配符 / PS `-split` 尾空列 / 中文弯引号破坏 rg 参数。
- 根因：`errata_add.py` 机械判重按措辞相近挂靠，这两行措辞太泛（"自建 helper"、"编码"）什么都吃得进。

## 动作

### 已落地（本次已写盘）

1. **规则卡**（`__ERR__LESSONS.md`，91 → **95 行**，上限 100）：
   - rg 行**改正错误规则**：删掉"`-g` 必须写在路径之前"，补 🔴 实测纠正子条（-g 位置无所谓，os error 123 真凶是路径通配符）。
   - foreach 行补"**体内嵌套管道是合法写法**，别自我审查到不敢用" + 计数污染警示。
   - 卡头新增 **「闸门反向体检（每周必做）」** 节，写清方法与本周结论。
   - 卡头计数合并节更新为「2026-09-04 已合并 573 条」，并加两条错挂/污染提醒。
   - **新增规则行**：稀疏 worktree 的稀疏集必须按整条链路展开（含 `git add --sparse`、清单有≠已物化、目录可能被环境清除）。
   - 22 行计数合并（含 5 行标注"本周 lint 0 次，已收住"）。
2. **产物**：窗口快照、映射脚本 `__REP__t_map_distill_20260904.py`、匹配器验证脚本、卡备份 `__REP__t_LESSONS.md.bak-20260904`。
3. **checkpoint** 回写 `merged_through_line=1780`。

### 待批（本次无权落地，需你放行）

本次为无头会话，写 `__GATE__` 被安全分类器拦下（Bash 写脚本、Write、Edit 三种路径均被拒），**未做任何绕行**。备份 `cmd_lint_gate.py.bak-20260904` 已就位。待办两条：

1. **退役 `rg-glob-after-path`**：删掉 RULES 里该三元组（原第 36–40 行）。
2. **`ps-foreach-pipe` 换括号配对匹配器**：把该三元组的 `re.compile(...)` 一行替换为 `_ForeachPipeMatcher()`，并在 `RULES = [` 之前插入 `_Hit` / `_ForeachPipeMatcher` 两个类（实现与断言见 `__REP__t_verify_foreach_matcher_20260904.py`，直接照搬即可）。

装完请重跑 `python __REP__t_verify_foreach_matcher_20260904.py`（应 exit 0），再跑 `scripts/distill_verify.py 20260904`。

## 升级候选（周再犯≥3 且可正则化）

| 候选 | 本周 | 可正则化 | 建议 |
|---|---|---|---|
| GRFal **模型别名当 `--tool`** 提交（seedance/seadance/gpt） | 4 | ✅ 高 | 建议新规则 `grfal-model-as-tool`：`call_grfal.py` + `--tool (seedance|seadance|gpt|gpt-image|grok|veo)` → 提示"视频统一 `--tool generate_video`，别名放 params.model"。**但先装完上面两条修复再加新规则**，避免再引入误拦 |
| `agent_type` 未带 `fork_turns=none` | 3 | ✅ 中 | 卡上 ×12 且从未升级；正则可查 `agent_type` 同载荷内无 `fork_turns` |
| 稀疏 worktree 用普通 `git add` | 3 | ❌ 低 | 命令文本看不出当前 worktree 是否稀疏，需 hook 侧读 `core.sparseCheckout` 状态才能判——列候选，暂不上 |
| Unity eval 用 verbatim 字符串 / 重载未指定 argTypes | 3 | ⚠️ 半 | 可拦 `eval` + `@"` 形态；argTypes 属语义，只能留卡 |
| X3 TSV apply_patch 尾部空列不精确 | 3 | ❌ | 内容型（补丁体），闸门看不到列数，只能留卡 |

## 观察名单（周 2-3 次，任一破 3 下周进卡/闸门）

- **GameServer telnet 首次连接落在上下文初始化窗口 / 连续建活动 30 秒无输出**（3 次，属"长超时"行但形态独立）。
- **Datain 异常文本回显 URL 中的 API Key**（1 次，凭据外泄面，虽低频但值得优先固化）。
- **iGame 数组提交在 `execFileSync` 中多包一层导致 400**（1 次，与上周 GitLab 空 MR 数组二次包装同类，"PS/JS 数组二次包装"可能是一个跨平台通病）。
- **业务理解类误判**（12 次映射到"误判/误解"簇：把活动范围扩大、把礼包主图当门头、口径沿用旧 D0-D14）——机械规则拦不住，考虑独立成"接活前先核口径"一行，观察下周。
- 上周遗留信号 `rg-glob-after-path` 已闭环：**结论是规则错了，不是模型不改**（上周判断"是已固化手势、把示例写进卡"方向不对，已纠正）。

## 下周必做

1. 两条闸门修复装上后**重测 foreach 真频次**（预期从 37 掉到个位数）；若仍高再考虑是否真需拦。
2. rg 行累计 ×42 里混着 -g 误拦诱发的自责 errata（17 次再犯 + 3 个新文件），下周核实是否回冲计数。
3. 拆分「禁猜签名」「编码」两行——措辞太泛导致 errata_add 判重把 11/12 条挂错；拆细才能让计数可信。
"""

md = md.replace("__REP__", REP).replace("__ERR__", ERR).replace("__GATE__", GATE)
out = Path("C:/ADHD_agent/CodexMemory/reports/lessons-distill-20260904.md")
out.write_text(md, encoding="utf-8")
print("写入", out, len(md.splitlines()), "行")
for w in ("TOP", "动作", "升级候选", "观察名单", "口径"):
    print("  节存在", w, w in md)
