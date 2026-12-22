---
name: feedback_video_audio_loudness_check
description: X3 凡是带音轨、会放声的视频(CG/宣传/获取/剧情等)落库前必须测响度并对齐 -20 LUFS 基线
metadata:
  type: feedback
---

凡是**带音轨、会出声播放**的视频（至尊皮肤宣传/获取 CG、剧情 CG、礼物视频等），落库/提 MR 前都要先测响度，对齐项目基线 **-20 LUFS / 真峰值 ≤-1.5 dBTP**；交付时在说明/MR 里标出原值→新值。

**Why:** 用户 2026-10-16 原话「这个可以标记一下，每个有音频的都要注意」。起因：万圣两支宣传 CG 是 seedance 自带的音，没人审过，一支偏响 5 dB、一支削顶，玩家在不同界面之间会感觉音量忽大忽小。基线=海妖地牢放声视频 105 支实测中位。

**How to apply:**
- 测：`python KB\方法论\tools\x3_video_loudnorm.py --measure <mp4...>`；改：`x3_video_loudnorm.py <in> <out>`（固定增益+峰值限幅，视频流 copy）。
- 先判这支视频播放时是不是真的出声：`m_Mute=true` 的（深渊背景、贸易港等）不出声，无需对齐，但最好剥掉音轨。互动/展示 SBS 规范本来就是无音轨。
- 声音**内容**（怪人声、风格）响度工具测不出，要人听；用户没空听时明确标「未试听」。
- 关联 [[project_x3_supreme_skin_share]]、SOP `KB\方法论\X3_至尊皮肤全套生产SOP.md` CG 声音条。
