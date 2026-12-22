# 只读schema探针未处理显式null的Avatar来源字段

- 日期：2026-11-19
- 现象：生成附件器字段映射时对source_avatar_source执行.get报NoneType错误，未写出映射，未改业务
- 根因：使用dict.get默认空dict只兜字段不存在，没有兜显式null；无Avatar的原Transform记录可合法为null
- 处理：读取嵌套来源字段统一用(value or {})；保留Avatar0和原Transform证据，不补造资产
- 状态：已修正
