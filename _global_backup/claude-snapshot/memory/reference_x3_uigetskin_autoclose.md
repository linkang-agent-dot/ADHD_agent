---
name: x3-uigetskin-autoclose
description: X3 获得皮肤/头像框/头衔弹窗 UIGetSkin「不弹」= 被同一次 UnlockNtf 触发的刷新事件秒关（itemID<=0 守卫）
metadata:
  node_type: memory
  type: reference
  originSessionId: d8011cc3-4af3-4057-adc1-c884c44ad96c
  modified: 2026-09-24T06:56:39.763Z
---

X3 的「恭喜获得」皮肤弹窗是 `client/Assets/Scripts/UI/Common/UIGetSkin.cs`。

- 自动使用型道具（Item.UseType=1，如岛屿皮肤 811xx），或者等级解锁、礼包自动解锁的情况，都走 `XxxUnlockNtf`。流程是：先 `UIGetSkin.Open(0, id)`，然后在同一个调用里 fire 刷新事件，事件打到弹窗自己的 handler 上，执行 UseSkin+CloseSelf，弹窗大约 6ms 就关了。表现上就是「没有弹窗，但皮肤已经自动装上」。
- 修法：handler 里 `Data.itemID <= 0` 时直接 return。船皮肤在 X3NEW-2497 已修；城皮肤、头像框、头衔 2026-09-24 补修（拓荒城/周年扭蛋内圈大奖 81157 星辉蛋糕城被报「没有大奖弹窗」）。
- 判据：玩家拿到皮肤后它已经是「使用中」却没见过弹窗 ⇒ 就是这个问题。

[[x3_bugfix_skill]]
