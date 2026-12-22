# Windows curl stderr的CRLF必须归一后解析write-out HTTP码

- 日期：2026-11-19
- 现象：DW并行下载helper首个HEAD真实exit0/http200/ContentLength2157786644/强ETag齐全，但parsed_http为None提前阻塞
- 根因：write-out stderr为CRLF，正则行尾未消除CR，误判HEAD失败并非服务端405
- 处理：先去CR解析marker；增加正常GET512响应headers校验Content-Range总长与强ETag，可支持HEAD非200但GET206；只做小请求、不启动整包
- 状态：已修正

- 再犯 2026-11-19：文档第一节已正确写入，但.NET多行正则Value带末尾CR使精确标题比较失败
