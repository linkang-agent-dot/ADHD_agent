# 跨skill引用文件路径误取DebugUtils目录

- 日期：2026-08-12
- 任务：沉淀柳柳纪念卡HTTP MCP运行时验收配方
- 现象：尝试读取C:\x3-project\.claude\skills\DebugUtils\references\bridge-debug-lessons.md报文件不存在
- 根因：bridge-debug-lessons.md属于x3-feature-test references，不在DebugUtils目录
- 处理：使用rg --files定位真实路径后再更新对应recipes/lessons
- 状态：open
- 强制新建理由：true

- 再犯 2026-08-17：列出x3-feature-test references成功，但随后搜索DebugUtils SKILL.md零匹配exit1，整条shell被标失败

- 再犯 2026-11-02：读取猜测的DebugUtils references/editor-multi-instance.md不存在

- 再犯 2026-11-09：读取DebugUtils/references/recording-acceptance.md失败，真实入口属于x3-feature-test。

- 再犯 2026-11-14：误读不存在的DebugUtils references/cli-reference.md
