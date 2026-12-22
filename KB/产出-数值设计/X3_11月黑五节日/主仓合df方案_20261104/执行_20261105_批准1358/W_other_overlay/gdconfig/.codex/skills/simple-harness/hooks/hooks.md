# Hooks 说明

## hooks.json 中的事件名双写

`hooks.json` 同时定义了 `SessionStart`（大写 S）和 `sessionStart`（小写 s）两个事件：

- `SessionStart` — Claude Code 使用的事件名
- `sessionStart` — Cursor 使用的事件名

两者指向同一个 hook 脚本，这是为了兼容不同 IDE 插件系统的事件命名约定。
请勿删除任何一个，否则会导致对应 IDE 中 hook 不触发。

## hooks.json 中的路径引号

命令路径使用转义双引号 `\"...\"`（而非单引号），因为：
- Windows cmd.exe 不识别单引号作为路径引用符
- bash/zsh 中双引号同样有效
- `${CLAUDE_PLUGIN_ROOT}` 由 IDE 插件系统在执行前展开，双引号确保展开后路径含空格时不断裂

## 纯 Python hook fallback

`sessionStart` 事件中包含两个 hook：
1. 主路径：通过 `run-hook.cmd` → bash → Python（跨平台 polyglot）
2. Fallback：直接调用 `python mission_state.py hook`（Windows 上 bash 不可用时的备选）

两个 hook 都会执行，但 mission_state.py 的 hook 子命令是幂等的（检测到无活跃任务时 exit 1 静默退出），
所以即使两个都成功也不会重复输出。

## run-hook.cmd

跨平台 polyglot 脚本（batch + bash 合体），与 reverse-design / git-smart-merge 共用同一份：
- Windows: cmd.exe 执行 batch 部分，设置 `chcp 65001` 确保 UTF-8 输出，查找 Git for Windows 的 bash 来运行 hook
  - 依次尝试：标准安装路径 → `where git` 反推安装目录 → PATH 上的 bash
- Unix/macOS: shell 直接执行 bash 部分

## session-start

SessionStart hook 入口脚本，检查是否有未完成的长任务。
Python 检测逻辑：Windows 优先 `python`（排除 Microsoft Store stub），Unix 优先 `python3`。
JSON 转义使用 Python 的 `json.dumps()` 确保 Unicode 控制字符等边界情况正确处理。

## mission_state.py

状态管理脚本，4 个子命令：

| 子命令 | 用途 | exit 0 | exit 1 | exit 2 |
|--------|------|--------|--------|--------|
| hook | IDE SessionStart 入口 | 有活跃任务（stdout 输出恢复文本） | 无活跃任务 | — |
| check | CLI 检查 | 有活跃任务（stdout 输出 JSON） | 无活跃任务 | — |
| create | 创建活跃任务标记 | 成功 | — | 参数错误 |
| clear | 清除活跃任务标记 | 成功 | — | — |

### 状态文件位置

`.git/simple-harness/active_mission.json`（支持 worktree：自动解析 `.git` 文件指向的实际 git 目录）

### Fallback 机制

当 `active_mission.json` 不存在时（例如 Phase 1-3 崩溃，orchestrator 还未调用 `mission_state.py create`），
hook 会 fallback 检查 `.simple-harness/mission.json`：
- 如果存在且 phase 不是 `DONE`/`INIT`，构造恢复数据并输出提示
- 这确保了即使 hook 状态文件丢失，只要 mission.json 存在就能提示恢复

### 过期策略

状态文件超过 90 天自动清理（hook/check 读取时检查 create_time）。

### agent 调用示例

```bash
# 创建标记（Phase 4 开始时由 orchestrator 调用）
python <skill-path>/hooks/mission_state.py create \
  --mission-dir .simple-harness \
  --phase EXECUTING \
  --incomplete-count 5 \
  --git-dir <repo_dir>

# 清除标记（任务全部完成后由 orchestrator 调用）
python <skill-path>/hooks/mission_state.py clear --git-dir <repo_dir>

# 手动检查
python <skill-path>/hooks/mission_state.py check --git-dir <repo_dir>
```
