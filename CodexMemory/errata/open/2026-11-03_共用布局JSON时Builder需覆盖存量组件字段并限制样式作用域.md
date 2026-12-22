# 共用布局JSON时Builder需覆盖存量组件字段并限制样式作用域

- 日期：2026-11-03
- 现象：Builder首版漏应用现存Grid的cell等edit，fill初值与离线YAML不同，全树ButtonScale重画侵入原生商店整卡及隐藏WineCup
- 根因：只核新建node未逐属性核现存edit，样式传播未限定旧原型面板
- 处理：ApplyFields仅字段存在时更新Grid和CSF以保留原fitX；fill初始统一0；StyleBaseTree仅作用SlotPanel/DailyPanel/RulePanel，不改变Shop/Stage/隐藏WineCup；root统一离线csc
- 状态：已修正
