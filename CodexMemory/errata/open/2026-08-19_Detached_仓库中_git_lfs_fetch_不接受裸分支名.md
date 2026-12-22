# Detached 仓库中 git lfs fetch 不接受裸分支名

- 日期：2026-08-19
- 现象：在 x3-project detached HEAD 下执行 git lfs fetch origin master 返回 Invalid ref argument: [master]。
- 根因：裸 master 被按本地 ref 解析，但当前本地不存在可用的 master 引用语义；应使用已存在的远端 ref 或按帮助指定对象。
- 处理：先读 git lfs fetch -h，再使用 origin/master 等可解析 ref；不切分支、不碰工作区。
- 状态：已修正

- 再犯 2026-08-21：gdconfig导表 build 2961 在 git fetch 阶段报 cannot lock refs/remotes/origin/dev 等，尚未进入配置校验

- 再犯 2026-08-25：D:\UGit\x2client 执行 git fetch origin --prune 返回 project not found

- 再犯 2026-09-21：为只读核对 origin/master 的 LFS 对象，调用 git lfs fetch --dry-run origin master --include=... 返回 Invalid ref argument: [master]。

- 再犯 2026-12-11：静态排布审计遇到本地缺 master LFS 图，接入 GitLab 后因脚本变量 os 遮蔽模块一度失败。
