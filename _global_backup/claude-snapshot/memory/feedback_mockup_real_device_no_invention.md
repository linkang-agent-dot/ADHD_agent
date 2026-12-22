---
name: feedback_mockup_real_device_no_invention
description: 新玩法效果图要像真机截图，用X3真机录屏帧打底、只换玩法必需部分，禁止画示意控件；视角参考要找同题材(海盗)竞品截图
metadata:
  node_type: memory
  type: feedback
  originSessionId: 9db96598-52b7-45b1-b2c8-eb95db8c0e4c
  modified: 2026-11-18T02:42:06.820Z
---

新玩法效果图 = 看起来和真机一模一样。拿最接近的 X3 真机录屏帧打底，界面部件只从真机画面里剪、改字；仓内现成资源可以贴；真机和仓内都没有的东西（准星、飘字、新英雄姿势、新页签）**不画**，在图例里列成「缺，待出」。

**Why:** 2026-11-18 圣诞打飞艇方案：我用 PIL 画色块按钮，自己加了「齐射 / 换英雄」等控件和编的数字。用户原话：「我要的效果图应该是跟真机就一模一样了你懂不」「不要再加脑补」「视角参考的东西不够」「可以参考下海盗类游戏的视角」。

**How to apply:**
- 先找视角最像的 X3 真机录屏（`D:\KB_录屏过程稿` 下各案子的原始实机 mp4）。优先选面板收起、只剩顶栏和底栏的那一帧当底图，控件从同一段录屏的待机帧里剪。
- 去鱼线、篮子这类东西，用同帧旁边的干净区域平移覆盖加羽化，别用 inpaint（会糊），注意 np.roll 的方向。
- 视角参考按题材找竞品：Steam `api/storesearch` 加 `appdetails?filters=screenshots` 不用登录就能拿官方截图；App Store 的 search API 在本机会卡住。
- 交付时每样东西标来源：真机原样 / 只改文字 / 去掉 / 仓内资源 / 缺。
- 工具：`D:\x3coupon_strike\tools\xmas_realframe.py`（真机帧改图范例）。
- 相关：[[reskin_no_invented_elements]] [[show_draft_not_abstract_questions]] [[workflow_x3_offline_ui_render]]
