# Unity prefab本地化补丁误改相邻字段缩进

- 日期：2026-08-13
- 现象：检查提交diff发现m_LineSpacing从4空格误改成2空格，导致除languageKey外多出一处无关变更。
- 根因：apply_patch上下文中手写了错误缩进，未在提交前先看常规unified diff。
- 处理：恢复m_LineSpacing原缩进；提交前同时检查git diff --stat与unified diff，确认只剩目标字段。
- 状态：已修正

- 再犯 2026-08-14：给 UIMonopolyPigBanck.prefab 补 languageKey 后回归检查仍失败，diff 显示修改了另一个空 languageKey

- 再犯 2026-08-26：用户已在Unity看到套装预览，但我因当前状态只有4个C#差异、没有prefab差异而判断链路不完整
