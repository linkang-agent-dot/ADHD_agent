# 钓鱼成就礼包横滑与完整行军套装预览

当前：本地源已接入，共享Unity实测通过；提交与df上传另见后续回执。

- 真实礼包入口：FishingGameNavigation.ShowAchievementPacks → UIMonopolyAchievementPkg；旧UiFishingPackage不是用户截图入口，试改已精确还原。
- 根因：奖励根节点505.18宽同时挂HorizontalLayoutGroup和RectMask2D，无横滑；五个实际道具需要572.44宽。
- 修复：仅BindFishingData启用包裹viewport，原生奖励/购买/锁态绑定不变；横拖原生ScrollRectFilter消化，竖拖交给外层LoopScrollRect。BindData普通成就模式还原父链、宽、Mask及原Filter。
- 实测：横滑x=0→-67.26且外层y不动；竖滑外层y=0→162且内层x不变；尾项180112点击真实打开纪念卡预览；关闭重开x=0；普通绑定恢复505.18宽及所有原Filter，再回钓鱼为572.44宽。
- 行军：15174高级皮肤32预览完整Suit1002/FinalSkin36；模型DK_Ship_JuneSuit2025_All的JuneSkin2025A、JuneSkin2025B、Fx_zhucheng_haitun_waigua均active。普通皮肤1回归DK_LargeShip_01，无套装残留。
- 编译：7627源/343引用，0错误，305既有警告；共享MVID见runtime-ready.json。
- 连续实机：runtime-real-v1.mp4，141帧/26.3秒；recording-review.png为录屏逐秒自验索引。

总榜奖励已由只读运行时证实前20名为高级15174；其预览当前排第8。下一步只调整4组DisplayOrder使其首位，不替换Reward整表、不改实际奖励与数量。
