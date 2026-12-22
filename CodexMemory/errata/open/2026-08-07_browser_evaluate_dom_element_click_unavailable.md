# Browser evaluate DOM 元素 click 不可用

- 日期：2026-08-07
- 任务：验证纪念卡 Demo 选卡交互
- 现象：`playwright.evaluate` 中 `document.getElementById(...).click()` 报 `click is not a function`。
- 根因：该 evaluate 暴露的是受限 DOM 表面，不保证原生元素交互方法。
- 处理：页面交互验证改走 tab 的 CUA 点击或浏览器文档支持的交互接口；evaluate 只用于只读状态检查。
- 状态：open

- 再犯 2026-08-13：耳语切回共饮后，同一轮又连续读取面板、弹窗和两个 class 状态，最后一个 locator.evaluate 超过3秒导致整轮无完整结果

- 再犯 2026-08-15：input[type=file]存在且唯一，但Playwright click等待超时

- 再犯 2026-08-20：按发布时间检索最新 Chalice 阿雅切片时页面 evaluate 超过截止时间

- 再犯 2026-11-12：边界脚本evaluate(renderHarvest=originalRenderHarvest)恢复函数后，被Playwright当返回函数自动调用，空参数newIds报错。
