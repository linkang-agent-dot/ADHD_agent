---
name: feedback_ai3d_review_in_pose_lab
description: AI 3D 人物动作给用户看一律走调参台(localhost:8765 预设按钮)，不再单出联系表/动图让用户验收
metadata:
  type: feedback
---
人物动作的验收与挑选直接在调参台里做：新候选只需写进 `21_v3\调参台导出\_presets.json` 成按钮，告诉用户「刷新调参台点 XX」即可，不再另出联系表 jpg / GIF 让用户看。

**Why:** 用户 10-22 原话「直接在调参台里面看就行」；此前「你不至于出完再验收，出的过程中就可以看着改」——要的是边看边改，不是出完验收。
**How to apply:** 自己自检仍可无头截图（playwright+swiftshader），但给用户的交付=预设按钮+一两句差异说明。工具与流程见 [[reference_x3_ai3d_character_pipeline]]。
