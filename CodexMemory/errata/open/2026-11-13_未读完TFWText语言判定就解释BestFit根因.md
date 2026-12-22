# 未读完TFWText语言判定就解释BestFit根因

- 日期：2026-11-13
- 现象：仅凭NeedBestFit调用名误称中文不执行BestFit；读实现后确认cn/zh恰恰是执行分支，dump.fontSize也不是最终渲染字号
- 根因：根据名称推机制，未读完整小函数；把字段值当实际渲染结果
- 处理：立即向主对话撤回口头根因，请批量读取fontSizeUsedForBestFit及字体/字效；修复依据实际样式而非错误推断
- 状态：已修正
