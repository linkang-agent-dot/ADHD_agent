# 搜索 EffectDisplay 时带入不存在的 Unity 目录

- 日期：2026-08-06
- 任务：核查英雄主页视频展示生命周期
- 现象：`rg --files` 成功定位 `Scripts\Utils\EffectDisplay.cs`，但因同时传入不存在的 `Assets\GameMainLogic` 返回 exit 1。
- 根因：依据程序集命名猜测了目录，未先验证路径存在。
- 处理：使用已定位的真实文件继续检查；后续先 `Test-Path` 或只对已确认目录搜索。
- 状态：open

- 再犯 2026-08-13：rg -a 已在 GameMainLogic.dll 命中 MemorialCardContentConfig，但同时传入不存在的 CSShared.dll/CSSharedHotfix.dll 导致命令 exit 1

- 再犯 2026-08-14：同时扫描Assets/TFWCore和Assets/Scripts内所有cs导致20秒超时。

- 再犯 2026-08-19：对Assets Scripts全量cs逐文件Select-String查GMDebug引用，20秒超时

- 再犯 2026-08-20：直接调用 scripts\\tsv_edit.py 失败，文件不存在

- 再犯 2026-08-20：rg 同时传 client/Assets/Scripts/Utils 与 UI，前者不存在导致 exit 1

- 再犯 2026-08-26：直接拼 Assets/Scripts/Utils/Camera/CameraOperateCtl.cs，Get-Content 报路径不存在并导致空数组索引
