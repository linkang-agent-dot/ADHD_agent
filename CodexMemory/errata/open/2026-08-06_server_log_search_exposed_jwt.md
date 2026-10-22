# MR1183 服务端日志检索：宽搜玩家 ID 带出 JWT

- 时间：2026-08-06
- 场景：从本地 GameServer stdout 中补购买/发货证据。
- 错误：把玩家 ID `28297` 作为宽泛搜索词，命中了 `LoginReq` 全量载荷，工具输出带出 accountToken/JWT。
- 原因：登录日志包含完整认证载荷；按玩家 ID 搜全日志会跨入敏感事件，不能用于一般购买取证。
- 处置：后续只搜精确业务 marker（`OnBuyGiftReq/NotifyDeliveryGift/EndowReward/BuyGiftAck`）并限制到购买时间后；不复述、不保存、不传播 token 内容。
- 防复发：任何服务端日志检索禁止仅用 playerId/userId；必须同时限定业务关键字或时间/行号，先抽取匹配行类型再输出。
