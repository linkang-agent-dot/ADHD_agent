# 黑金皮肤礼包：本地接入交接

> 20:22最新状态：第四轮界面通过已撤回，**界面待第5轮**。待改：皮肤ICON预览（参照私密皮肤累充）、减少弹窗棕色空白、鉴赏证品质背景。MR4801保持WIP，旧37ec7f2cf96保留已提交快照，不代表当前界面通过。真人手已被用户接受，从待办移除；其余事项按原范围保留。



接手人需要知道：最终代码与资源在哪里、如何配同一礼包的双入口、哪些实测通过、哪些仍不能投放。

## 当前可用内容

代码和资源已接入 `C:/x3-project/client` 的共享 Unity；最终源两程序集完整离线编译 exit0，并在实际 Play 中验证。交付工作树为 `C:/x3p-wt-blackgold-skinpack-20261031`，分支 `feature/blackgold-skinpack-20261031`；整包已提交并核实远端SHA：`37ec7f2cf96`，MR !4801→dev_festival_11（按18:41最新要求保持草稿）；未合主线，真实commit/远端/MR状态见 `../交付_整包提交_20261031/FINAL_证书左栏现金模式/提交回执.json`；未发DLC。28份代码/资源/配置文件的最新补丁及SHA清单见 `../交付_整包提交_20261031/FINAL_证书左栏现金模式/整包交付清单.json`。主仓其他在途改动未复制到补丁。

预览明确复用 `UIHelper.ShowHeroSkinPreview(skinID)` → `UIHeroSkinPreview`；点视频或页签预览按钮走同一现役逻辑。旧文档的 UIGetHeroShow 买前预览已废弃；购买后游戏自行弹 UIGetHeroShow 属原有到账流程。

|文件|最终职责|
|---|---|
|UIBlackGoldSkinPack.cs|弹窗与活动子页共享View/prefab、标准购买、服务端倒计时、预览、封面/视频、动态赠品格、售罄/到期刷新|
|BlackGoldSkinPackBuilder.cs|由单礼包壳生成独立Prefab，复用VideoRoot，静态补件引用；不改原模板|
|GiftConst.cs|新增Pack.UIType=6 → UIBlackGoldSkinPack|
|ActivityMeta.cs|仅87+指定UIOverride且有效礼包可用时，进入UIActvBlackGoldSkinPack|
|GiftMeta.cs|仅UIType6的新增/购买/删除/延迟开始触发父页签刷新；删除前缓存cfgID|
|UIActvMainPanel.cs|空组关闭后立即return，不继续访问隐藏态Data|

动态事件用缓存mShownGiftID识别已删除礼包，不能在删除后只按cfg反查实例。活动页根要避开公用顶部/底栏，当前1080×1920下Root上下留120/220；视频保持9:16 Fit，购买按钮不落底栏下。赠品数量继承主商品模板的横排位置，必须刷新后收回格内且宽度随格宽变动。

## 支付模式与500角标（18:18查链路）

礼包遵循产品既有商店模式。`PayMeta.Data.purchaseMode=2` 时，4,999为实际金砖数量，按钮显示金砖图标，`GiftMeta.ReqBuyGift`进入金砖分支；这不是Editor专用占位。现金模式为1，价格走SDK本地化商店价，缺SDK价格时按`CPackPrice.Dollar/100`美元兜底；给定116/Dollar4999对应$49.99。真机商店价不可由本地美元兜底证明。

本轮验现金展示要用现役`RequestSwitchShopMode(PayConst.MODE_CASH)`，等服务端`ChangePurchaseModeAck`更新模式和界面后录制；已是现金模式不重复请求。不写客户端模式字段，不用`ForceCashDisplay`只换美元文字，也不改全局支付或新增礼包特例。该步由共享窗口owner执行，不购买、不发奖。16:22购买前快照为purchaseMode=1，本地Editor调试不等于商店真实扣款。

价格下500来自累充积分：`RefreshIntegralDisplay/GetRechargePoint`读取`CPackPrice.Points`，对应TaskType900/902及礼包白名单；不是VIP点数。显示取舍仍等用户定，当前保留。源码路径/行号/本轮SHA及验证边界见`../交付_整包提交_20261031/1818支付模式只读核验.json`。

## 业务与配置契约

