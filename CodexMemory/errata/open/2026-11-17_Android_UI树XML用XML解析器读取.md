# Android UI树XML用XML解析器读取

- 日期：2026-11-17
- 现象：对AWM导出的initial-ui.xml误用json.load导致JSONDecodeError
- 根因：未按文件格式选择解析器
- 处理：后续UI树用xml.etree.ElementTree，原始XML保留；APK身份独立读二进制manifest
- 状态：已修正

- 再犯 2026-11-19：华为自有工具getFilesDir成功但请求98691字节仅写入31229字节，Unity停在load且无完成文件
