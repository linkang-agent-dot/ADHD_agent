# Unity离线Roslyn必须载入项目source generators并引号包住路径

- 日期：2026-10-30
- 现象：全量业务离线编译HudTypes和Msg成员缺失，补analyzer时含空格路径被拆成源文件
- 根因：省略Unity项目CodeAnalyzer导致生成字段不存在；rsp参数路径未加引号
- 处理：从csproj读取真实Analyzer并逐个带引号传入csc；只在隔离D盘生成输出
- 状态：已修正

- 再犯 2026-10-30：3740首次用旧rsp全编客户端，出现HudTypes及MessageMgrEx生成成员缺失；同WT完整HEAD源加WT覆盖并挂真实Unity source generators后收敛并编译exit0。

- 再犯 2026-11-03：复用已通过rsp却将输出改成client.dll，出现53个HudTypes和错误码生成字段缺失

- 再犯 2026-11-03：复用R4 compiler rsp将输出改名client.dll，导致HudTypes和mErrCodeIndexName等53项生成成员不存在

- 再犯 2026-11-04：隔离编译包装器只识别-r/-analyzer，遇到Unity rsp的/additionalfile只读生成器输入时安全拒绝，尚未运行编译器。

- 再犯 2026-11-04：首次隔离全量编译53错，首三行CS8034显示三个Analyzer都加载失败，继而HudTypes和mErrCodeIndexName生成成员缺失。

- 再犯 2026-11-17：旧KB编译脚本全量53错，HudTypes和mErrCodeIndexName缺成员
