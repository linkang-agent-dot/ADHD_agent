# Codex LESSONS 周蒸馏报告 — 2026-11-27

## 口径与窗口

- 窗口：REPEAT_LOG 第 3455-3925 行，共 471 条（lesson 147 / lint 68 / errata 256），日期 11-20 晚 ~ 11-27。上周 523 条。按天：11-20 108、11-21 61、11-22 20、11-23 67、11-24 83、11-25 81、11-26 34、11-27 17。
- 快照：`reports\_repeatlog_snapshot_20261127.jsonl`（开工时冻结，3925 行），全程只读快照。
- 归行口径：看 note 不看 key；同日同 note 的重复条目只计 1 次（本周去重 2 条）；lint 先过闸门体检再计。分桶用 `scripts\note_bucket.py`，path_guess / other 两个模糊桶逐条人工看过。带「约」的数是估计值，误差在 ±3 以内。
- 卡在两次蒸馏之间无人手改（mtime 仍是 11-20 16:07），蒸馏前备份在 `reports\_LESSONS.md.bak-20261127`。闸门当日备份 `cmd_lint_gate.py.bak-20261127` 已做，checkpoint 备份 `reports\_checkpoint.bak-20261127`。

## 头条

1. **闸门补丁第 84 天未落地**。md5 仍是 90c1f1d0，与 09-04 起的十三份备份一致。本周 68 次 lint 里 55 次是误拦（`rg-glob-after-path` 47、`ps-foreach-pipe` 8），误拦率 81%，十二周累计 513 次。待批补丁已滚动为 `scripts\PENDING_GATE_PATCH_20261127.md`，最小止血仍是注释掉这两条三元组。
2. **新坑：X3 离线编译 / 独立单测缺依赖，11-23 到 11-25 三天约 10 条**。包括独立测试缺 Framework 程序集、离线 csc 过滤 analyzer 误删源码生成器、清 obj 后 Hotfix 跳依赖构建缺引用和 apphost、纯规则模型放 Hotfix 触发 RA1007、跨 partial 迁移漏 using。卡上新增一行。
3. **AGENTS.md 死路径仍没改，但再犯从约 45 降到约 11**。` C:\Users\linkang\AGENTS.md` mtime 仍是 07-20。降幅应是卡上「直接换 .claude 再读、别写 lesson」这句起了作用，但 11-25 仍有 2 条，根治还是要人工改文件（第三次报）。
4. **AWM 参数坑基本收住**：12 次全在 11-20/21，11-22 起零再犯；上周的头号子坑 `--queue-timeout` 不带 `--wait` 本周 0 次。awm SKILL.md 11-25 有改动，但三条约束仍没写进去，建议仍补。

## 闸门逐条体检（13 条 RULES）

| 规则 | 本周命中 | 判定 | 依据 |
|---|---|---|---|
| `rg-glob-after-path` | 47 | **全部误拦** | 47/47 条 note 脚本逐条核过，路径段无通配符 |
| `ps-foreach-pipe` | 8 | **全部误拦** | 8/8 管道在 foreach 体内（if 体、Where-Object 或 @{...} 之后） |
| `rg-wildcard-path` | 13 | 真违规 | ` Shop*`、` PayServer*`、` Module\*`、` runtime\*.py`、` com.tfw.ui*` 等，都是 `*` 拼进路径尾 |
| 其余 10 条 | 0 | 已收住 | call-grfal-fake-flag / js-destructure-shell / git-push-protected-dev / ps-convertfrom-csv-x3tsv / magick-not-installed / exec-tty-true / jenkins-anon-build / trino-raw-schema / ps-inline-git-in-expr / clientpy-fake-iface |

- 本周零自责条目（3748 行 errata「Windows rg 通配符必须放 -g」对应的是 rg-wildcard 真违规，不算自责）。
- 上周疑点「call-grfal-fake-flag 在说明文字里命中」：本周 0 次 lint，关闭。
- 另一个 hook（GUI 实施门禁）误拦或流程摩擦约 21 次（上周约 15，再上周约 19）：只读检查导出、磁盘清理方案、评审报告、元数据只读脚本被当成改界面，子代理沿用父线程 ID，迁移后仍读旧路径。不计入卡，已列人工待办。

## TOP 再犯（已扣除闸门误判与错挂，按 note 归行）

