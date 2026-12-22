# Markdown原字节解码再write_text累加CRLF导致锚点不匹配

- 日期：2026-11-04
- 现象：补审报告追加时头部断言失败；原字节CRLF经write_text再次转换出现重复CR
- 根因：Windows下read_bytes.decode保留CR后write_text自动把LF再转CRLF
- 处理：限本轮三个MD规范化重复CR到LF，用write_bytes写UTF8并校验；入口追加成功，CSV及配置未受影响
- 状态：已修正

- 再犯 2026-11-20：10:36规则更新的文档同步在共享段落定位时报substring not found；提交器和本窗规则/接管已更新，部分共享索引尚未更新。
