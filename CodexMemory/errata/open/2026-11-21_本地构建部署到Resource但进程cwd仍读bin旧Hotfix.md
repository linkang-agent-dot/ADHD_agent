# 本地构建部署到Resource但进程cwd仍读bin旧Hotfix

- 日期：2026-11-21
- 现象：官方build-only构建成功，Resource/Hotfix有新DLL，直接以bin目录为cwd启动后hasFix仍false；两路径SHA不同。
- 根因：GameService.InitReload从当前工作目录Hotfix/Debug加载，主工程CopyResourceFiles早于Hotfix构建，bin副本滞后。
- 处理：对实际cwd的Hotfix/Debug同步官方构建三件套并reload，再以新方法存在和DLL SHA核验，不用编译成功代替运行生效。
- 状态：已修正
