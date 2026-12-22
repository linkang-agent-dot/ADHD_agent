# functions.exec 中模板变量被误转义成字面量

- 日期：2026-08-28
- 现象：读取 x3-media task json 时路径出现字面量 ，导致文件不存在
- 根因：在 JavaScript 模板字符串里把  写成了转义形式，String.raw 保留了字面量
- 处理：路径改用固定前缀加 id 加后缀的字符串拼接，避免反斜杠邻接插值歧义
- 状态：已修正

- 再犯 2026-09-01：并行 exec 脚本在解析阶段报 SyntaxError Invalid or unexpected token

- 再犯 2026-11-20：S701本机下载在父目录启动，找不到download_plan.json；尚未发网络请求。

- 再犯 2026-12-07：生成 SQL 时间窗参数时 JS 模板内 Markdown 反引号触发 SyntaxError。
