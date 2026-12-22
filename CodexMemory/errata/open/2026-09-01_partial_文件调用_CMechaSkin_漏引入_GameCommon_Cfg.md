# partial 文件调用 CMechaSkin 漏引入 GameCommon.Cfg

- 日期：2026-09-01
- 现象：UIMechaSkin.SpecialInspect.cs 编译报 CS0103 CMechaSkin 不存在
- 根因：新增剧情标题拼接时在 partial 文件使用 CMechaSkin，但该文件没有 using GameCommon.Cfg
- 处理：补 using GameCommon.Cfg 后重新编译
- 状态：已修正

- 再犯 2026-11-02：只读皮肤探针猜MechaDisplayKey在GameCommon.Mecha，编译拒绝未执行。

- 再犯 2026-11-23：离线完整客户端编译CS0103 GiftData不存在，新现金路由引用了同partial另一文件已有的类型
