# Codex LESSONS 周蒸馏报告 — 2026-12-11

## 口径与窗口

- 窗口：REPEAT_LOG 第 4032-4237 行，共 206 条（lesson 38 / lint 97 / errata 71）。上周 106 条。按天：12-04（上周定稿后）25、12-05 1、12-06 0、12-07 38、12-08 67、12-09 23、12-10 27、12-11 25（截至 16:00）。
- 快照：`reports\_repeatlog_snapshot_20261211.jsonl`（开工时冻结，4237 行），全程只读快照。
- 归行口径：看 note 不看 key；同日同 note 去重 2 条；lint 先过闸门体检再计。分桶用 `scripts\note_bucket.py`，107 条非 lint 条目逐条人工归行。
- 卡在两次蒸馏之间被手改一处：12-08 11:03 把「共享 Unity 只有一个」行升级成「多 Agent 统一排队防撞 + 共享 Unity 只有一个」（行数不变，仍 100 行）。手改内容原样保留。蒸馏前备份：`reports\_LESSONS.md.bak-20261211`、`cmd_lint_gate.py.bak-20261211`、`reports\_checkpoint.bak-20261211`。

## 头条

1. **闸门补丁第 98 天未落地**。md5 仍是 90c1f1d0，与 09-04 起的十五份备份一致。本周 97 次 lint 里 94 次是误拦（`rg-glob-after-path` 84、`ps-foreach-pipe` 10），误拦率 97%，十四周累计 642 次。`rg-glob-after-path` 的 84 次是 09-04 那周 99 次之后的单周最高。待批补丁已滚动为 `scripts\PENDING_GATE_PATCH_20261211.md`，最小止血仍是注释掉这两条三元组。
2. **`rg-wildcard-path` 漏拦连续第二周确认**。路径通配符真违规约 12 次，闸门只拦到 3 次；其余 9 条是 lesson/errata 写明「路径通配符没展开」或「os error 123」。于是出现一个反差：错的规则一周拦 84 次合法命令，对的规则漏掉四分之三的真违规。扩正则的方向已写进补丁文件横幅，等补丁落地后再做。
3. **Unity 域重载/进 Play 窗口期 13 条，本周全卡第一**（上周 5）。同质度很高：旧桥探针或读取在域重载后超时、脚本里写死的等待（75 秒、18 秒）短于真实重载时间、把超时当成编译失败。卡行已补一句「桥断开和探针超时是常态，等待按实测放宽，超时先读 Editor 日志」。按 README 第 3.5 步的口径，这类同质成簇应先查上游：建议人工看一下 DebugUtils / 录屏脚本里写死的等待时长。
4. **新增卡行「X3 Editor 实机验收用 QA 新号」**（8 条）：FastLogin 偏好不跨 Play、建号前 ServerID 未初始化、Quarantine 场景未退就发骰、UIBase 漏注册 Identifier。为腾位把两条 Jenkins 行合并。
5. `~\AGENTS.md` 在 12-08 被改过，但 8 处 `.Codex\` 死路径原样还在（第五次报）。该卡行本周仍为 0。

## 闸门逐条体检（13 条 RULES）

| 规则 | 本周命中 | 判定 | 依据 |
|---|---|---|---|
| `rg-glob-after-path` | 84 | **全部误拦** | 84/84 条 note 脚本逐条核过，路径段无通配符 |
| `ps-foreach-pipe` | 10 | **全部误拦** | 7 次管道在 foreach 体内的 if 体或 Where-Object 之后；第 4174、4175 行是 here-string 里的 C# foreach，不是 PowerShell；第 4035 行的竖线在字符串字面量里 |
| `rg-wildcard-path` | 3 | 真违规 | 第 4233 行路径是 UIActvRechargeSign*.cs；第 4044、4067 行 note 在 160 字符处截断，按当天同主题 lesson 判为真违规 |
| 其余 10 条 | 0 | 已收住 | call-grfal-fake-flag / js-destructure-shell / git-push-protected-dev / ps-convertfrom-csv-x3tsv / magick-not-installed / exec-tty-true / jenkins-anon-build / trino-raw-schema / ps-inline-git-in-expr / clientpy-fake-iface |

- 本周零自责条目。
- foreach 误拦里出现新形态：C# 代码里的 foreach 也被拦（2 次）。括号配对匹配器对它的行为没测过，补丁落地时建议加一条反向断言。
- 另一个 hook（GUI 实施门禁）相关条目 15 次（上周 8，再上周约 21）：只读的 Prefab 树导出、证据清单生成、inspection 报告命令被当成界面写入，以及子代理共用父会话台账。不计入卡。

## TOP 再犯（已扣除闸门误判与错挂，按 note 归行）

| 排名 | 卡行 | 本周 | 累计 | 备注 |
|---|---|---|---|---|
| 1 | Unity 重编/域重载窗口期 | 13 | ×103 | 见头条 3 |
| 2 | rg 路径通配符 | 约 12 | ×108 | 闸门只拦到 3 次，见头条 2 |
| 3 | 跨层引号/转义 | 10 | ×223 | 多层模板或批量替换脚本里反斜杠层数不对 5 |
| 4 | 非工作区路径先验证 | 9 | ×448 | DebugUtils bootstrap 工程根 2 |
| 4 | 读结构化产物先核形状 | 9 | ×85 | PowerShell 空数组被外层包装误算成一条 3，已写进卡行 |
| 6 | QA 新号实机验收（新行） | 8 | ×8 | 见头条 4 |
| 7 | 稀疏 worktree 链路 | 5 | ×92 | `--no-cone` 2（四周共 11） |
| 8 | 排队防撞 / 共享 Unity | 3 | — | 逗号组合 resource 只生成伪锁 2，已写进卡行 |

真实信号合计约 77 条进卡（非 lint 107 条，扣 GUI 门禁 15、观察名单和单次杂项约 14、rg 同事件双记 1；另加 3 次真违规 lint，其中 1 次与 lesson 双记）。作业量是上周的约 2 倍。

## 动作（本次已执行）

1. 卡：按上表更新 26 行的累计与本周说明。上周计数非零而本周为 0 的行（MCP eval、Datain、凭证遮蔽）已归零；离线编译行从 10 降到 1。
2. 「编码」行本周 12 条 lesson 有 10 条是 rg 路径通配符错挂、1 条是内联 Python 引号；只计 1 条真编码坑（BOM 编码名要写 utf-8-sig），其余按 note 归到 rg 行和跨层引号行。
3. 卡头：合并记录加 12-11 一条；补丁逾期改为第 98 天、十四周累计 642 次；补丁文件名指向 20261211；`rg-wildcard-path` 漏拦说明补上本周数字；foreach 行与 rg -g 行补上本周误拦数。
4. 12-08 手改的排队防撞行原文保留，行尾补一句「`--resource` 一次只传一个，逗号组合只生成伪锁」。原行尾「(11-27 再犯 1——交回后复用旧批复)」换成本周计数。
5. 三行补了规则正文（不只是加计数）：Unity 窗口期行、形状行（PowerShell 空数组包装）、rg 行（按文件名筛的正确写法）。
6. 新增一行「X3 Editor 实机验收用 QA 新号」，放在 Unity 窗口期行之后。
7. 为保持 100 行，把「jolt_verify / Jenkins 长超时」行（×57）并进「Jenkins 构建禁匿名直触」行（×9），合并后 ×66，两行原文都保留在合并行里。被并掉的原行：

   > - `jolt_verify` / Jenkins / 全历史查询 / checkout·fast-forward hook 类命令需要长超时（≥300s）+ 分段 wait，别用短超时杀掉验证进程；媒体轮询给检查调用留 ≥30s 网络余量。(×57；本周再犯 0)

8. README：「当前待批」节更新到 12-11（第 98 天、十四周 642 次、补丁文件名），第二、三项待人工补 12-11 复核。
9. 待批补丁滚动为 `scripts\PENDING_GATE_PATCH_20261211.md`（= 1204 版正文 + 本周横幅，横幅里写了扩 `rg-wildcard-path` 的方向和必须配的反向断言）。
10. checkpoint 写到第 4237 行；KB 周报两份已写。
11. 没有改闸门（无头会话无权限），没有改 AGENTS.md 和 awm skill 文档（不在本任务写盘范围，留给人工）。

## 升级候选（周再犯≥3 且可正则化）

空。缺陷规则未修期间不新增闸门。补丁落地后按优先级评估：

- 扩 `rg-wildcard-path` 覆盖相对路径和变量路径：上周约 4 次漏拦，本周约 9 次。升为首选。必须配反向断言（正则里的 `.*`、`\d*` 不能被当成路径通配符）。
- `git sparse-checkout add ... --no-cone`：四周 3 / 4 / 2 / 2 次，可正则化，误伤面小。

## 观察名单（周 2-3 次，任一破 3 下周进卡/闸门）

- Unity 原生对象不能用 `??` 判空（4220）：本周 1 次，与 11-02 的同 key errata 合计 2。
- Windows 上 PID 很快被回收，PID 还在不等于原服务还在（4157）：1 次。
- os.replace 不能跨卷发布资源（4052）：1 次。
- Unity Resources 场景贴图被 NPOT 导入缩放（4179）、batchmode 的 WaitForEndOfFrame 不能用于验收气泡定位（4230）：各 1 次。
- 上周观察项：Unity .meta 原样带入 0、用户已批准的删除被工具策略拒 0、录屏像素格式 0、动画曲线 0，全部未再出现。

## 下周必做

1. 第 0 步照旧：md5 比对。补丁若仍未落地，报告头条继续写逾期天数和累计误拦。
2. Unity 窗口期行若仍≥5，去读 DebugUtils skill 和录屏脚本，找写死的等待时长（75 秒、18 秒），把具体文件位置报给人工。
3. 新行「QA 新号实机验收」看是否继续；连续两周≥3 就查 x3-feature-test / x3-local-server 的 skill 文档有没有写这四条。
4. `rg-wildcard-path` 漏拦继续记数（两周 4、9）。
5. 调度 prompt 仍是 08-10 旧版（第 12 周），待人工改成指向 README。
