# 柳柳纪念卡 87 · Unity HTTP MCP 运行时验收

验收日期：2026-08-12  
工程：`C:\x3-project\client` / `dev_festival`  
Unity：2022.3.61f1c1  
测试玩家：28297

## 结论

卡 87 已在当前 Unity Play Mode 中通过游戏自身的数据与 UI 入口跑通：第一卡面、第二卡面、两张动态卡面、回忆 I、回忆 II 均可用。

## 运行时证据

- HTTP MCP：EditorDebugMCP 0.1.0 / port 21891。
- 登录态：`Logic.G.PlayerID = 28297`。
- 配置：`GameCommon.Cfg.CMemorialCard.ContainsKey(87) = true`。
- 真实入口：Editor-only 窄探针先调用 `MemorialCardMeta.SetUpgradeTestState(87, 6, 999)`，再调用 `UIHelper.ShowMemorialCardInfo(87)`；返回 `opened-card-87-level-6`。
- UI 按钮均通过 `ExecuteEvents.pointerClickHandler` 驱动现有 `UIHelper.AddListener`，没有强行改 UI 状态。
- 第一动态卡面相隔 1 秒的卡面区域 SSIM = 0.953273；第二动态卡面 SSIM = 0.957153，证明两条视频均在实际换帧。
- Console 过滤 `MemorialCard` 与 `Exception` 均为 0 条。现存 2 条 `DK_img_Activity_icon_handbook_ship not found` 属于当前主界面其他功能，与卡 87 无关。

## 截图

- `01_face1.png`：第一卡面静态。
- `02_face2.png`：第二卡面静态。
- `03_face2_dynamic.png`：第二卡面动态播放态，按钮文案为“切换静态”。
- `04_memory1.png`：回忆 I 的 CG 与繁中剧情。
- `05_memory2.png`：回忆 II 的 CG 与繁中剧情。
- `06_face1_dynamic.png` / `07_face1_dynamic_later.png`：第一卡面动态差分样本。
- `08_face2_dynamic_a.png` / `09_face2_dynamic_b.png`：第二卡面动态差分样本。

## 测试探针

`client/Assets/Scripts/UI/Date/LiuliuMemorialCardRuntimeProbe.cs` 仅在 `UNITY_EDITOR` 编译，提供准备卡 87、打开详情页和点击现有按钮的窄入口，不进入正式包。

