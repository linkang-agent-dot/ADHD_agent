---
name: reference_x3_tiered_pack_decoration_video
description: X3 皮肤三档阶梯礼包（UITieredPack）背景大人物 = ChainPack.Video 不透明全屏视频，每款皮肤要专门出图，不能引用立绘或透明拼接视频
metadata:
  node_type: memory
  type: reference
  originSessionId: a8a4ef90-a3ac-46bf-bb3d-fa3ff721dc20
  modified: 2026-11-12T02:32:09.608Z
---

X3 皮肤阶梯礼包（UIHelper.OpenChainPack → UITieredPack）里，背景上的大人物来自 `Pack__ChainPack.tsv` 的 Video 列（第 9 列）。
- 播放：`UITieredPack.GetVideoDK()` 取这个 DK，再用 `RVideoPlayer.PlayEmbedVideo` 不透明全屏循环播放（不开 m_IsTransparentVideo）。
- AO 的背景 DK（ActvImg）垫在视频下面。Video 列为空时就只剩背景图，没有其它兜底图。
- 规格：现役都是专门出的 810×1080 不透明场景视频，例如哈妮 717 = 7ce20f9a0ff，月影华裳 715。
- 不能直接换成皮肤立绘：`Role_F_*_SkinNN.png` 在这个界面没有图片位置；HeroSkin 的 `DK_video_<皮肤ID>` 和俱乐部互动视频都是透明拼接格式（`*_sbs.mp4`），放进来会把彩色和蒙版两半并排显示。
- 案例：2026-11-12 黑五 106111 黑天鹅 / 106112 秋林宁芙 的视频是 10-20 提交 e437ef5486e 做的 Q 版。用户说「用了Q版作为显示，要改」；而且黑天鹅视频里的裙子和真皮肤 100803（芭蕾短纱裙）不一样。只改配置修不了，已报 leader 选方案（新出视频 / 改代码支持透明 / 清空）。
- 11-12 结果：按方案 A 重出正常比例视频，MR !5465。游戏里视频按高度铺满 1920、左右各裁 180。标题横在头顶、副标题在额头、礼包柱挡住胸部以下，所以首帧眼睛要放在约 30% 高度，景别收到大腿以上。全身构图的脸会被标题盖住。叠界面的脚本是 `KB\产出-本地化与美术\X3\黑五阶梯礼包包装_20261020\正常比例重做_20261112\overlay_ui.py`。
- 教训：做这类礼包的视频，要对照该皮肤立绘核对比例和服装，别用 Q 版。可参考 [[feedback_memorial_card_face_not_skin_copy]]。
