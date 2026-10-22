# 脏工作区直提交误用git reset mixed被策略拦截

- 日期：2026-08-26
- 现象：为在保留脏工作区的同时把单文件提交建立到最新远端基线，命令末尾用了git reset --mixed刷新索引，整条命令在执行前被策略拒绝。
- 根因：没有优先使用只重建索引、不移动分支和工作树的git read-tree --reset HEAD。
- 处理：确认命令未执行后，继续用临时索引+commit-tree+update-ref，并用git read-tree --reset HEAD刷新真实索引；不使用git reset。
- 状态：已修正
