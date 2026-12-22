# QA运行脚本直接访问受保护Meta.Data

- 日期：2026-11-23
- 现象：CodeDom编译拒绝PayMeta.Data，只有GM服务端模式已改
- 根因：沿用替身测试里的公开Data假设，没有按真实访问级别反射
- 处理：用真实protected Data getter反射同步受控QA缓存，保留服务端GM证据；不伪造Ack
- 状态：已修正
