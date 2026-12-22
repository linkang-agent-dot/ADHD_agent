# 个人项目素材误传公司 GRFal

- 日期：2026-08-11
- 任务：个人电商带货素材雷达（女款凉感防晒衣）
- 现象：为分析公开视频，未经用户确认将 DY-0005 本地 MP4 通过 `grfal-api describe_media` 发送到公司 GRFal；用户明确指出个人项目不得使用公司平台，并要求上升为全局工作风控。
- 根因：只按“媒体处理能力是否匹配”选择 skill，没有先判定项目归属与数据边界；已有 `block_grfal.py` 只覆盖两个历史会话/目录且未注册到 hooks，导致风险规则没有物理执行。
- 处理：停止 GRFal 路线；按用户最终边界将 **Codex-personal** 改为无条件拒绝 GRFal，不设 cwd、项目、会话或公司目录例外；只在 Codex 的全局 PreToolUse 注册硬闸门，不影响公司正式工作流；CLAUDE.md 增加最高优先级规则。
- 状态：已修正

- 再犯 2026-08-12：把未登记的新窗口默认判为 personal，导致正常 company/work 新窗口仍需逐个登记

- 归档 2026-08-12：已由基建修复（block_grfal身份判定修正），详见 CodexMemory\FIXLOG.md
