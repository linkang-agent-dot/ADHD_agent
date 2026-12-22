回复 AI 审查 905477（对应提交 `986b847ea6d`）：

**1. 重复卡返还失败只记日志 → 已修。**
`HandleEndowItemDatas` 对普通道具、`needOverflow=true` 时，唯一的失败路径是入库预检 `CheckStorageContainEnoughForList` 失败（道具配置缺失或联盟资源），溢出部分走邮件，不会失败（`StorageMeta.Endow.cs:213-220`）。
现在 `TryStartBookPrestige` 会先按当前持有数预演返还，并用同一批道具做 `CheckStorageContainEnoughForList(..., true)` 预检，预检失败就直接返回错误码：不清卡、不推进轮次。预检通过后，清卡和返还在同一帧、同一存储状态下执行，因此不会出现「卡被收回但回收币不到账」。
不另做持久化待发队列：同一预检已覆盖唯一的失败面，且手动回收 `DoRecycleCard` 也是同样的入库方式。

**2. 续轮页奖 / 整本奖忽略 `EndowReward` 返回值 → 与原生首轮一致，本次不改。**
原生首轮的 `DoGetCardCategoryReward` / `DoGetCardBookReward`（`ShopCardGalleryMeta.Msg.cs` 367-406）同样是先置领取标记、再 `EndowReward` 且不检查返回值。续轮奖励 ID 在允许续册前已校验 `CReward.Instance.RewardInfos.ContainsKey`（`Prestige.cs` 35-49），`needOverflow=true`，失败面同上。如需统一改成「待发 + 补偿」，应作为卡册系统整体改造另立单，不在本 MR 内只改续轮分支。

验证：服务端 0 错；`CardBookPrestige.Tests` 30/30。
