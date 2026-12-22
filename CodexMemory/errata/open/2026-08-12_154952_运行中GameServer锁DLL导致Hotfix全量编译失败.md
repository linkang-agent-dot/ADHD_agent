# 运行中 GameServer 锁 DLL 导致 Hotfix 全量编译失败

- 时间：2026-08-12
- 场景：新增单卡移除 GM 后编译 GameServer.Hotfix。
- 现象：编译末尾 MSB3027/MSB3021，GameServer 进程锁住 ServerCommon.dll / TfwProtobuf.dll。
- 根因：默认 build 级联构建 GameServer 可执行项目并尝试覆盖运行中依赖，不是新增代码编译错误。
- 影响：未热加载、未执行删除；玩家数据未变化。
- 绕道：使用 BuildProjectReferences=false + 独立输出目录编译 Hotfix，再走 ReloadGameServer 热更。
- 防复发：运行中本地服改 Hotfix 禁跑默认级联 build；优先用专用 server_build/server_reload 或独立 output。

- 再犯（由 2026-08-12_本地GameServer进程锁定DLL阻断热修编译.md 合并，2026-08-12）

- 再犯 2026-10-30：D盘ProtocolRoundtrip工程只引用GameServer/ServerCommon，CodedOutputStream编译CS0012
