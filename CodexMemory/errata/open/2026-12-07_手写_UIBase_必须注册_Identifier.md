# 手写 UIBase 必须注册 Identifier

- 日期：2026-12-07
- 现象：Unity 编译通过，实际 Play Boot Exception，未发 GameServer LoginReq
- 根因：UIActvCollectCardEntry 缺少启动期必检的 IdentifierAttribute，SDK 已取到 QA 但框架启动中止
- 处理：给手写 UIBase 分配当前未占用的 Identifier，再做 native 重新编译和真登录
- 状态：已修正

- 再犯 2026-12-07：GameMainLogic 编译零错但 UICollectCardFestival 触发 Boot Exception: type has no IdentifierAttribute，QA 无法进入 3080

- 再犯 2026-12-09：3080 Play 的 SDK 已选专用 QA33566，但 GameServer 首个登录请求仍是 32693。Play 前改偏好未保证 Play 侧生效。

- 再犯 2026-12-10：R16通过C#编译但原生启动弹窗显示 UICollectCardTriggerOfferPage has no IdentifierAttribute，3080未收到登录。
