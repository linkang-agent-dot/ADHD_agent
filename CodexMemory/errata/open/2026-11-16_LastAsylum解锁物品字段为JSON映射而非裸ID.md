# LastAsylum解锁物品字段为JSON映射而非裸ID

- 日期：2026-11-16
- 现象：关联验证把mapskininfo.unlockItem当裸字符串导致断言失败
- 根因：已读到字段但验证未按结构解析
- 处理：按JSON映射取物品ID再与item跨表核对，保留原始字段结构
- 状态：已修正
