# Python内嵌CSharp Windows路径必须raw字符串

- 日期：2026-11-03
- 现象：最终只读回交核对脚本把before_recompile的反斜杠b解析为退格，File.ReadAllText报Name has invalid chars
- 根因：Python包裹CSharp verbatim字符串时外层未raw，内层@字符串不能保护Python转义
- 处理：落盘脚本并外层用raw三引号；完整六表与DK只读反查通过，桥已STOP
- 状态：已修正

- 再犯 2026-11-03：内存QA启动脚本的D盘boot备份路径出现退格，File.WriteAllText报Name has invalid chars，发生在任何偏好/Play修改之前。

- 再犯 2026-12-07：盘根查找脚本使用 r 前缀且以单个反斜线结尾，解释阶段 SyntaxError，路径盘点没有执行。
