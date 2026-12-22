# GitLab提交API的start_branch不能传commit SHA

- 日期：2026-11-06
- 现象：repository/commits返回400：You can only create or edit files when you are on a branch
- 根因：把已固定的commit SHA作为start_branch，当前内网GitLab该参数只接受分支名
- 处理：先核目标分支SHA及内容，再用start_branch=dev提交，提交后校验parent_ids与原基线一致
- 状态：已修正
