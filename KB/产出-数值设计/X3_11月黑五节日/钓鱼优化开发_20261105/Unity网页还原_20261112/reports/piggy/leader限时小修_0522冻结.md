# 05:22冻结：猪关闭与奖励展示小修

root需要集中重编一次：**本轮仅改独立WT的UIMonopolyPigBanck.FishingGame.cs，已冻结未验。** SHA256 `a763ef98ba0f727cb160d0ea86cf80e5d039cb58a9d0649db9110072cdf2eb46`，机器指纹另见 `leader-polish-source-sha.json`。

## 实际排查与改动

输入是 `views-final3/05-piggy-tier1/2/3.json`。root已把真实关闭/数量/品质节点合并根inspection，落笔前inspect通过。

- 原CloseButton为透明白Sprite根，孩子分别是Common_Button_GraphicBg与Common_WhiteImg_battle；原点击Listener在根。现保留该根与64×64位置，仅将根图替换现役 `Assets/Res/UI/Spirits/Common/Shared/img_cm_zhizuo_guanbianniu.png`。该PNG已先亲看，确为棕圆底金X。旧两个图像孩子只隐藏，不删除、不改事件。
- 真实奖励节点均是ItemUnitView，数量绑定amountText，配置ID来自tempIDValView.CfgID。原Refresh(EndowItemData)在展示层生成x129/x10,000等字符串。本轮只在末端移除显示前导x或×，保留逗号、金额、ItemID与原奖励对象；不会改EndowItemData或数量。
- 鱼饵格按 `tempIDValView.CfgID == GetFishingGameConfig(mActivityId).BaitItemID` 识别，不按“第一个格子”猜。通过现役 `SetFrameSprite(DisplayKeyConfig.DK_Bg_CM_Item4)` 改金框；同一接口已用于原ItemUnitView与FishingGameQualityArt，最后请求会覆盖原品质框的待加载请求。宝石/VIP的原框及描述不动。
- 为共用窗口Hide恢复：记录关闭图的sprite/type/PPU/preserveAspect/color/raycast、旧孩子active以及原数量文字；恢复前将本轮TFWImage异步请求置0，避免晚到金框覆盖已恢复状态。既有坐标/父级/组件恢复路径继续使用。

## 未变与检查

三档CD幂等顺序、gift.endTime、价格、支付资格、真实奖励、VIP小描述和其他活动的刷新分支未改；无主仓、Unity、bridge、配置、生成媒体、编译或提交操作。

owned `git diff --check` exit0，源SHA已交root。尚无本轮新实机，不能用final3旧图证明通过。root本轮重点看：圆底金X无旧图重影且可关闭；三档数值129/323/643等及10,000/25,000/50,000去x且数值不变；仅鱼饵格按要求金框；CD仍全部可读；Hide/重开及非501复用恢复原图、前缀和组件。
