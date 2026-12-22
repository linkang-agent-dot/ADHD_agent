# 把 merge-tree 输出的 tree object 当 commit 做祖先校验

- 日期：2026-08-31
- 现象：git merge-base --is-ancestor 对 git merge-tree --write-tree 返回值报 object is a tree, not a commit
- 根因：忽略 merge-tree 返回的是 tree OID，不具备提交拓扑父子关系
- 处理：预演结果只用于内容 diff；提交祖先保留性改在真实 merge commit 后验证，或先用 commit-tree 包装为临时 commit
- 状态：已修正

- 再犯 2026-08-31：git merge-tree --write-tree 预演后，QA worktree出现 ActvOnline 和 TimeCycle 两张未提交修改，后续 merge 被 Git 拦截
