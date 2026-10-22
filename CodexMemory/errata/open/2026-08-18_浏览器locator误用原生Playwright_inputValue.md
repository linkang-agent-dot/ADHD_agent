# 浏览器locator误用原生Playwright inputValue

- 日期：2026-08-18
- 现象：control-chrome 的语义 locator 支持 fill，但不暴露 inputValue()，核对 MR 表单时报方法不存在。
- 根因：沿用原生 Playwright 接口假设，未按 browser-client 实际能力用 DOM snapshot 验证。
- 处理：改用 domSnapshot 读取已填表单状态，再执行提交；不再猜 locator 扩展方法。
- 状态：已修正
