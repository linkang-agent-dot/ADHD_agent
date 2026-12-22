# PowerShell URL 中变量后紧跟问号被吞入变量名

- 日期：2026-08-28
- 现象：Invoke-RestMethod 拼接 issue URL 时写成 ，三个已存在 Jira issue 均返回问题不存在
- 根因：PowerShell 将问号视作变量名的一部分，实际展开的是不存在的变量 key?fields，URL 丢失 issue key
- 处理：URL 中变量后紧跟查询串时统一写 ?fields=... 或用 -f 格式化；本轮立即改为 
- 状态：已修正
