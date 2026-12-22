# AI只看原始proto误报Ack缺自动注入errCode

- 日期：2026-11-09
- 现象：pf-robot note887636称PrepareGiftCouponAck/GetGiftCouponRLevelAck无errCode导致编译失败，建议改业务字段号。
- 根因：审查仅diff而未读本仓官方TokenExtensions.Tokenize自动为所有Ack注入errCode=1004的生成约定。
- 处理：核生成器注入源码、生成类errCode与8032编解码、两端0错编译；不改线协议号，c96e4d7400d补仓内说明并更新MR描述后重触发AI。
- 状态：已修正
