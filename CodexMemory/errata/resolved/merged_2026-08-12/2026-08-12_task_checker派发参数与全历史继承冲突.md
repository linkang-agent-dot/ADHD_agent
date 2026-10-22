# task-checker派发参数与全历史继承冲突

- 日期：2026-08-12
- 任务：柳柳CG提交只读收工验收
- 现象：spawn_agent 同时指定 task-checker 与 fork_turns=all，被框架拒绝，agent未启动
- 根因：全历史fork继承父agent类型，不能同时覆盖agent_type
- 处理：改用fork_turns=none并在任务消息中提供完整路径、提交号和验收标准
- 状态：open
- 强制新建理由：true