- 49.99现金直购，前7天限1；黑金新皮肤103603/永久获得道具5303603，属性完全抄103602（猎人攻击+50%、声望40000），原皮不改；皮肤资源/配置依赖 MR !4797，commit fc119cb515988e77577eff920672045ad0c82ab5。
- 鉴赏证赠值按用户定的19.99；Pack.Privilege含120，已有权益按购买日重新计21天，不叠加、不另补偿。无哈妮正常卖，不加提示或隐藏。取消9.99尾端冲刺。
- 新ActvOnline：ActvType87，ActivityBoundPacks仅本新单包，UIOverride=UIActvBlackGoldSkinPack，GroupId为黑五组，ChainPackID为空；同一活动负责自动弹出和节日页签。
- 新Pack：PackType1，UIType6，现金49.99价档，BuyCount1，Privilege120，PopUp=1|2；HeadShowTime与TimeCycleID同一7天TC。缺HeadShowTime会导致关窗后找不到主城入口。
- Content首项为5303603，其他项才是最终数值确定的宝箱/养成。正式新包/活动/奖励ID与数量尚未分配；本轮9901xxx为本地夹具，绝不投放。
- RoleImg=DK_video_skin_pack_honey_blackgold；MainBg=DK_img_skin_pack_honey_blackgold_cover；BottomBg可用DK_img_skin_pack_honey_blackgold_frame。正式包分配ID后，按标准生成TXT_Pack_Name_<ID>，可与TXT_BlackGoldSkinPack_Title合key；不能只配页面标题。
- 部署只用一条路线：独立iGame7天单与黑五同开，TimeController=0，不再让宿主自动重复开启。本轮未部署生产。
- 新包必须补黑五各累充白名单。包/皮肤名、染色、加赠、预览与权益说明均需i18n正式同步。

## 媒体与真实验证

当前UI只以 `../交付_证书左栏现金验价_20261031/` 的92.8秒新片与源指纹为准：证书统一ItemUnitView底框及×1、权益格自定义气泡、不伪造库存ItemID，页签预览与加赠间距36；金底黑字标签放视频左上，标题/加赠/预览绑定后单行缩字；人物静态外铺已去除，封面为同一视频第0帧。两入口中德俄六态、首命中预览/返回及完整播放末帧均已复核。旧16点片仅保留其当时购买/发奖/永久权益证据。

采用已确认的28.0417秒换装+舞蹈片，608×1080、H.264/yuv420p/24fps、无音轨、约5.0MB；封面先出，视频不循环、保留完成末帧、不暂停BGM。源文件SHA见运行指纹。5份礼包媒体DK在本补丁，3份Role DK由皮肤MR负责；无需复制整份共享WIP的DK文件。

历史功能连续片与证据在 `../Unity接入验收_20261031/实机证据/`，不代表最新UI：主流程134.433秒（实采约26.61fps）；补充60.233秒（实采约24.11fps）；MCP实际命中复验另附。输出编码30fps不冒充实采30fps。MCP点击先RaycastAll确认首命中，再派发pointer down/up/click，六次命中证据为real_pointer_hits.json。

已实测：服务端新开自动弹出→完整播放及末帧→点视频预览/返回→关窗从黑五页签找回→页签预览/返回→调试购买→永久解锁、权益120开通、售罄回退→已持证再次开通仍21天→真实重登保留永久皮肤/穿戴103603/权益时间。原设置页CheckCurSelectLanguage刷新后，德语/俄语完整文字可读且未超框。最终换装列表截图包含黑金新卡图及使用中标记。

## 上线前缺项与历史边界

- 正式宝箱/养成数值、新包/活动/奖励ID、累充白名单仍未做；GSheet授权401未同步；客户端DLC及商店真实支付未验。当前仅本地接入与测试完成。
- 目标隔离HEAD的2081006为Price111/19.99；共享组合运行bytes曾为Price116/49.99，不能把测试快照当生产价格。本窗口未覆盖他人组合表，正式导表必须从正确目标分支重建。
- 6个礼包文本key由本补丁负责，5个皮肤文本key依赖MR4797，已移出本补丁避免重复。16语本地接入已逐语言校正，不把来源AI列当中文。
- 首轮主片出现两个同名页签，是GM删除旧活动后客户端仍留旧实例；真实重登已清，最终补片仅一个实例。不得为此改生产活动逻辑。
- 最初两条补录为WIP：8秒片错误要求售罄重登后仍下发实例；29秒片重开前置不足。产品没有因此判BUG，最终以补充验收_FINAL为准。
- 本目录14:31的代码编译/6文件报告是旧阶段证据；当前UI源码/编译/GUI/录屏证据以交付_标签单行补验_20261031为准；最终28文件、补丁和提交回执在交付_整包提交_20261031/FINAL_标签单行。16点证据只保留其当时业务链路范围。
