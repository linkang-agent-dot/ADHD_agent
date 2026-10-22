# X3 纪念卡测试工具路径不能凭目录名猜

- 日期：2026-08-12
- 任务：赛米拉 85 号纪念卡正式资源与功能验证
- 现象：直接读取 `Assets/Scripts/Editor/MemorialCardUpgradeTestTool.cs` 和同目录 Probe，两个路径均不存在，导致并行检查整体返回失败。
- 根因：未先用文件名检索确认真实位置；实际分别位于 `Assets/Editor/` 与 `Assets/Scripts/UI/Date/`。
- 处理：先用 `Get-ChildItem -Recurse -Filter`/`rg --files` 定位，再读取；并行命令中允许单项不存在时独立报告，避免遮蔽其他结果。
- 状态：已修正

- 再犯 2026-08-12：搜索FunctionType时加入不存在的 client/Assets/Config 根，rg整条返回错误

- 再犯 2026-08-20：rg搜索包含不存在的Assets Scripts Modules Hero路径并报os error 2

- 再犯 2026-08-27：rg 报 Assets\\Scripts\\Meta\\Gift 不存在，虽另一根返回结果
