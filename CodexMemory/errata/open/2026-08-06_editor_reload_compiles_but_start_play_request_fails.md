# Editor 重载编译成功但进入 Play 请求失败

- 日期：2026-08-06
- 任务：MCP 验收航海奖励随机修复。
- 现象：`editor_reload.py reload --project x3-project/client` 完成编译（88.44s、hasErrors=false），随后在 `start_play_mode` 报 `Failed to request Play Mode`。
- 根因：domain reload 后 HTTP 桥虽已恢复到可完成编译响应，但进入 Play 的控制请求未成功；业务代码编译本身没有错误。
- 处理：先用 `editor_reload.py status` 读取实际状态，再单独调用 `start`，避免重复完整重编译。
- 状态：open。

- 再犯 2026-08-12：成功发现3个Unity进程，但x3-project/client内未找到client.py/editor_reload.py/DebugUtils，末尾rg零匹配令整条工具标失败。

- 再犯 2026-08-12：editor_reload.py start 紧接重编译时未发现目标Editor

- 再犯 2026-08-12：editor_reload.py start 在20秒 shell 超时下被中止，未返回编译结论

- 再犯 2026-08-12：新增Editor探针后调用client.py AssetDatabase.Refresh，43秒返回TimeoutError。

- 再犯 2026-08-12：复合命令成功等到PlayerID 28297后，尾部又出现client.py discover_editors解析空ping响应的JSONDecodeError。

- 再犯 2026-08-12：设置EditorApplication.isPlaying后在同一命令继续调用探针，HTTP MCP暂时拒绝连接并超时。

- 再犯 2026-08-18：切换大量资源后端口存在但ping 30秒无响应，复合命令整体超时

- 再犯 2026-08-19：路径修复后无环境变量用例不再崩，但因本机 C:\x3-project\client 存在而返回真实注册表，测试错误地要求全 None。

- 再犯 2026-08-25：调用EnterPlaymode后立即eval，HTTP返回空响应导致client.py JSONDecodeError

- 再犯 2026-08-26：为替换至尊套装按钮样式时，在 Unity 仍处 Play Mode 的窗口直接修改了 FrostCraftingFeatureInstaller.cs

- 再犯 2026-08-26：editor_reload start等待结束时HTTP和feval都未就绪，Unity进程仍存活且日志继续启动

- 再犯 2026-08-28：recompile返回hasErrors=false，但Editor.log显示MealOrderFixProbe新增partial类字段无法解析，Play Mode自动退出

- 再犯 2026-08-31：装扮页标题、属性和缩略图正常，但主城大图区域完全空；ModelDisplayConfig.DisplayManager 为 null

- 再犯 2026-09-01：editor_reload start 返回 Editor HTTP not reachable

- 再犯 2026-09-01：Play 启动脚本等待 180 秒后因 feval 端口未出现返回失败

- 再犯 2026-11-09：editor_reload stop超时；随后HTTP短暂超时，但日志显示正在正常卸载，最终isPlaying=false且ping恢复。

- 再犯 2026-11-16：Stop Play返回后未等Editor空闲稳定就发Start脚本，Unity Responding false，HTTP与MCP超时

- 再犯 2026-11-16：重编后HTTP start报not reachable，但6401原生桥已读到isPlaying=false/compiling=false/failed=false及新MVID；首次取证发现未进Play，及时停在守卫。
