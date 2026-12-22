# Windows rg 路径参数再次误用通配符

- 日期：2026-08-06
- 场景：定位 Center 跨服活动管理模块。
- 错误：把 `C:\x3-project\server\CenterServer*` 作为 rg 搜索根。
- 结果：Windows 报路径语法错误（os error 123）。
- 根因：rg 不展开路径参数中的 Windows 通配符；这是已有教训的重复发生。
- 正确做法：用 `rg --files C:\x3-project\server | rg '^...CenterServer'` 先筛文件，或把明确存在的 `CenterServer`、`CenterServer.Hotfix` 路径分别传入。
- 防复发：搜索根目录永远写已解析的明确路径，不在 path 参数中使用 `*`。

- 再犯（由 2026-08-07_chrome_headless_screenshot_flush_race.md 合并，2026-08-11）

- 再犯（由 2026-08-07_nested_powershell_unicode_path.md 合并，2026-08-11）

- 再犯（由 2026-08-07_rg_windows_wildcard_path_invalid.md 合并，2026-08-11）

- 再犯（由 2026-08-10_rg_windows_glob_path.md 合并，2026-08-11）

- 再犯（由 2026-08-11_memorial_reformat_cv2_unicode_path.md 合并，2026-08-11）

- 再犯（由 2026-08-11_opencv_imread_unicode_path_preflight.md 合并，2026-08-11）

- 再犯（由 2026-08-11_opencv_unicode_path_memorial_reformat.md 合并，2026-08-11）

- 再犯 2026-08-13：用 rg 搜 Frost/*.meta 导致 os error 123。

- 再犯 2026-09-01：搜索 DisplayKey 源码时在目录路径后拼星号扩展名，命中 LINT-GATE:rg-wildcard-path；随后错误记录正文原样复述该片段又被同一闸门拦截。

- 再犯 2026-09-11：rg 对路径拼接 *.cs 被拦截
