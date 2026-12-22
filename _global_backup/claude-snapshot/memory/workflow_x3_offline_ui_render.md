---
name: workflow_x3_offline_ui_render
description: X3 界面效果图/改前改后对比不用进 Play、不叠主仓：共享 Unity 编辑模式 PreviewScene 离屏渲染真 prefab 填真数据（工具在 KB\方法论\tools\x3_offline_ui_render\）
metadata:
  node_type: memory
  type: project
  originSessionId: 9db96598-52b7-45b1-b2c8-eb95db8c0e4c
  modified: 2026-11-17T08:27:08.414Z
---

X3 出界面三联图（改前/改后/标杆）可以不进 Play、不灌配置、不开本地服：在共享 Unity 编辑模式里
`EditorSceneManager.NewPreviewScene()` + 实例化真 prefab + Camera→RenderTexture→PNG（不弄脏场景、不写资产）。
2026-11-17 折扣券原价划线、领券页并入礼包列表两单都这样做，leader 验收通过；离屏「改前」和实机帧逐位置对得上。

工具（`C:\ADHD_agent\KB\方法论\tools\x3_offline_ui_render\`，桥=`unity_bridge.Bridge.call('execute_code')`）：
- `dump_rt.cs.txt` + `cs.py`：`cs.py dump_rt.cs.txt "<prefab>|<深度>"` 打印实例层级（激活/尺寸/组件/sprite/文本），先摸节点名再填。
- `render_node.cs.txt` + `render.py <spec>`：渲染 prefab 局部并裁切；spec 行 `A:路径=0/1`、`T:路径=文本`、`P:路径=x,y,w,h`（窗口根 size=0 要 `P:.=0,0,1080,1920`，会顺手把 scale 归 1）。顺带量 line/文字屏幕坐标。
- `render_page.cs.txt`：活动中心主面板 + 任务页（UIActvTaskTemplate）+ 任务行/道具格克隆填数据的整页渲染范例。
- `dk_resolve.py`：DK→objPath，主仓没有的图用 `FILE:<绝对路径>` 从 worktree 读字节建 Sprite。

**Why:** 叠 90 个文件 + ProtoGen + GM 开活动的实机路线一次要 1 小时且要逐字节还原；效果图阶段只要真组件真尺寸。
**How to apply:**
- 窗口 prefab 的 CanvasScaler/UISafeArea 要关掉。
- 主面板的 Top/Bottom/TitleList 加 overrideSorting Canvas 压在页面上。
- 节日皮（顶栏/底栏蓝色）是运行时换的，离屏只有默认棕色。要么贴实机帧外框，并在说明里写明；要么接受默认皮。
- 需要验证「改后」真改动时，只叠那一个 prefab 再 `AssetDatabase.ImportAsset`，用完拷回再 Import 一次，核 status -z sha。
- 交互/流程验收仍要实机录屏，离屏只管静态外观。关联 [[x3_recording_flow_pitfalls]] [[x3_shared_client_temp_record]]

## 11-17 实机才暴露的坑（离屏渲染和离线编译都看不出）
- 往 prefab 加节点用 `KB\方法论\tools\x3_prefab_clone_subtree.py`（克隆现役子树、fileID 换新）。☠ 旧版把父节点 `m_Father` 行缩进挤掉，Unity 读成 100×100，列表塌成一条；已修并加断言。改完必须进 Play 看。
- 循环列表 LoopVerticalScrollRect 的 VerticalLayoutGroup 不控子高时，按 cell 的 `sizeDelta.y` 排版，改 LayoutElement 无效。
- 活动中心 UIActvMainPanel 全屏开着时，后开的 UIChainPack 等窗口 Canvas 被禁用、看不见。从活动页跳出去要先 `WndMgr.Hide<UIActvMainPanel>()`（ActvWonderSlotItem 等现役做法）。
- 进 Play 后用活动数据反射：ActivityItem 是属性 `activityId` / `cfgID`（小写开头），不是字段。
