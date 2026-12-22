# 阶段录屏原生点击缺少ScrollRectFilter按下事件

- 日期：2026-11-02
- 现象：限定列表后仍无领奖请求；两段失败片保留。原先根据free父名判断每日礼包的结论被推翻，free是回收池重命名。
- 根因：ScrollRectFilter要求先PointerDown设置点击时间，单独PointerClick被超时条件丢弃。
- 处理：源码核实PointerDown→PointerUp→PointerClick序列；不改业务代码，不绕过过滤器。
- 状态：已修正

- 再犯 2026-11-20：9个卡位均已绑定监听，但仅发PointerClick未打开详情
