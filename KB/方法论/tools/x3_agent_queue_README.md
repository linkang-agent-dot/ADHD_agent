# X3 多 Agent 排队、路径防撞锁与监控看板（`x3_agent_queue.py`）

> 适用运行时：**Claude Code / Codex / Agy (Gemini)** 全三端通用。
> 目标：把「谁在改哪块文件、谁在用 Unity / 3080 服、谁在排队等哪一块」收口到同一张带原子锁的队列真源里，**防止多窗口改同一文件撞车、抢 Unity 崩溃、互相覆盖产出**。

## 核心文件
- 工具脚本：`C:\ADHD_agent\KB\方法论\tools\x3_agent_queue.py`
- 队列真源：`C:\ADHD_agent\KB\方法论\多模型协同\agent_queue_state.json`（禁止手改；写前自动 `.lock` 原子锁 + 备份）
- 实时看板（本地）：`C:\ADHD_agent\KB\方法论\多模型协同\agent_queue_board.html`（单文件，每 15s 自动刷新）
- 实时看板（内网在线 Demo，需登录内网账号）：`https://demo.tap4fun.com/x3-agent-queue-board_20261208/`（每次 `board` / `acquire` / `release` / `dequeue` / `reclaim` / `watch` 变更时**自动同步推送**，断网时静默跳过不阻塞本地锁；测试可用 `--no-demo-sync` 关闭）
- 兼容旧表：对 `unity` 资源自动联动读写 `共享Unity_20261102.json`（`x3_unity_lease.py`），新旧调用方绝不撞车。

## 资源类型与防撞规则

| `--resource` | 模式 | 规则 |
|---|---|---|
| `unity` | 独占 | 同一时间只允许 1 个 Agent 操作 `C:\x3-project\client` Unity Editor；自动同步旧 Unity 租约表 |
| `server3080` | 独占 | 同一时间只允许 1 个 Agent 重启/热更本地 3080 GameServer |
| `main_repo` | **路径级并发** | 传 `--paths "dirA,fileB"`：路径前缀不重叠（非相同、非父子目录）→ **允许并行**；重叠或省略 `--paths` → **自动冲突返回 exit 2 并排队** |
| `gdconfig:<branch>` / `kb:<subpath>` / 自定义 | 路径级/独占 | 省略 `--paths` 为独占；带 `--paths` 按路径前缀判重 |

## 三端统一标准流程（开工 → 续期 → 交棒）

```powershell
# 1. 开工前先看看板（只读，同时刷新 HTML 看板）
python C:\ADHD_agent\KB\方法论\tools\x3_agent_queue.py board

# 2. 改主仓代码/资源前：按路径申请防撞锁（重叠则自动入队返回 exit 2）
python C:\ADHD_agent\KB\方法论\tools\x3_agent_queue.py acquire `
  --who claude_e7 --runtime claude --resource main_repo `
  --paths "client/Assets/Scripts/UI/CollectCard,server/GameServer.Hotfix/CollectCard" `
  --why "S1集卡册弹窗修改" --auto-queue

# 3. 用 Unity / 3080 前：申请独占锁（冲突就用 wait 排队等轮到自己自动拿锁）
python C:\ADHD_agent\KB\方法论\tools\x3_agent_queue.py acquire `
  --who codex_s1_r3 --runtime codex --resource unity --why "R3实机录屏" --auto-queue

# 若已被占用想自动排队等到空闲再拿锁：
python C:\ADHD_agent\KB\方法论\tools\x3_agent_queue.py wait `
  --who agy_verify --runtime agy --resource unity --why "复验截图" --timeout 1800 --poll 15

# 4. 长任务每 10~15 分钟续一次心跳（防 15m 静默预警）
python C:\ADHD_agent\KB\方法论\tools\x3_agent_queue.py heartbeat --who codex_s1_r3 --resource all --note "录屏中"

# 5. 收工立刻释放（输出里会提示下一个被解阻的排队者）
python C:\ADHD_agent\KB\方法论\tools\x3_agent_queue.py release --who codex_s1_r3 --resource all --note "已完成R3验收"
```

## 监控与挂死回收

- **开常驻监控终端（可选）**：每 15 秒刷新 `agent_queue_board.html`，状态变化时在控制台打印提醒：
  ```powershell
  python C:\ADHD_agent\KB\方法论\tools\x3_agent_queue.py watch --interval 15
  ```
- **挂死三步回收（>6h 或确认进程已死，仅 leader 可执行）**：
  ```powershell
  python C:\ADHD_agent\KB\方法论\tools\x3_agent_queue.py reclaim --resource unity --target <卡死who> --who leader --force --reason "进程已死确认回收"
  ```

## 退出码与输出协议
- 所有子命令最后一行均输出 `RESULT: {json}`。
- `0` = 成功 / 空闲 / 无冲突；`1` = 参数或权限错误；`2` = 冲突 / 被占用 / 已入队；`3` = 锁文件或环境异常。
