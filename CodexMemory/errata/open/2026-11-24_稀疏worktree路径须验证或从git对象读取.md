# 稀疏worktree路径须验证或从git对象读取

- 日期：2026-11-24
- 现象：离线查DLL链时直接读ownWT未展开的Packages/manifest.json和.gitmodules，并猜测主仓Editor/DebugUtils目录，均不存在；dnfile探针不可用后改为独立pwsh只读程序集。
- 根因：把主仓完整目录结构和可选Python依赖当成稀疏WT默认可用。
- 处理：后续先rg文件名确认路径；缺少的已跟踪源码用git ls-tree定位再git show冻结到D盘证据；元数据使用已验证的pwsh探针，不装依赖、不触Unity。
- 状态：已修正
