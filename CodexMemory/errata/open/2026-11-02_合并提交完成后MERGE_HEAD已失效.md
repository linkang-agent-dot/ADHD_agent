# 合并提交完成后MERGE_HEAD已失效

- 日期：2026-11-02
- 现象：commit完成后仍用MERGE_HEAD读源prefab，git返回invalid object name。GitLab旧实例/diffs接口也返回404。
- 根因：沿用提交前临时ref和未验证的API版本入口。
- 处理：改用HEAD^2或state中固定源SHA；GitLab使用已支持的/changes并另查repository/files真实对象。
- 状态：已修正

- 再犯 2026-11-19：git show audit-2026-11-18报invalid object name

- 再犯 2026-11-24：git show HEAD:.gitlab-ci.yml路径不存在
