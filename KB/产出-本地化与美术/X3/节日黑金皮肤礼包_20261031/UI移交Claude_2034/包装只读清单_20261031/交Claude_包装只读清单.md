# 黑金礼包包装：只读交接（20:25延迟指令）

目标：保留现有结构，替换线框感的平涂底/细边框，复用现役件补黑金包装。当前归属为Claude；20:34用户接管优先于本条20:25派送。本窗口没有为本条修改源码/Prefab/Spirits，没有操作Unity/Bridge/Play/GM。

## 已核对的素材

路径共同前缀：C:/x3-project/client/Assets/Res/UI/Spirits/。尺寸、GUID、spriteBorder详见assets.json；asset_contact.jpg为本轮只读缩略复看。

|部位|现役素材|使用边界|
|---|---|---|
|黑金纹理底|CardBookFestival/hb_book_black.png（1080×1440）|完整书本，含左书脊和角花；整件使用需保持比例，不能当任意比例底纹拉伸。|
|黑金纹理面板|CardBookFestival/festival_page_black.png（1010×1180）|斜线纹理、金框；四边border=0，不具备现成九宫格参数。|
|加赠标题横幅|CardBookFestival/hb_title_banner_black.png（620×160）|已有卷轴金边和纹理，可作为加赠标题包装候选；长文仍单行缩字。|
|小牌框|CardBookFestival/hb_tag_black.png（200×208）|竖方牌，不宜横向硬拉为长横幅。|
|完整橱窗|CardCollectionV2/img_card_v2_festival_frame_blackgold.png（280×486）|含牌匾、立柱、底座和透明内窗；不是通用视频九宫格金边，直接全屏拉伸会压坏比例。|
|底板牌框|CardBookFestival/hb_plate_black.png（300×420）|自带拱顶、内部水平分隔，不能直接当通用视频窗口边框。|
|每日黑金条|CardBookFestival/festival_blackgold_text_plate.png（2048×880）|整条图含左侧小框和右侧大片留白/外部白区域；不应原样套加赠区造成再次叠框。|
|现役窄条|Pack/img_Main_gift_bg.png（76×52）|border左右32，深灰圆角窄条；本身不能解决黑金厚框包装。|
|倒计时图|Common/Shared/img_gift_time.png（40×40）|实际是时钟ICON，不是倒计时底板。请从UIPackCommonPop追实际底板组件。|

现役外框参考：Assets/Res/UI/Prefab/Package/UIPackCommonPop.prefab；LargeImages/Pack/img_gift_bg_tc_8.png为W4羊皮纸斜边底板，border上下312/601。参考实机：C:/Users/linkang/Pictures/X3验收/X3-9月周年庆/周年录屏/WEEK4-皮肤礼包.png。

## 留给当前owner的实现/验收

- 布局不动，优先外框纹理、视频厚金压边、加赠横幅和纹理底、购买按钮底座；不新画。
- 预览入口沿用HeroBtn皮肤头像+Text_Hero_Skin_Show；证书使用与其他奖励相同的品质底/×1；500角标保持。
- 上述素材多为border=0：需要当前owner按原生组件使用或明确保护角花比例，不能简单设置Sliced就声称完成。
- 真人手、封面、28秒视频均不改。
- 新包装仍需弹窗/页签×中/德/俄的连续实机录屏。此前90.8秒头像候选不含本轮包装，不作新包装验收。
- 前轮三文件候选未提交，交接见同项目交付_头像预览紧凑品质底_20261031/移交Claude_后续差异回执.json。不要拿旧20:36快照覆盖Claude当前源；采用前先比SHA。

本条状态：只读素材核对与交接完成；包装实现、提交、连续实机复验均未由本窗口执行。
