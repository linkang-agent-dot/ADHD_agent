# SimpleAnimation原prefab可同时有原生辅助Animator

- 日期：2026-11-19
- 现象：10011渲染/Default动画时钟正常，但1个Simple加2个Animator被一对一计数假设拒录
- 根因：未用原审计已列的Animator2；第二个是原Eff_zhucheng_ganenjie同长单状态循环，不能省略也不该误拒
- 处理：按原Animator数量和Require组件补建数校验，附原单层/单状态/无转移/同长原clip证明；运行每帧核原controller/clip/hash/速度并全部原生播放
- 状态：已修正

- 再犯 2026-11-20：4个原本禁用Simple的Timeline根被统一要求Default时钟走完而拦截

- 再犯 2026-11-20：16004准备Nova原链时漏restore-simple-animation，原脚本白名单拒绝
