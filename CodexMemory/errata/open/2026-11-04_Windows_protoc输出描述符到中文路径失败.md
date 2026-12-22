# Windows protoc输出描述符到中文路径失败

- 日期：2026-11-04
- 现象：protoc22.2的descriptor_set_out使用中文KB目录时No such file or directory，即使Python路径存在
- 根因：本机Windows protoc原生输出路径编码不支持该中文目录
- 处理：先输出到本人WT ASCII临时目录，再按字节复制到KB归档；不改源码不换编解码假掩盖
- 状态：已修正

- 再犯 2026-11-13：正式ExportTable依赖检查通过后，protoc把中文输出路径误解码，报python_pb No such file or directory。
