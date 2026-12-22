# asmdef GUID 引用清单

**为什么用 GUID 不用程序集名字符串**：脚手架 asmdef 引用业务程序集时，写程序集名字符串（如 `"GameMainLogic"`）在 Unity 里不解析，会撞 CS0246；必须走 GUID 引用。

## 常用 GUID

| 程序集 | GUID | 覆盖类型 |
|---|---|---|
| Framework | `GUID:8b8d8e6e87c7cab478742e59e9e6e9c6` | `TFWImage`、`TFWText`（⚠️ 二者命名空间是 `TFW.UI` 不是 `TFW`，漏 `using TFW.UI` 撞 CS0103，2026-08-05 GTGen 实证）、`UIConfig`、`EventTriggerListener`（`TFW`）、`ButtonScale`（`TFW.UI`） |
| GameMainLogic | `GUID:75555d04899803b42823318176b53f75` | `ButtonState`、`TabGroupController`、`EffectDisplay` 等业务类型（`LoopScrollRect` / `LoopHorizontalScrollRect` / `LoopVerticalScrollRect` **不在此**，见下一行） |
| GameBoot.Install | `GUID:e47822d5ab4185148825e61a887f892d` | `UISafeArea`、`UISafeAreaMask`、`UISafeAreaChooseHorde`（`TFW` 命名空间） |
| UICodeGenerator | `GUID:b11f6bc1fed505e41ace81c0edd091ab` | `UISaveData`、`UINodeData`、`UIComponentData`、`UIToolsCfg`、`CustomTemplateRunner`（`TFWEditor.UICodeGenerator`）— 走 codegen SaveDataBuilder 时必引 |
| LoopScrollRect.Runtime | `GUID:174b432621f01fb418be26ffc6c90e22` | `LoopHorizontalScrollRect`、`LoopVerticalScrollRect`、`ScrollRectExtend` 等 |
| GameMainLogic.Editor | `GUID:c75c897c00d792a4da4c48bff5850aa8` | `UIBaseViewer`、部分 `TFWEditor.*` 类（`TFWEditor.UICodeGenerator` 不在此，见上一行） |

## 撞 CS0246 时的排查

引新命名空间前先核对 asmdef 里 `references` 数组是否包含对应 GUID；缺失就补 —— 不要改成程序集名字符串"绕开"。

## 参考现有脚手架

⚠️ **脚手架合 dev 前会被删除，所以工作区里找不到是正常的 —— 锚点一律用 commit hash，别写路径**（SKILL.md 开头同此约定；2026-08-27 复核：`git ls-files 'client/Assets/_WSGen/*'` 已 0 命中）。

- WSGen（X3NEW-1546 周特惠）—— commit `7698f18b988`，读法：`git show 7698f18b988:client/Assets/_WSGen/Editor/WSGen.Editor.asmdef`；列全部文件用 `git ls-tree -r --name-only 7698f18b988 -- client/Assets/_WSGen/`
- UICombinationPack 参考实现（X3NEW-1388）—— commit `2e717ec5fa0`
