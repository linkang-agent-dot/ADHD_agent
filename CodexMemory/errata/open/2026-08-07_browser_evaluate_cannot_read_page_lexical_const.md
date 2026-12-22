# 浏览器 evaluate 无法读取页面顶层 lexical const

- 日期：2026-08-07
- 任务：验证纪念卡 Demo Lv5 是否切换第二卡面
- 现象：在浏览器只读 evaluate 中访问页面脚本顶层 `IMG_T2` 得到 undefined，进一步读取 length 报错。
- 根因：该浏览器 evaluate 运行在隔离作用域，不能依赖页面脚本的顶层 lexical `const`。
- 处理：不再跨作用域读变量；改用可观察 DOM 信号（图片 data URI 长度/哈希、按钮显隐、截图）验证资源切换。
- 状态：open

- 再犯 2026-11-21：warning空值归一改成||空串时Python单引号宿主吞掉JS空串引号，实际Page.evaluate代码变成||}报SyntaxError。
