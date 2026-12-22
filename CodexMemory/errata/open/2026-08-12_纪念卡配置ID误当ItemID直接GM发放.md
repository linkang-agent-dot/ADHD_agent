# 纪念卡配置 ID 被误当成 Item ID 直接 GM 发放

- 日期：2026-08-12
- 任务：给本地 3080 当前玩家发放赛米拉纪念卡 85 的 100 张材料
- 现象：直接执行 `GMAddItem 180085 100`，服务端返回 `itemCfgID: 180085 not existed`。
- 根因：只根据“纪念卡 85 → 常规物品号段 180085”的命名规律推断，未先核对 `Item__Item.tsv`；纪念卡主表与升级组已存在，但可发放道具层漏配 180085。
- 处理：沿 `MemorialCard → MemorialCardLevel → Item(UseEffect=15, UseParameter=cardId) → i18n` 完整引用链审计，补齐 Item 与多语言后再导表、热重载和 GM 验证。
- 防复发：任何纪念卡 GM 发放前先同时确认 `CMemorialCard.ContainsKey(cardId)` 与 `CItem.ContainsKey(itemId)`；二者是不同配置域，不能靠编号规律替代查表。
- 状态：open

- 再犯 2026-08-18：全仓依赖检查报告 Item 5304002 不存在

- 再犯 2026-08-20：通用 TSV→PSCustomObject 解析 Item__Item.tsv 时空字段名导致对象转换失败，部分行列数少于表头

- 再犯 2026-09-02：按记忆直接读取 Item.tsv/ActvExchange.tsv，实际仓库文件名为 Item__Item.tsv、ActvExchange__ActvExchange.tsv

- 再犯 2026-11-02：candidate_matrix探索矩阵把Reward备注列当道具名称，源表备注本身错位过期，导致52003等错名
