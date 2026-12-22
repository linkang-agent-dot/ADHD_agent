# 钓鱼3749 df交付唯一入口

用户关心：礼包奖励能滑动看到最后一个，全服榜高级行军点开有套装效果，规则页沿用现役活动样式。

## FINAL
- 分支 feature/fishing-rules-page-df-20261116，基线 origin/dev_festival 0e004d9ac702671917f3dc85391639abb51bd16e，提交8296c065b20199e9c3da257d94074708ab1ad60a、2f7f74d216fd8477a7471b53248e399b7e4a69ee。MR另见mr.json（创建后补）。只提df，不合并。
- 规则3页签：UIActivityFishGame.RankColumn构造本地化内容；UIRuleDesc.Pages可选表格按字体测列宽，原RuleIds路径保留。24新短键+此前22键，16语齐；中文稿已获用户“规则这个可以了”。英文高阶轮统一Elite。经典11007与德语切换已回归，最终恢复cn。
- 礼包：真实入口UIMonopolyAchievementPkg.AchievementPkgItem.BindFishingData，不是退休UiFishingPackage。SetFishingRewardScroll包装原奖励根，横向消费、纵向转发LoopScrollRectBase；普通BindData恢复原布局和原过滤器，行复用重置滚动。
- 全服榜：10072106→2086→前20名组82062182..185本来就是高级15174。RewardPreviewLimit=1且排序首项是主城，故只交换各组高级与主城DisplayOrder（共8格），不改道具或数量，不用0。
- 套装：UISkinPreview.RefreshEffectTypeShipSkin对船体与部件统一查ShipConst.GetSkinSuitCfgOfSkin，Suit1002→FinalSkin36→DK_Ship_JuneSuit2025_All，按配置启用JuneSkin2025A、JuneSkin2025B、Fx_zhucheng_haitun_waigua。异步版本令牌防串台，普通skin1无残留。不得按15174硬编码模型。

## 验证与发布
- 官方全量ExportTable：独立WT运行，2f7f74d，exit0；完整命令/cwd见export-result.json，日志full-export.log。
- 离线客户端7630源/343引用，0错误/305既有警告；仅Text两格在编译后变动，C#字节等同。
- 共享Unity QA32693/sid3080，真实HUD入口、三个页签/关闭重开/DE/经典规则/真实总榜item15174点击/礼包双向拖动/普通皮肤回归，production-runtime.json error=null。
- production-runtime.mp4是连续302帧/约30.1秒实机；contact-review.jpg为自看片采样。rules-level-stable.png排除切页瞬时字体截图问题。gui-evidence通过finish/complete。
- 发布方式DLC+配置；无服务端代码/协议改动，无需服务端部署重启，不改MESSAGE_VERSION。生成i18n/Reward bytes只用于本地受控验证，绝不入MR。云翻译表OAuth401尚未同步，不能说云表已更新。

## 保留/范围边界
- 当前主仓新腿修正视频仍为本地待复看，不在本MR。MR保留旧!5566视频基线，两段仅整片压码率过现役门禁，720×1280/24fps/61帧/2.541667s不变；不得把本次MR说成新腿视频已上传。
- D:/X3Worktrees/fishing-consolidate-df-20261116里的他人三份WIP保留；本MR排除其未完5条CN/EN原型键。
- 主仓其他脏改不动；最终WT不含任何ProtoGen bytes/MD5/VersionControl。
- 主仓缓存增量接入和备份见E:/X3FishingDFDelivery_20261116/production-install.json、production-backup；禁止整份导表覆盖共享缓存。

## 换皮清单
骨：原生规则页签/滚动/经典RuleIds，原奖励ItemUnitView和购买锁，通用套装模型加载及版本令牌。
皮：Farm品质Point、OrderQuality轮次权重和等级段奖励、Text内容、ShipSuit节点/DK、榜单Reward组。换主题只换配置/文案/资源；先追真实入口与引用链。

## 历史
E:/X3FishingDFDelivery_20261116根目录production-runtime.*为中途失败断言记录，不能作最终通过证据；FINAL为本目录从run-v2归档的同名文件。旧图/旧分支未删除。


## 最新交接状态：独立MR已撤回
迟到的leader20:04撤回指令于本轮收到；!5696已关闭、未合并，由linkang-18统一整合。功能分支及本地commit保留供取用，不再推送/开MR；原ba54a886593、60a99413c7f仍在local/df-20261114历史中，共享主仓未切分支。详见withdrawal.json。候选代码2f7f74d已含8296c065；因该候选合并此前钓鱼基线，不应将整个提交盲目cherry-pick进另一整合分支，Text仍须row_sync搬行。
