# WT首次完整Map构建缺5条共享代码junction

- 日期：2026-11-02
- 现象：外置完整Map构建26个Cfg/Const/SceneMode/协议类型CS0246与CS0103
- 根因：WT此前仅构建Game，Map/Map.Hotfix的5条MakeLink映射全部缺失
- 处理：AST只读提取MakeLink.link_config，仅补5条不存在的WT junction，逐target验证解析仍在WT；不执行整段MakeLink删除逻辑、不碰main，重跑外置完整Map build
- 状态：已修正
