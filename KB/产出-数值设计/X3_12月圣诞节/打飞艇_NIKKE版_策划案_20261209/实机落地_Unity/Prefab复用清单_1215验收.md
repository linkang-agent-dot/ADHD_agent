# 圣夜截击（UIXmasCannon）Prefab 与原生组件复用清单（2026-12-15）

> 对应主界面：`Assets/Res/UI/Prefab/XmasCannon/UIXmasCannon.prefab`（由 `XmasCannonWindowBuilder.cs` + `XmasCannonLayout.json` 生成）

| 模块 / 页面 / 弹窗 | 复用现役 Prefab / 原生窗口 / 节点路径 | 复用方式 | 核查要点（对照错题本 1~16） |
|---|---|---|---|
| 活动主标题条 | `CoinPusher.prefab` → `Content/LayoutTitle/Title` + `Content/LayoutSubTitle/Text` + 暖金渐变标题底板 | 克隆标题/副标题 `TFWText` 保留渐变与描边；`TitleStrip` 显式激活且不带航海罗盘暗纹 | 错题 2/9：无旧航海主题残留；中英文长度自适应 |
| 规则问号按钮 (`Top/RulesHit`) | `CoinPusher.prefab` → `Content/LayoutTitle/BtnHelp` + X3 现役 `Spirits/WonderGoddess/img_goddess_btn_help_sq.png` | 保留原生 `ButtonScale` + `EventTriggerListener`，图面换带暖金边框问号，运行时紧贴 `Title` 右侧 | 错题 5/16：禁止纯黄占位方块或孤立无框白问号 |
| 规则说明 / 幸运大奖 / 积分奖励弹窗 | `WndMgr.Show<UIRuleDesc>`（X3 通用规则弹窗） | 官方 API 弹出三页签（玩法说明 / 幸运大奖含个人幸运值与本艘中奖记录 / 奖励说明） | 错题 4：走真 `WndMgr.Show<T>`，不脱壳拼贴 |
| 今日榜 / 总榜弹窗 | `WndMgr.Show<UIRank>`（复用 `UIRankTemplate_New` 通用排行） | 官方 API 弹出，带 `DayRankID=105130` / `TotalRankID=105131` 双页签；主屏左上保留紧凑前三缩略 | 错题 4/9：无深海/航海列名残留 |
| 炮手特权三档 + 一键全购弹窗 | `UIHelper.OpenChainPack(mActivityId)` → `UICombinationPack` | 官方 API 弹出原生链式特权礼包（Pack 251301~251304） | 错题 4/7：可购/已购态正确还原 |
| 冰晶炮弹 / 齐射能源获取弹窗 | `UIHelper.ShowItemObtain(itemId, 1)` → `UIItemObtain` | 点左下「+」或右下「补给」官方 API 弹出；加号用通用 `NewSprite/Common/button/Common_btn_add.png` | 错题 4/5：无黄方块占位 |
| 幸运大奖入口 (`LuckyHud`) | `CoinPusher.prefab` → `Content/Layout_1/Lucky` (`Hud_btn_BtnBg` + `Activity_icon_Lucky`) | 克隆节点并约束子节点尺寸，右接 `幸运大奖 {数量}` | 错题 8：不压排行第三行与积分 HUD |
| 总积分 + 宝箱 HUD (`ScoreHud`) | `CoinPusher.prefab` → `Content/Layout/ContAward`（含 `BuffItem`、`Frame`、`Bar`、`Icon`、`RedPointTips`、`Txt`） | 克隆节点，关闭 `BuffItem` 及 `Layout` 的自动 `LayoutGroup`，精确排版「总积分」与千分位数字上下两行，右侧宝箱圆环+百分比+红点脉冲 | 错题 3/8：总积分与数字零重叠、左缘不裁切 |
| 左侧近期奖励栏 (`Rewards/Cell0~4`) | `Assets/Res/UI/Prefab/Public/UIItemTemplate.prefab` (`ItemUnitView`) | 整格实例化并等比缩放，`Refresh(EndowItemData)`，不覆写内部 `amountText` 字体/描边 | 错题 1：严禁改写原生 `amountText` 样式 |
| 连击动效 (`LiveCombo`) | `CoinPusher.prefab` → `Content/Cont`（`ContNice`/`ContGreat`/`ContFantastic`/`ContFantasticS+` + `Animation` + `DK_coinpusher_1511019963` 特效）+ `Progress` 倒计时条 | 整套克隆，保留出现/保持帧/数字滚动/跨档交叉淡化/3秒倒计时/淡出完整链路 | 错题 4/10：状态机零删减 |
| 返回按钮 (`Controls/CloseArt`) | `CoinPusher.prefab` → `Content/Return` (`img_cm_anniu_return`) | 克隆移至左下 `(38,919)`，点击热区 `54×54` | 不压标题、不出屏 |
| 整屏人物视频解码器 | `Assets/Res/Video/Prefab/VideoRoot.prefab` | 整棵实例化 | 保留 SBS 掩码锁帧出弹链路 |