| 排名 | 卡行 | 本周 | 累计 | 备注 |
|---|---|---|---|---|
| 1 | 非工作区路径先验证 | 约 90 | ×435 | 连续五周第一。压缩/恢复上下文后沿用摘要路径约 20、按命名猜源码目录约 12 |
| 2 | 读结构化产物先核形状 | 约 32 | ×74 | 异构交接记录缺字段 KeyError 约 12，比上周约 25 还多 |
| 3 | 稀疏 worktree | 19 | ×78 | `sparse-checkout add --no-cone` 4（上周 3） |
| 4 | 跨层引号/转义 | 约 18 | ×205 | 内联 Python 括号 4、JS 模板串嵌 Markdown 反引号 3 |
| 5 | Unity 重编/域重载窗口期 | 约 13 | ×85 | 未到终态就调用约 10 |
| 5 | rg 路径通配符 | 13 | ×91 | 闸门真拦截 |
| 7 | AWM CLI | 12 | ×57 | 全在 11-20/21 |
| 8 | AGENTS 死路径（memory 真源行） | 约 11 | ×131 | 见头条 3 |
| 9 | X3 离线编译依赖（新） | 约 10 | ×10 | 见头条 2 |
| 10 | apply_patch 前重读 | 9 | ×59 | 同一 patch 先删后加同路径 2 |
| 11 | GitLab MR/API | 8 | ×47 | WIP 标题≠Draft 4（新子坑），MR SHA 回读延迟 2 |
| 11 | 异步落盘/会话轮询 | 约 8 | ×33 | 轮询已结束的 exec 会话 4 |
| 11 | X3 TSV | 约 8 | ×87 | 主键规则 3（新子坑） |

真实信号合计约 390 条（非 lint 去重后 401 条，扣 GUI 门禁噪声约 21，加真违规 lint 13，再扣少量无法归行的一次性条目）。

## 动作（本次已执行）

1. 卡：按上表更新 24 行的累计与本周说明，其余行的周计数为 0。卡仍为 100 行。
2. 卡头：合并记录加 11-27 一条；补丁逾期改为第 84 天、十二周累计 513 次；补丁文件名指向 20261127；foreach 行与 rg -g 行补上本周误拦数。
3. 新增 1 行「X3 离线编译 / 独立单测先列全依赖再编」（×10）。
4. GitLab token 行扩成「GitLab MR/API」行：加上 WIP 标题≠Draft（本周 4 次）和 push 后 MR SHA 回读延迟（本周 2 + 上周观察名单 2，破 3）。
5. TSV 行补上主键规则子坑（Reward 同组 ID 连续、BP ` Group*100+Level`、纪念卡组合主键，共 3 次）。
6. 为保持 100 行，把两条 git 行合并为「git 参数语义禁凭印象」（新累计 ×13）。原文：

   > - **git 子命令参数禁跨命令迁移**（2026-09-25 从上行拆出）：`git restore` 无 `--sparse`，要用 `--ignore-skip-worktree-bits`；`git stash show` 不吃路径参数；`git lfs fetch` 不接裸分支名/不接 object id。(×7；本周再犯 0)

   > - **`git log --since` 只给纯日期会保留当前时分**（2026-11-06 新增）：`--since=2026-11-04` 实际是「11-04 的此刻」，当天更早的合并/提交全部漏扫，审计「0 次合并」= 假绿。写成 `--since='2026-11-04 00:00'`；0 结果先核扫描范围再判通过。(×6；本周再犯 1)

7. 待批补丁滚动为 `scripts\PENDING_GATE_PATCH_20261127.md`；README「当前待批」节同步，第二、三项待人工加上 11-27 复核结果。
8. checkpoint 写到第 3925 行；KB 周报两份已写。
9. 没有改闸门（无头会话无权限），没有改 AGENTS.md 和 awm skill 文档（不在本任务写盘范围，留给人工）。

## 升级候选（周再犯≥3 且可正则化）

空。缺陷规则未修期间不新增闸门。补丁落地后按优先级评估：

- `git sparse-checkout add ... --no-cone`：上周 3 次、本周 4 次，可正则化，误伤面小。首选。
- `awm ... --queue-timeout` 不带 `--wait`：本周 0 次，降级，先不加。

## 观察名单（周 2-3 次，任一破 3 下周进卡/闸门）

- Windows 文件句柄占用导致改名失败（Pillow 打开后改名、子文件句柄阻止父目录改名）：2 次（3486、3647 行）。
- Git LFS 指针与实体二进制直接比较误判：2 次（3672、3865 行）。
- X3 生产环境 iGame game_info categories 路由返回 404：2 次（3667、3698 行）。
- 已授权的缓存删除事务仍被工具策略拒绝：2 次（3629、3632 行）。
- 新 QA 号登录沿用 LoginFlag / 自动登录已前进还去找登录按钮：2 次（3815、3873 行）。
- 上周观察项：GitLab MR 异步回读破 3 已进卡；GIF 色板 0、CRL 离线 0、Blender 骨骼辅助网格 0。

## 下周必做

1. 第 0 步照旧：md5 比对。补丁若仍未落地，报告头条继续写逾期天数和累计误拦。
2. 看 AGENTS.md 是否已改；改了的话 memory 真源行应降到个位数以下，届时删掉行内的临时处理说明。
3. 看新增的 X3 离线编译行是否收住；若仍≥5，查 x3-local-server / x3-feature-test 的 skill 文档有没有写依赖清单。
4. 看 GUI 实施门禁误拦是否继续上升（三周 19→15→21）；继续上升就在报告头条单列。
5. 调度 prompt 仍是 08-10 旧版（第 10 周），待人工改成指向 README。
