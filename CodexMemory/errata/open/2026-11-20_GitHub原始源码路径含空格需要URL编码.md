# GitHub原始源码路径含空格需要URL编码

- 日期：2026-11-20
- 现象：下载官方Spine4.2源码时45个含空格路径被urllib InvalidURL拒绝；其余529个已验Git blob成功。
- 根因：直接拼接git树原始路径为HTTP URL，没有对path段quote。
- 处理：urllib.parse.quote(path,safe="/")保留目录分隔并编码空格；已成功的文件按Git blob复核复用，仅补缺项，输出失败计数和两例避免长列表。
- 状态：已修正
