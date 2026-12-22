# SimpleAnimation主城不能套PS-only循环发射器筛选

- 日期：2026-11-19
- 现象：10011准备成功但10013准备IndexError空eligible列表；原10013 PS全部loop=false
- 根因：把PS-only的循环主发射器前置条件扩到由原Default动画驱动的非循环PS
- 处理：保留失败目录作诊断，先切10011已支持闭环；10013按原Default clip周期与原生一次PS处理，不改loop标志
- 状态：已修正
