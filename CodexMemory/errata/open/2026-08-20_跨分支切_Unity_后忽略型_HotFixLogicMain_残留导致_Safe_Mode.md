# 跨分支切 Unity 后忽略型 HotFixLogicMain 残留导致 Safe Mode

- 日期：2026-08-20
- 现象：从 dev 切到 dev_festival 后 Unity 进入 Safe Mode，HotFixLogicMain.cs 引用了当前分支不存在的 QuarantineGameManager。
- 根因：HotFixLogicMain.cs 是被 gitignore 忽略的 HybridCLR 生成文件，切分支和 stash 不会自动清理，残留了旧分支注册代码。
- 处理：先备份生成文件，再移除仅在旧分支存在的注册行并重启当前 Unity；今后跨分支切换前后定点审计被忽略的生成入口。
- 状态：已修正
