用户授权的只读Claude审查：钓鱼网页只调整鱼品质色，完成后更新同一Demo。请审查本轮变动是否满足颜色一致、可读且没有玩法/数值/布局回归。不要重做设计，不要操作电脑，不写代码，不处理其他窗口任务。

项目：C:/ADHD_agent/KB/产出-交互原型/X3_2026黑五钓鱼_20261111
真源：reports/quality-colors/FishingGameQualityArt.cs.txt（git f6c7136e730原文）：q1普通 Bg_CM_Item2蓝/#91CFFF；q2稀有 Item3紫/#E5B2FF；q3史诗 Item4金/#FFE5A3；q4传奇 Item5粉/#FFC7ED。不要按通用RPG印象把它改成绿蓝紫金。

请看：
- reports/quality-colors/compare.png，四品质改前/改后真实截图。
- reports/quality-colors/contact-atlas.jpg、contact-basket.jpg、contact-targets.jpg、contact-records.jpg、contact-effects.jpg、contact-mobile-atlas.jpg、contact-mobile-results.jpg、mixed-ten.png。
- reports/quality-colors/before.json、after.json、verification.json（12项focused检查，配置/FISH/视频/slots一致；仅224个harvest_card/book_cell/book_right位图改变，鱼图/道具框/猪/杆/场景等原子资产不变）。
- revision-v2/quality-palette.json、fish_quality.js、fish_quality.css、quality_modules.py、reward_modules.py、reward.js、x3_views.js、build_v2.py。

保留：原已批after结算结构、V7d、摆钩与玩法、配置数值、A猪、鱼竿原图、甲板鱼篓、天气不再全屏白斜线。旧图鉴入口严格位置/红点未完成是已披露独立事项，不能算本轮新回归，也不要扩本轮范围。NEW橙和金币金框是通用奖励/状态色，刻意保留，不当鱼品质色。

检查重点：同鱼跨结算/图鉴/目标/鱼篓/纪录/提示的色系；混合十连按每条鱼品质着框；手机颜色与文字清晰、无新增遮挡；传奇仅局部粉色强调，不洗白人物/海面；源码色表是否真是唯一来源。给P0/P1/P2及证据路径，明确通过或需要修，不能把本地原型当Unity运行验收。
