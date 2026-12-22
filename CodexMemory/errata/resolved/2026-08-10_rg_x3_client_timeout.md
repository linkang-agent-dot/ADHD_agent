# X3 客户端全目录 `rg` 扫描超时

- 日期：2026-08-10
- 任务：反查海妖皮肤所需美术资源
- 现象：对 `C:\x3-project\client` 全目录执行两段 `rg`，在 22 秒限制下超时退出；超时前返回了部分有效定位。
- 根因：检索根目录过大且包含大量资源文件，虽然限定 `*.cs`，Windows 文件遍历仍超过短超时。
- 处理：保留已返回的命中，后续缩小到 `Assets\Scripts\CSSharedHotfix\Common\Utils`、`UI\Mecha` 和具体配置表，不再重复全客户端扫描。
- 复发：随后把多个目标代码目录与整个 `Assets` 下的 `.asset` 注册表放在同一条组合检索中，仍在 25 秒超时且输出未返回。后续必须把“代码调用点”和“DK 注册”拆成两条，并先用 `rg --files` 定位 DisplayKey 目录。
- 状态：open

- 再犯（由 2026-08-10_x3_media_preview_video_does_not_require_project_path.md 合并，2026-08-11）

- 再犯（由 2026-08-11_client_poll_loop_exceeded_shell_timeout.md 合并，2026-08-11）

- 再犯（由 2026-08-11_x3_memcard_parallel_rg_missing_roots.md 合并，2026-08-11）

- 再犯（由 2026-08-12_DebugUtils_project参数无法匹配Unity上报Assets路径.md 合并，2026-08-12）

- 复核：LESSONS 已收录，计入再犯（2026-08-14 周蒸馏）

- 再犯 2026-08-27：同一回合再次在 exec_command workdir 中写入未双写反斜杠的 C:\x3-project，触发 SyntaxError
