# 稀疏 worktree 暂存稀疏外文件需 git add --sparse

- 日期：2026-09-01
- 现象：git add 新增 Proto/ProtoGen 产物时报 matched paths outside sparse-checkout definition
- 根因：目标生成产物位于 sparse-checkout 未展开目录，普通 git add 拒绝更新索引
- 处理：对已确认的精确产物路径使用 git add --sparse -- <paths>，不要扩大 sparse 范围
- 状态：已修正

- 再犯 2026-11-09：git add docs/features/gift-coupon-3740/README.md被稀疏范围拒绝，未提交。

- 再犯 2026-11-25：git add新MonsterMonopoly目录提示outside sparse-checkout definition
