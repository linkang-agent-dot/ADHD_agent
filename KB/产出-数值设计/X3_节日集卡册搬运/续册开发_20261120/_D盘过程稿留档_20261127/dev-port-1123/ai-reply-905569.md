回复 AI 审查 905569（已修，提交见本次推送）：

三条都改成**发放失败时当帧回滚**，不再只记日志：
1. **重复卡返还**：清卡前快照本册卡数、页计数、`bookRounds` / `completedBookRounds` / 整本领奖标记。`HandleEndowItemDatas` 失败就全部恢复并返回错误码，玩家可以原样重试，不丢卡也不丢币（清卡前的入库预检保留）。
2. **续轮页奖**：`EndowReward` 失败时撤回 `AddCategoryRewardCount` 加的那 1 次计数，可重新领取。
3. **续轮整本奖**：`EndowReward` 失败时撤回 `SetBookRewarded`，并恢复 `completedBookRounds`，可重新领取，也不会因此误开下一轮。

没有另做持久化补偿队列：回滚和失败在同一帧、同一份玩家 Data 内完成，没有中间态落盘；原生首轮领奖链路保持不动。
验证：服务端 0 错；`CardBookPrestige.Tests` 30/30。
