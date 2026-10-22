# Unity Refresh 自动编译与 forced recompile 重叠会误报失败

- 日期：2026-08-13
- 现象：Refresh 后立即调用 recompile，MCP 返回 hasErrors=true，但 Editor.log 同轮明确 Tundra build success 且无 error CS；域稳定后重编译 2.18s 通过
- 根因：AssetDatabase.Refresh 已启动自动编译，forced recompile 请求跨域重载读取到过渡状态
- 处理：外部改 C# 后 Refresh，先探活并等待域稳定，再单独 recompile；以最新 Editor.log 和干净复编为准
- 状态：已修正

- 再犯 2026-08-13：AssetDatabase自动编译尚在进行时又请求强制recompile，MCP返回hasErrors=true；Editor.log实际显示前一轮Tundra interrupted，随后Tundra build success且完成Domain Reload。

- 再犯 2026-08-14：AssetDatabase.Refresh 后 recompile 返回 hasErrors=true。

- 再犯 2026-08-14：同步正式功能代码后 recompile 71秒返回 hasErrors=true。

- 再犯 2026-08-19：AssetDatabase.Refresh 后立即调用 client.py recompile，首次 Bee ExitCode 1，随后的同轮编译 ExitCode 0 且 LogAssemblyErrors 0，但客户端按首次状态报失败

- 再犯 2026-08-20：第二个 Editor 首次编译时全局 Editor.log 突增到 90MB，末尾定长读取主要是 NUL 字节而非真实日志刷屏

- 再犯 2026-08-26：当前源码无冲突标记且编译已完成，但recompile仍返回hasErrors=true，Editor.log命中的是历史冲突错误

- 再犯 2026-08-27：recompile 返回 hasErrors，但日志首个失败是源文件时间戳在 Csc 期间变化，随后 Tundra 自动二轮成功

- 再犯 2026-08-27：MCP ping恢复且isPlaying=true，但截图脚本读到PlayerID=0，过早开始礼包路由。
