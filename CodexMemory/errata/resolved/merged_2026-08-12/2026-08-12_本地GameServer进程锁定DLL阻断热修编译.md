# 本地GameServer进程锁定DLL阻断热修编译

- 日期：2026-08-12
- 任务：编译并验证服务端纪念卡重置GM
- 现象：GameServer.Hotfix构建无代码错误，但依赖复制到GameServer/bin时被GameServer进程72588和18736锁定，MSB3027/MSB3021失败
- 根因：运行中的两个本地GameServer占用标准Debug输出目录的ServerCommon/TfwProtobuf DLL，dotnet build依赖复制无法覆盖
- 处理：先用独立BaseOutputPath做纯编译验证；再走DebugUtils local_session reload管理本地服生命周期，不手工杀进程
- 状态：open
- 强制新建理由：true

- 再犯 2026-08-13：stop_gs 报完成后执行 GameServer.Hotfix build，GameServer PID 126988 锁住 TfwProtobuf.dll 和 ServerCommon.dll，报 MSB3027/MSB3021

- 再犯 2026-08-18：3080已停止但GameServer.Hotfix构建仍报TfwProtobuf.dll与ServerCommon.dll被GameServer PID126988锁定
