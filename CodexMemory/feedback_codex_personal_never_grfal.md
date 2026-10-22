# Codex-personal 永久禁用 GRFal

## 不可变规则

普通 `codex` 窗口默认属于 company/work。只有通过 `codex-personal` 启动、且 `CODEX_HOME=%USERPROFILE%\.codex-personal` 的窗口属于 Codex-personal，永远不得把个人内容直接或间接上传、提交到公司 GRFal。不得按 cwd、项目类型、会话或公司目录改变这个判断。

允许：仅在本机只读学习已安装的 Prompt、参数设计和实现逻辑。

禁止：API 调用、文件/文本上传、任务提交、间接 worker 发送。

覆盖入口：`grfal-api`、`call_grfal.py`、`grfal.tap4fun.com`、`x3-media`、`media-worker`、Morphix，以及任何等价直接 HTTP 调用。子代理继承启动进程的 `CODEX_HOME`，因此 personal 子代理自动继续受限。

## 物理执行

- Hook：`C:\Users\linkang\.codex\hooks\block_grfal.py`
- 注册：`C:\Users\linkang\.codex\hooks.json` 的全量 `PreToolUse`
- personal 启动器：`C:\Users\linkang\AppData\Roaming\npm\codex-personal.cmd`
- personal 配置：`C:\Users\linkang\.codex-personal\hooks.json` 指向同一 Hook
- 策略：普通 `codex` 直接放行；仅当 `CODEX_HOME=~/.codex-personal` 时，本地只读放行、调用/上传/任务提交命中即 deny
