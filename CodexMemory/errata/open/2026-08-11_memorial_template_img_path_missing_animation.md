# 纪念卡模板 Img 路径漏了 Animation 层

- 日期：2026-08-11
- 任务：纪念卡升级动态卡面视频层装配
- 现象：Editor 工具报 `UIMemorialCardTemplate Root/Img not found`。
- 根因：凭节点名推测层级，未先读取生成绑定；真实路径由 `Auto_UIMemorialCardTemplate` 明确为 `Root/Animation/Img`。
- 处理：以自动绑定文件为权威修正工具路径，重跑装配并检查 Prefab 中的 VideoRoot。
- 状态：已修正
