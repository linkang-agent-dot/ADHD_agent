# x3_unity_lease.py：单机共享 Unity 的看板和租约

参照《多机协作：别让 agent 排队》（x3dev）的 status / claim / release，裁成单机版：只有一个共享主仓 Unity（`C:\x3-project\client`），不做多机。
登记文件仍是 `KB\产出-数值设计\X3_11月黑五节日\海妖拼图_20261030\共享Unity_20261102.json`。工具只改 `current_owner / state / at / owner_last_update / lease`，并往 `history` 追加一条，其余历史字段原样保留。回写沿用原文件的缩进 1 和 CRLF，读出再写回逐字节一致，所以老窗口和 agy 的 prompt 照旧能读。

## 用法

```
python C:\ADHD_agent\KB\方法论\tools\x3_unity_lease.py status
python C:\ADHD_agent\KB\方法论\tools\x3_unity_lease.py claim   --who <窗口名> --why "<事由>" [--expect-free]
python C:\ADHD_agent\KB\方法论\tools\x3_unity_lease.py release --who <窗口名> [--receipt <还原回执路径>]
python C:\ADHD_agent\KB\方法论\tools\x3_unity_lease.py release --who leader --force --reason "<原因>"
```
通用参数（放在子命令前后都可以）：`--json-path`（默认是真登记文件，测试时指向副本）、`--baseline`（主仓 git status 基线条数，默认 128；2026-12-21 主仓升级到 df c9c843af6e6 后由 58 改，见 `项目工作台/pipeline/refs/主仓升级_20261221.md`）。

| 子命令 | 做什么 |
|---|---|
| `status` | 只读看板，每项都带采集时间：owner、state、占用时长（超过 6 小时标「疑似挂死」）；Unity 进程的 PID、启动时间和打开的工程；桥接 21891~21896 两次只读探活；isPlaying / isCompiling / isUpdating（拿不到就写 unknown）；主仓 git status 条数与基线对比，加上 HEAD 和分支；C/D/E 剩余空间（低于 5G 标出来） |
| `claim` | 先拿 `<json>.lock`（O_EXCL 原子创建，超过 5 分钟的残留锁自动清掉），在锁内读出 owner。owner 是 leader 或为空才写入，否则返回 2 并报出当前 owner。写之前自动备份成 `.bak_<时间>`，并复查文件在读取之后有没有被锁外的人手改过，改过就放弃写入、返回 3。`--expect-free` 会额外要求 state 为空闲、Unity 不在 Play 也不在编译 |
| `release` | 只有当前 owner 本人能还。还之前核对主仓 git status 条数是否等于基线，不等就拒绝并报出差值。`--force` 只允许 `--who leader` 用，而且必须写 `--reason`。还完 owner 回到 leader，state 改为空闲 |

每条子命令的最后一行都是 `RESULT: {json}`，包含 `ok / code / owner / at / evidence / msg` 这几个字段，agent 只读这一行就够了。

## 退出码

| 码 | 含义 | 该做什么 |
|---|---|---|
| 0 | 成功。对 status 来说表示空闲且环境正常 | 继续 |
| 1 | 失败：参数不对、不是 owner、git status 不等于基线 | 看 msg，修完再来 |
| 2 | 被占用，需要等。对 status 来说表示有人占着 | 等 owner 归还，或找 leader；别重复 claim |
| 3 | 环境异常：桥接不通、Unity 没开、git 失败、锁拿不到、登记文件被并发改写 | 报 leader，别硬上 |

## 约束
- 主仓只读：用 `git --no-optional-locks`，不刷新 index，不碰工作区。不启动也不关闭 Unity。
- 文件锁只能挡住同样用本工具的人；挡不住手改 json 的人，但写之前的复查能发现他们改过。所以**禁止再手改 json**。

## 后续可扩展（这次没做）
- `reclaim`：挂死回收三步。占用超过 6 小时才查；先确认没有 Unity 还在用这份工程；冻结登记后再复查一遍；旧登记移入存档，不删除。
- `snapshot` / `verify-restore`：统一的叠加前快照和还原后核对，Unity 自动改动的文件单列为 discarded。目前还是沿用各窗口自己的还原流程。

## 给派单模板直接粘贴：共享 Unity 使用规矩

```
【共享 Unity 使用规矩】
1. 开工前先看板：python C:\ADHD_agent\KB\方法论\tools\x3_unity_lease.py status
   最后一行 RESULT 的 code=0 才能继续；code=2 表示有人占用，停下等 leader；code=3 表示环境异常，报 leader。
2. 登记：python C:\ADHD_agent\KB\方法论\tools\x3_unity_lease.py claim --who <本窗口名> --why "<本单事由>"
   只有 RESULT ok=true 才算拿到。拿不到就停，禁止手改登记 json，禁止覆盖别人的 owner。
3. 用的过程中照旧：开工前备份要碰的原文（图集页要整份拷，不能只记 sha），只走 Bridge 后台操作，禁止 computer-use。
4. 归还：先把主仓逐字节还原，git status 回到基线 128 条，再执行
   python C:\ADHD_agent\KB\方法论\tools\x3_unity_lease.py release --who <本窗口名> --receipt <还原回执路径>
   RESULT ok=false 就按 msg 里列的差异继续还原，不许自己加 --force（--force 只有 leader 能用）。
5. 回报时贴 claim 和 release 两条 RESULT 行。
```
