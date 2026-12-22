# Unity MCP Prefab Stage 截图与关闭链路限制

- 日期：2026-08-11
- 任务：纪念卡 UI-01 MCP 可视验收
- 现象：`scene_view_frame` 用 Prefab 根名找不到对象；`manage_camera` 的 scene_view 模式拒绝 `view_position/view_rotation`；误用 Unity 2022 不存在的四参数 `SceneView.LookAtDirect` 导致动态代码编译失败；临时恢复 active=false 后调用 `close_prefab_stage` 超时，随后 MCP 队列连续 TCS timeout。
- 根因：Prefab Stage 对象不走普通场景名字检索，但可用实例 ID；scene_view 截图接口不开放取景参数；Unity 2022 的 `LookAtDirect` 只有 2/3 参数；`close_prefab_stage` 在曾修改过 Stage 的会话里可能等待 Editor 侧关闭流程，stdio 请求超时后队列无法及时恢复。
- 处理：用 `unity_reflect` 先查真实签名，改用 `LookAtDirect(point, Quaternion.identity, size)` + `SceneView.orthographic=true` 成功取得正面截图；临时节点已恢复原 active=false，未调用保存，并用磁盘语义 diff 复核资产不变。后续纯验收优先 `LoadPrefabContents/UnloadPrefabContents` 离屏探针；确需 Prefab Stage 截图时不要调用保存，关闭前先确认 stage dirty 状态。
- 状态：已修正

- 再犯 2026-12-14：复录时真实活动入口报告炮击 prefab 缺失

- 再犯 2026-12-21：录屏黑底且标题显示 STAGE PACK，预览场景只出通用底图
