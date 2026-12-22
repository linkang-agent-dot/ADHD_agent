# Playwright 方向键用 ArrowRight 键名

- 日期：2026-12-07
- 现象：演示稿浏览器自动审查在方向键验证中途报 Unknown key Right
- 根因：把工具不接受的 Right 当作 Playwright 标准键名
- 处理：改用标准 ArrowRight 并重新运行只读页面审查
- 状态：已修正
