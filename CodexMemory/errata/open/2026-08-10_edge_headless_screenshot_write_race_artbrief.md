# Edge headless 截图落盘晚于进程返回后的立即断言

- 日期：2026-08-10
- 任务：验证 X3 海妖皮肤美需 HTML 的隔离渲染
- 现象：Edge 已输出“855221 bytes written”，截图最终也存在，但命令在 Edge 返回后立即执行 `Test-Path` 时仍判定文件不存在并抛错。
- 根因：headless 截图写盘存在短暂异步落盘/可见性延迟，紧跟进程返回做一次性存在断言会误报。
- 处理：保留已生成截图，后续改为进程返回后短轮询文件存在且长度稳定，再做视觉检查。
- 状态：open

- 再犯 2026-08-27：把Join-Path表达式直接写入--screenshot参数，Edge报Multiple targets are not supported

- 再犯 2026-08-31：直接读取2026_pioneer_marble_gacha目录下config-output.html时报路径不存在
