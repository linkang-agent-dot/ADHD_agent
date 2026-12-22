# 导出白名单字段是repeated不是Vals包装

- 日期：2026-11-04
- 现象：反解ActvOnline.bytes时Whitelist.Vals报AttributeError
- 根因：未先查生成proto字段真实类型
- 处理：读取DESCRIPTOR确认白名单为RepeatedScalarContainer，直接list；反向索引包装另读字段
- 状态：已修正

- 再犯 2026-11-04：Item11001的60秒断言失败，导表本身exit0
