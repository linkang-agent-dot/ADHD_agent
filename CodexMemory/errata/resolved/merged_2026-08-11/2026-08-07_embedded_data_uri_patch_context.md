# 内嵌 data URI 行不能用截断上下文打补丁

- 时间：2026-08-07
- 任务：给纪念卡 HTML 加动态视频槽。
- 现象：补丁试图匹配 `<img ... src="data:image/png;base64,` 的截断开头，目标实际是整条超长 data URI 行，apply_patch 无法匹配并导致同批 CSS 改动一起失败。
- 根因：把可见前缀误当成完整行上下文；apply_patch 按整行严格匹配。
- 处理：不碰 data URI 行，改在下一条短小稳定的 `card-title` 行前插入 video；CSS 与 HTML 拆成独立小补丁。
- 状态：open

- 再犯 2026-11-06：概念图img可加载，但同图作为CSS自定义属性赋值后计算样式仍为none，预览区域空白。
