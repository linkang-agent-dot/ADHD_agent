> 接管更正：共享协调文件已按用户20:34指令将UI归Claude。本目录为Codex已录制的候选，三文件未提交；Codex已停止源码与Unity操作。不得自动覆盖Claude后续新稿，详见移交Claude_后续差异回执.json。

# 用户20:22意见：头像预览、紧凑弹窗、品质背景

当前优先入口为本目录连续MP4（约90.8秒）与六态截图。旧“Claude第4轮通过”已被用户本轮意见覆盖，本次技术自验不代替用户视觉复看。

## 实际改动
- 两入口复用UIActvCumRecharge原生HeroBtn头像框，读取黑金103603的skinCfg.DKHeadIcon（DK_Img_C_H_36_Skin03），头像下使用现役Text_Hero_Skin_Show“皮肤预览”，点头像走UIHelper.ShowHeroSkinPreview。旧金色长条文字按钮已移除。中/德/俄单行，头像说明使用栏宽200、最小18号；俄语实际18号，preferredWidth188≤200。
- 弹窗按视频/购买控件约束收紧：root790×1740→720×1780，视频643.5×1144→664.875×1182；左右棕色空隙约73→28（减少约62%）。视频下紧接头像+三格赠品，按钮跟随；赠品标题只覆盖三赠品列。W4原生Pack19243真实入口截图/节点以及旧版/W4/新版三图对照均在本目录，没有把皮肤素材比例拉伸。
- 鉴赏证从默认褐色frame替换为和钻石同套的img_cm_bg_iconkuang_gold：原生金色品质底，不只是边框或描边材质。保留x1和权益提示，无伪造道具ID。
- 录像、封面、真人手完整保留，SHA复核未变；旧“无手封面”待办已按用户最新意见撤销。价格/支付逻辑及500角标均未改，录制账号沿用原生现金mode1。没有购买/发奖；为W4密度对照只临时打开本地19243礼窗，购买次数仍0。

## 验证及范围
两程序集按当前Editor真实rsp完整编译exit0；CN/DE/RU两入口六态文字宽高/单行/头像及品质底实读通过；两入口均真实Raycast命中头像→皮肤预览→返回，4次首命中记录齐。连续实机按x3_game_rec+x3_review_rec，完整28秒换装接舞，源采集约26fps、输出30fps，两片全片解码exit0；不作真机性能结论。
GUI inspect/finish证据与同轮源码SHA齐；正式赠品数量、正式ID、DLC和真实商店支付不因本轮UI自验放行。此次源码UI/Builder/prefab三文件镜像main和礼包WT，基线37ec7f2，新增三文件仍未提交，等原MR4801追加与新一轮视觉评审；其他窗口的GiftNavigator/UIHelper.Activity/UIHelper.Pay在途改动哈希保留，未夹带。

## 接管 / 换皮
保留HeroBtn的头像→ShowHeroSkinPreview链路、 caption按栏宽单行量宽且字号下限、品质背景的填充资源、9:16视频与首帧cover一致和布局约束。换皮只换skinCfg/DK/已有文案key及真实赠品配置，重新核最长语言和实际格数。图标外框不等于品质底；克隆原生头像时必须显式激活Avatar/Icon，caption放到独立下方空间。
过程片、14号小字的第一轮片和preflight调整只在E:/X3BlackGoldIconReview_20261031_2022留存，不作当前交付；本目录仅FINAL后缀新片。
