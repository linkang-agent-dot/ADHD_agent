# 稀疏worktree补丁包含未检出Debug文件导致整包失败

- 日期：2026-08-28
- 现象：同一apply_patch同时修改主仓和隔离worktree的GMDebug.UI.cs，隔离worktree未检出该路径，补丁整包未应用。
- 根因：未在补丁前验证稀疏worktree内新增目标文件是否存在。
- 处理：先用git sparse-checkout add精确检出Debug目标文件，确认存在后再拆分补丁。
- 状态：已修正
