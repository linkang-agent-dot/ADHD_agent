# Protobuf FieldDescriptor需按本机版本读取repeated属性

- 日期：2026-11-03
- 现象：只读配置三方增量候选脚本访问FieldDescriptor.is_repeated报AttributeError，未写共享环境
- 根因：本机protobuf5.29.6的upb描述符没有is_repeated，接口未先核版本
- 处理：确认label和LABEL_REPEATED均存在后改为f.label == f.LABEL_REPEATED，重新在新候选目录构建；不改旧过程稿或共享bytes
- 状态：已修正

- 再犯 2026-11-04：只读描述符时is_repeated属性不存在

- 再犯 2026-11-14：只读二进制核对脚本访问FieldDescriptor.is_repeated失败
