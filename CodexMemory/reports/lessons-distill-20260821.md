# LESSONS 周蒸馏报告 — 2026-08-21

窗口：2026-08-15 ~ 2026-08-21（REPEAT_LOG 第 1-758 行内），共 443 条再犯（lesson 65 / lint 29 / errata 349）。

## 本周高频 TOP（合并后周计数）

| 排名 | 规则 | 周再犯 | 累计 |
|---|---|---|---|
| 1 | PS foreach(){} 接管道 | 39（lint 拦 26） | ×78 |
| 2 | 复合命令退出码陷阱 | 29 | ×69+ |
| 3 | 跨层引号/转义 | 28 | ×48+ |
| 4 | 未验证路径直接用 | 26 | ×47+ |
| 5 | ImageMagick 误用（新晋规则） | 14 | ×16 |
| 6 | jolt_verify/hook 类短超时 | 12 | ×22 |
| 7 | X3 worktree junction/env 骨架（新晋） | 11 | ×13 |
| 8 | 猜 CLI 接口签名（含 client.py） | 10 | ×16 |
| 9 | TSV 解析/diff --check 假警报 | 10 | ×14 |

## 本周动作

1. **规则卡计数合并**：全部 lesson+lint 命中并入对应规则行；errata 再犯按主题映射到规则行（明细留在原 errata 文件 + REPEAT_LOG）。
2. **新晋 6 条规则**：ImageMagick 探测、GitLab token 先核验、ExportTable exit0 假绿灯、X3 commit-msg 格式、X3 worktree 骨架（MakeLink/ALLUSERSPROFILE/Mono csc）、call_grfal 模型别名≠tool（并入原 call_grfal 行）。卡片现 86 行（限 100）。
3. **硬拦截升级 2 条**（周再犯≥3 且可正则化，已加进 cmd_lint_gate.py 并 6/6 冒烟通过）：
   - `magick-not-installed`：拦 magick identify/convert 等实际调用，放行 Get-Command 探测；
   - `clientpy-fake-iface`：拦 client.py console/status 假子命令和 eval --expr 假参数。
4. **checkpoint 机制修正**：REPEAT_LOG 条目只有日期无时刻，按日期切窗口会漏当天晚间条目——checkpoint 改记 `merged_through_line=758`，下次蒸馏从第 759 行起。

## 升级候选（周再犯≥3 但语义型、无法正则拦截，仅提示层面）

退出码陷阱(29)、跨层引号(28)、路径未验证(26)、长超时(12)、UI原子资产(6)、dev直推绕行(5，已有 gate 仍 5 次 lesson 命中——多为非 push 命令形态，观察下周)、push远端核验(4)。

## 未晋升但值得观察的 errata（周 2-3 次）

gdconfig 脏子模块挡提交(3)、skill 递归删除被策略拦(3)、X3 多语言 TSV 合并后导表成功但语义损坏(2)、Seedance 结构参考图颜色压过文本禁色(2)、Git LFS 指针误判成远端内容(2)。下周任一破 3 即提炼进卡。

## 备注

- 上周(08-14)checkpoint 为 16:15:12，本周窗口从 08-15 起——08-14 晚间若有少量条目属两周都未合并的缝隙损失，量级 ≤10，已由 line-offset 机制杜绝后患。
- 蒸馏过程 gate 冒烟测试产生的 3 条 lint 记录已从 REPEAT_LOG 清除，不计入任何计数。
