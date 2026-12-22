# 个人Codex窗口误把公司项目素材当作GRFal上传例外

- 日期：2026-08-12
- 现象：接管X3 UI拆图任务时仍派发了两个x3-media media-worker；PreToolUse在实际上传前拦截，其中一个任务以params失败返回。
- 根因：只按素材归属判断为公司项目工作，忽略CLAUDE.md最高优先级规则是不设项目、cwd或公司目录例外，个人命令启动窗口一律禁止向公司GRFal/公司网络上传。
- 处理：立即中断仍运行的worker；后续本会话只做本地只读检查、已有产物分类与文档整理。需要补切时明确交给获批公司正式工作流，复用已写task参数，不在本窗口重派。
- 状态：已修正

- 再犯 2026-10-30：media worker 只读 reference_x3_timecycle.md 的 .Codex 路径不存在
