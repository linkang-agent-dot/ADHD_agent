# OneHub Opus 5.5 接口通但 Claude CLI 的实验 Beta 请求 400

- 日期：2026-12-04
- 现象：同一 OneHub 凭据下裸 Messages API 直测 200，Claude CLI 的 5.5 点号与连字符别名均返回 Bedrock REQUEST_BODY_INVALID。
- 根因：本地对比抓包证实 5.5 多发 per-turn-control beta，单独限输出到 32k/64k 仍失败，关闭实验 Beta 则成功，精确到 Beta 参数类触发。
- 处理：仅 OneHub 路由下设 CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=1，保留裸模型 claude-opus-5.5，真实新进程 Read 工具全链通过。回 Team 时移除该兼容环境键。
- 状态：已修正
