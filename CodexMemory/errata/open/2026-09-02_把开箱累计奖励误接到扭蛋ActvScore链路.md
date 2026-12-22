# 把开箱累计奖励误接到扭蛋ActvScore链路

- 日期：2026-09-02
- 现象：用户要求将开箱本服榜皮肤转入约5000钥匙的累计奖励，我错误修改了ActvScore扭蛋庆功积分档位并解释为扭蛋累计。
- 根因：只看到5000阈值和周年庆扭蛋积分行，没有先从ActvCrafting 1518/1519向下追完整累计奖励引用链并区分开箱累计与扭蛋庆功积分。
- 处理：撤回ActvScore/Reward 30997/30998方向；以ActvCrafting的OtherRewardGroup及ActvCraftingOtherReward表为真链路，至少追两层后再改皮肤投放。
- 状态：已修正
