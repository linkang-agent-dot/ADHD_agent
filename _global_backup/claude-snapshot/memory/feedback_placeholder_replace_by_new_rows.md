---
name: feedback-placeholder-replace-by-new-rows
description: 用户口径：配置里借来的占位行（别的活动的 ChainPack/AchievePack/ItemObtain 等）一律「新建自己的行再把引用指过去」，绝不改老行
metadata:
  type: feedback
---

**规则（2026-09-14 挖孔案用户拍板「你要新建哈，别改老的」）**：活动配置里凡是借别的活动的行当占位（如 108501 借航海之路 ChainPack 463、借大富翁成就档 112 的 PackList、能量铲 ObtainID 借扭蛋币 100522），修正方式只能是**新建本活动自己的行**（新 ID 段、模板 clonerow），然后只改**本活动自己那一行**的引用字段；老行一个字段都不碰。

**Why**：老行是别的活动在用的真配置，改它=顺手把别人的活动改坏；而且合并/回滚时看不出哪条是谁的。

**How to apply**：①先 `git blame/备注` 判断行的归属，非本活动的一律视为只读；②新行用 `tsv_edit.py clonerow` 从老行克隆再 `--set`，保证列数一致；③引用切换只改本活动的 ActvOnline/Item 行；④两组并存会冲突时（如成就礼包组），新行先 `IsOn=0` staged，关老行要用户点头；⑤备份 md 里写清「老行未动」。范例：[[project_x3_digkeys_porting]] v16 / KB `X3_挖孔搬运/礼包锚点_备份/功能2`。
- ☠2026-10-16补：**看起来已结束的活动也算进行中**——先查 iGame 所有批次的结束时间（周年第二批服还在开，!3067 原地改阶段奖就引来了「显示8领3」客诉，见 [[project_x3_hero_roi_flatten]]）。
