# Unity overlay must separate local tests from staged runtime inputs

- 日期：2026-12-08
- 现象：sync scope denied after a focused NUnit test was safely added in isolated WT
- 根因：source inventory compared entire WT delta to Unity runtime-inventory allowlist
- 处理：E-only transaction helper excludes the one explicitly identified offline test path, retains sealed client-only checks
- 状态：已修正

- 再犯 2026-12-16：Unity 启动报积分模板缺大富翁规则和跳转方法，离线却已通过

- 再犯 2026-12-16：共享 Unity 启动报积分模板缺大富翁规则与跳转方法
