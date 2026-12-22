# WOS外显枚举关联应按type而非内部id

- 日期：2026-11-17
- 现象：WOS skin_config.skin_type=12在skin_type.id中无对应，构建报错
- 根因：枚举表同时有内部id和type，业务使用type值，不能用id关联
- 处理：按已读取的skin_type.type映射中文名，覆盖12类；缺键直接报错而非猜类别
- 状态：已修正
