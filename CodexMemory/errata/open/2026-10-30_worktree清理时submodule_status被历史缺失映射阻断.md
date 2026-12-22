# worktree清理时submodule status被历史缺失映射阻断

- 日期：2026-10-30
- 现象：git submodule status因vendor/grfal-api在.gitmodules缺少映射报错，不能据此判定x3-docs无改动
- 根因：仓库存在历史gitlink但未登记映射，批量submodule查询会提前退出
- 处理：定向进入x3-docs核验真实仓根、status和独有提交，清理前备份本地子仓提交为已验证bundle
- 状态：已修正
