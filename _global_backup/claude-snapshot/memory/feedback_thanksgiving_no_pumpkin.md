---
name: feedback_thanksgiving_no_pumpkin
description: X3 感恩节/黑五美术全套禁南瓜（撞万圣）；且换皮万圣件时别把万圣原件当参考图喂模型
metadata:
  node_type: memory
  type: feedback
  originSessionId: 1dbe1122-3690-45c8-8ffd-b26a129977b8
  modified: 2026-10-27T11:57:21.388Z
---

**规则**：X3 感恩节（含黑五+感恩合办）所有美术**禁止出现南瓜**（南瓜、南瓜灯、南瓜形礼盒、南瓜纹样、葫芦）。
感恩节元素只用：枫叶/秋叶、麦穗、丰收角 cornucopia、秋果（苹果/葡萄/石榴/梨）、烤火鸡或火鸡尾羽（图标慎用整只火鸡）、蜡烛长桌晚宴、金秋暖光。
prompt 写死 `no pumpkins, no jack-o'-lantern, no gourds, no squash, nothing round and orange`。

**Why**：2026-10-26 黑五活动图标/背景换图，第一轮 40 张全带南瓜，用户一句「感恩节能不能不用南瓜了」整轮作废——南瓜在玩家认知里是万圣符号，11 月紧接万圣，撞了。

**How to apply**：
- 换掉万圣件时，**万圣原件只拿来量规格，不当参考图喂模型**（满图南瓜灯会被抄回来），构图改用文字描述。
- 出图后逐张开图查南瓜，背景件要看全分辨率（角落小物件）。
- 案例：`KB\产出-本地化与美术\X3\黑五活动图标背景_20261026\_目录说明.md`（作废件在 `_作废_南瓜\`）。

- **已落库的图里有南瓜（10-27 黑五大富翁背景）**：不重出整张，用 `image_mask_edit`（alpha>0=重绘）只蒙南瓜框，换礼盒/珍珠/枫叶；回来后本地**只在羽化蒙版内贴回原图**（diff bbox 必须只落在框内），DK 不变原文件覆盖。范例+脚本 `KB\产出-本地化与美术\X3\黑五第1包去南瓜_拼图_20261027\`。
- 「整只火鸡」剪影盖板被 GRFal 内容闸拦（10-27），丰饶角/购物袋能过。
- ☠ `call_grfal.py --sync` 结果是**多行 pretty-print JSON**，按 `rfind('{"success"')` 解析会解析空 ⇒ 用正则抓 `https://grfal...png`。

相关：[[feedback_art_subject_confirm_before_generating]]（题材符号要单独确认）
