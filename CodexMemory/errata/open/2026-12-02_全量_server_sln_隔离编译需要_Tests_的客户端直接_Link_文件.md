# 全量 server.sln 隔离编译需要 Tests 的客户端直接 Link 文件

- 日期：2026-12-02
- 现象：复用 GameServer Hotfix 隔离构建闭包跑全 server.sln，综合 Tests 编译找不到 LocalizationInnerDictMessage.cs，CS2001
- 根因：Hotfix 闭包只归档共享目录；server/Tests/Tests.csproj 显式 Link 客户端 TFWCore/Localization 目录源码
- 处理：核对全量 sln 的额外 Link，补入 worktree 的真实源文件再重跑，不改项目引用也不碰共享 Unity
- 状态：已修正
