# details嵌套summary导致Playwright定位多匹配

- 日期：2026-11-02
- 现象：BUG详情浏览器验收中details.locator(summary)同时匹配方案和玩家原话两个summary，strict mode中止
- 根因：详情内有嵌套details，选择器未限定直接子节点
- 处理：改用:scope > summary，并以open属性是否为None判断展开状态后重跑
- 状态：已修正

- 再犯 2026-11-06：新规则16语官方bytes残留反斜杠；11分页浏览器验收panel10含多个h2导致strict locator失败
