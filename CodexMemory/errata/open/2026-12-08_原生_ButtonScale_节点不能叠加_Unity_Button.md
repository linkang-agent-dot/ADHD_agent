# 原生 ButtonScale 节点不能叠加 Unity Button

- 日期：2026-12-08
- 现象：进入R6换装时两个Selectable冲突导致NRE
- 根因：现役 ButtonScale 已继承 Selectable
- 处理：保留现役ButtonScale，用UIHelper.AddListener绑定点击；桥使用同一目标down/up/click
- 状态：已修正
