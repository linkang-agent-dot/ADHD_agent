# X3 WndMgr 的真实命名空间是 UI

- 日期：2026-08-11
- 任务：纪念卡升级 MCP 开窗验证
- 现象：运行时代码使用 `TFW.UI.WndMgr`，Roslyn 报命名空间不存在。
- 根因：根据 `using TFW.UI` 误推类归属；源码 `TFWCore/Script/UIBase/WndMgr.cs` 明确声明在 `namespace UI`。
- 处理：MCP 代码改用 `UI.WndMgr.Show<...>`；后续以声明文件为准。
- 状态：已修正

- 再犯 2026-08-13：给 installer 增加 using 与测试桥时 apply_patch 因上下文少了现存的 TFW.UI 行而失败

- 再犯 2026-08-17：describe TFW.UI.WndMgr返回TypeAccessException

- 再犯 2026-08-21：describe TFW.WndMgr与TFW.UI.WndMgr均TypeAccessException，实际类型是UI.WndMgr。

- 再犯 2026-08-25：describe --type TFW.UI.WndMgr 返回无法解析类型

- 再犯 2026-08-26：describe UI.WndMgr, TFWCore 无法解析类型

- 再犯 2026-08-27：Unity临时代码调用TFW.UI.WndMgr编译失败。

- 再犯 2026-10-29：TFW.UI.WndMgr 不存在，execute_code 编译失败

- 再犯 2026-10-29：TFW.TFWText 动态代码编译失败

- 再犯 2026-11-12：读取猜测的TFWCore/Script/UI/TFWImage.cs返回路径不存在

- 再犯 2026-11-16：探针TFW.UI.WndMgr与overlay裸ScrollRectFilter编译失败

- 再犯 2026-11-25：UIBase和UI目录rg不存在，但其代码在Git对象中
