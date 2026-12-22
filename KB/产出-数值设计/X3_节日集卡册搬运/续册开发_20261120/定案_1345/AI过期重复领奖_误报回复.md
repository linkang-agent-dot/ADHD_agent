复核结论：此条为误报。将服务端持久化字段与客户端显示字段的相反含义混淆了；当前源 commit `9453421d6875ab745b6e907c66df11cf15b10a39` 没有“过期后重领首轮整册奖”的路径。

1. [ShopCardGalleryMeta.IsBookRewarded（290～292行）](https://git.tap4fun.com/x3/x3-project/-/blob/9453421d6875ab745b6e907c66df11cf15b10a39/server/GameServer.Hotfix/PlayerMeta/ShopCardGallery/ShopCardGalleryMeta.cs#L290) 直接返回 `Data.cardBooks[bookId].canReward`。该持久化字段 **true=已经领取**，不是可以领取；同文件298～307行的 `SetBookRewarded` 在正常领奖后也写true。
2. [CardBookPrestigeState.TryExpireRound（39～53行）](https://git.tap4fun.com/x3/x3-project/-/blob/9453421d6875ab745b6e907c66df11cf15b10a39/client/Assets/Scripts/CSShared/Game/CardBookPrestigeState.cs#L39) 的44行把它恢复为true，是保留“进入续轮之前首轮整册奖已领”的防重事实。随后删轮次会回到R1，因此不能把已领标记留成false；这里没有发奖调用。
3. [ShopCardGalleryMeta.CanGetCardBookReward（259～261行）](https://git.tap4fun.com/x3/x3-project/-/blob/9453421d6875ab745b6e907c66df11cf15b10a39/server/GameServer.Hotfix/PlayerMeta/ShopCardGallery/ShopCardGalleryMeta.Msg.cs#L259) 遇到 `IsBookRewarded(bookId)==true` 就返回 `ErrCodeCardBookRewardGot`，`OnGetCardBookRewardReq`127～134行遇错误直接返回，不会执行 `DoGetCardBookReward`。因此过期后即使卡仍齐全，再请求首轮奖也会被拒绝。
4. [GetDataForClient（78～94行）](https://git.tap4fun.com/x3/x3-project/-/blob/9453421d6875ab745b6e907c66df11cf15b10a39/server/GameServer.Hotfix/PlayerMeta/ShopCardGallery/ShopCardGalleryMeta.cs#L78) 才把客户端副本写为 `canReward = !kv.Value.canReward`；持久化true对应客户端false。不能用客户端“true=可领”的语义判断服务端存档赋值。

新鲜验证：本轮定向重跑 `EndClearsRoundRecordsWithoutReopeningFirstRewards`（[测试216行](https://git.tap4fun.com/x3/x3-project/-/blob/9453421d6875ab745b6e907c66df11cf15b10a39/server/Tests/GameServer/CardBookPrestigeTest.cs#L216)）和 `EndDoesNotChangeFirstRoundPlayers`（234行），2/2通过、exit0。前者覆盖R1已领→主动进R2但R2未领→过期：轮次/期限记录清除，整册已领标记仍true，页奖Counter仍1，首得/BP记录不变；重复清理无效果。测试是状态层自动化证据，不冒称真实时钟到期的实机流程已验。

无需修改为false；那样反而会开放首轮重复领奖。本条仅回复证据，无源码改动，默认开关仍0。
