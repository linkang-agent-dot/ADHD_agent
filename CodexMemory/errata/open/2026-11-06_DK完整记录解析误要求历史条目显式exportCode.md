# DK完整记录解析误要求历史条目显式exportCode

- 日期：2026-11-06
- 现象：自建DK三方解析器预检遇历史winecup条目缺exportCode而停止，尚未写入工作树
- 根因：把常见字段当作所有Unity历史记录必有字段，未保留序列化缺省
- 处理：保持完整原始记录；必需type desc guid，其余exportCode允许缺省，不补写既有字段
- 状态：已修正
