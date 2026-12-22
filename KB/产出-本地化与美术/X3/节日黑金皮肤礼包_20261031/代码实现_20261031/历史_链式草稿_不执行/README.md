# 黑金皮肤礼包代码接管

目标：前7天限购一次的$49.99黑金皮肤礼包，独立展示手办换装视频、皮肤主商品与额外加赠，支付和发奖复用现有链式礼包。当前为代码交付，未投放。

## 用户已定

- 鉴赏证赠值按礼包2081006现价$19.99，不改其价格。礼包本身$49.99。
- 已持证不额外补偿；Privilege 120从购买时重新计时21天，不称作叠加或延长。客户端不另发道具。
- 黑金属性照抄原皮103602：PropType=220001、PropNum=5000、Power=40000、SkillList为空。另建皮肤与获得道具，原皮不改。
- 无哈妮不隐藏礼包。查看皮肤复用UIHeroSkinPreview，已有RefreshObtainHeroBtn/OnBtnObtainHeroTrigger处理“获取英雄”。
- 取消$9.99尾段冲刺。

## 代码落点

隔离分支 `feature/blackgold-skinpack-20261031`，目录 `C:/x3p-wt-blackgold-skinpack-20261031`；未提交、未推送，不修改共享Editor源码。

| 文件 | 职责 |
|---|---|
| client/Assets/Scripts/UI/Package/UIBlackGoldSkinPack.cs | 主商品/赠品、服务端倒计时、限购、标准支付、皮肤预览、封面与视频生命周期 |
| client/Assets/GameMainLogicEditor/Tools/BlackGoldSkinPackBuilder.cs | 从UIPackCommonPop与VideoRoot克隆独立prefab，不修改原模板，不覆盖已生成资产 |
| client/Assets/Scripts/CSShared/Game/Const/GiftConst.cs | 新增mode10常量；既有0—9行为不改 |
| client/Assets/Scripts/UI/Tools/UIHelper.Activity.cs | 活动入口、礼包实例入口两个Show路由 |
| client/Assets/Scripts/UI/Tools/UIHelper.Pay.cs | 自动弹窗Push路由 |
| client/Assets/Scripts/Entity/Player/Gift/GiftNavigator.cs | 获取途径Resolve/TryGoTo路由 |

两张新脚本.meta已配齐。8文件补丁：`黑金皮肤礼包_代码.patch`；对应SHA见`代码文件清单.json`。公共路由只在mode10命中新分支，原路径保留。

## 配置接法

1. 新HeroSkin以103602为属性源，Group=1036，新增获得道具（原道具5303602不复用）。HeroSkin.ObtainItemID与新道具UseEffect=22、UseParameter=[新skinID,-1]相互对齐。
2. HeroSkin没有独立“染色”标签字段；CollectTxt原皮为“史诗”，不能为了标签覆盖品质。礼包专用DyeLabel用多语言文本显示“染色”。
3. 新ChainPack：CustomParameters=[10,新皮肤ID]，PackList只挂一个新包；不借用预购mode9。
4. 新Pack：现金49.99价档、BuyCount=1、Privilege包含120。Content的第一项必须为HeroSkin.ObtainItemID；后面才是宝箱与养成。客户端校验主商品和权益配置，缺失时关闭并报明确日志。
5. 宝箱、养成数量未定，本轮不编造。鉴赏证通过Privilege发放，不把“证书道具”加进Reward冒充开通。界面独立列赠证价值和重新计时说明。
6. 服务端活动/ChainPack时间必须锚黑五活动开始，7天截止；UI直接使用gift.startTime/endTime，不按玩家打开时刻开始七天。TimeCycle还是iGame部署由排期负责人对齐。
7. 新Pack加进黑五各期累充RechargePointPackWhitelist；目前尚未生成新包ID，因此本轮没有写白名单或部署。

## 视频与派生资源

- ChainPack.Video填正式视频DK；Pack.RoleImg填单独首帧封面的图片DK。先await封面加载，再播视频；失败保留封面。
- m_IsLoop=false、m_NeedRelease=false：沿现有UIVideoPlayer.HoldLastFrameOnFinish停在末帧。播放静音，不暂停场景BGM；ScaleToFit保构图。
- 关窗使用HideEmbedVideo；异步封面加载有请求版本号与OnHide取消校验，旧请求不能写回新页面。购买刷新不重播相同视频。
- 视频制作归另一窗口，未由本轮改写。正式视频、封面、立绘、英雄卡、头像、选择展示与DLC清单须全部补齐；英雄卡按现役头部基准线验。

## 验证与未做

- `代码编译.json`：以共享客户端真实GameMainLogic.rsp离线完整编译，只替换隔离分支五个源路径；exit0。输出全部写E:/BlackGoldSkinPackCode_20261031，没有触发共享Editor重编译。
- `工具编译.json`：真实GameMainLogic.Editor.rsp追加Builder，完整离线编译exit0。
- 已亲核：2081006→PackPrice111→Dollar1999；Privilege120 Duration21d；103602属性；HeroSkin字段；现有获取英雄按钮与末帧保留代码。
- 尚未实机验证：Prefab生成、最终布局/多语言、真实下单和领奖、已持证21天重置、七天截止、累充计数、视频加载失败/末帧及DLC。离线编译不冒称这些已通过。

下一步：数值确定赠品并分配新皮肤/道具/包ID；接资源与配置，多语言按`多语言待录入.tsv`录入；在完整客户端运行菜单`Tools/BlackGold Skin Pack/Build New Prefab`，再按真实活动实例ID调用`UIHelper.OpenChainPackByGiftID(id)`验未拥有英雄/已持证/售罄/到期/关窗重开。确认DLC与服务器配置热更版本后再投放。
