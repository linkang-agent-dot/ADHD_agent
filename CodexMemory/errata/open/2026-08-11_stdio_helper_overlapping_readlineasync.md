# MCP stdio helper 重叠调用 ReadLineAsync

- 日期：2026-08-11
- 场景：为 html-to-ugui 补 Unity MCP stdio 直连 helper。
- 错误：轮询超时后直接再次调用 `ReadLineAsync()`，前一个异步读取仍未完成，触发 “stream is currently in use”。
- 影响：首次 `manage_scene get_active` 调用失败，没有触达 Unity。
- 修复：在轮询循环外维护单个 pending read task；仅在任务完成并消费结果后创建下一次读取。
- 后续防线：任何带超时轮询的 StreamReader 异步读取都必须复用 pending task，不能把超时误当成读取已取消。
