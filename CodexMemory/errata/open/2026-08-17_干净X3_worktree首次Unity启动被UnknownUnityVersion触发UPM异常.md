# 干净X3 worktree首次Unity启动被UnknownUnityVersion触发UPM异常

- 日期：2026-08-17
- 现象：隔离工程首次启动弹非匹配版本，继续后UPM报path argument undefined
- 根因：仓库ProjectVersion.txt为UnknownUnityVersion，Unity误按before 5.0升级流程处理空manifest
- 处理：隔离测试前临时写入实际Unity 2022.3.61f1c1版本再重启，测试后不提交该环境性改动
- 状态：已修正

- 再犯 2026-08-17：隔离工程已补实际 Unity 版本、完整 manifest、packages-lock、嵌入包 junction 与 PackageCache，UPM 仍在 0.04 秒内报 path argument undefined

- 再犯 2026-11-02：WT独立Unity首次包解析返回HTTP500，path argument undefined，未执行PrefabBuilder
