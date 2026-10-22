# Unity meta模板复制带入尾随空格

- 日期：2026-08-14
- 现象：14个新Voyage资源meta通过现役模板生成后，git diff --check报告indices/userData等空字段尾随空格
- 根因：make_meta只替换GUID，未清理模板已有行尾空格；新增文件会把历史格式问题重新计入diff
- 处理：接入脚本生成meta时统一rstrip每行，并对已生成14个meta做机械规范化后重新校验
- 状态：已修正

- 再犯 2026-08-18：git diff --cached --check 报新meta空值行尾空格；pre-commit拒绝feat(client)格式提交消息

- 再犯 2026-08-19：git diff --cached --check 报 meta 尾随空格，但同一复合命令继续执行 git commit
