# no-checkout稀疏worktree索引尚未初始化就读status

- 日期：2026-11-02
- 现象：新建no-checkout worktree后sparse set未初始化索引，status输出大量D；未修改任何源码。
- 根因：no-checkout worktree初始空index，需要read-tree -mu HEAD初始化。
- 处理：在新空worktree执行read-tree -mu HEAD，后续仅检查聚合状态。
- 状态：已修正
