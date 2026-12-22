# git stash show误把路径参数当revision

- 日期：2026-08-24
- 现象：执行git stash show -p stash@{0} -- path1 path2返回Too many revisions specified
- 根因：git stash show子命令不支持按普通git show方式追加路径过滤，未先核验接口
- 处理：先用git stash show -p stash@{0}查看完整两文件补丁，或用git diff stash@{0}^1 stash@{0} -- paths做路径过滤
- 状态：已修正

- 再犯 2026-08-25：git stash show --stat stash@{0} 在PowerShell中被解释后报Too many revisions specified
