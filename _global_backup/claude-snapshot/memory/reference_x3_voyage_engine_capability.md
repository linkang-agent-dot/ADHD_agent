---
name: reference_x3_voyage_engine_capability
description: X3 大富翁(ActvVoyage)引擎能力边界——格子/事件类型全集、纯配置可做 vs 必须改码；做「多期差异化/加新玩法」先读
metadata:
  type: reference
---

2026-09-23 盘点（origin/dev_festival `63a4575e51d`）。起因：用户嫌周年大富翁四期「重复度太高」——实查四期除背景/纪念卡/集市大奖/个别档外，棋盘/事件/奖池/骰子**逐行全同**。

**表**：ActvVoyage(每期一行:岛组/普通骰/精准骰/宝箱道具/累计奖组/角色模型/存钱罐/珍珠贝/纪念卡预览) · ActvVoyageIsland(每组固定24格,导表校验) · ActvVoyageEvent(事件组×等级:类型/参数/权重/IsBigReward→全服跑马灯) · ActvVoyageLevel(5级,经验2/3/7/15) · ActvVoyageOtherReward(累计掷骰) · ActvVoyageProgressReward(珍珠贝)。
**格子类型全集**=1起始/2宝藏/3神秘/4钻石(可升级)/5幸运(可升级)。**事件类型全集**=1发奖/2后退N格/3下格加经验。

**纯配置可做**：每期重排24格类型分布 · 每期独立奖池/大奖标记 · **开岛屿升级**(填升级经验组+补2-5级事件行和格子图;现四期全没开,只有岛组1开过) · 启用后退/加经验事件(只常驻老版事件组106用过) · 宝箱道具/存钱罐/累计奖每期换 · 角色模型换本期英雄(真机看) · 排行榜(服务端按累计掷骰上榜,**客户端界面无榜代码未验**)。
**必须改码**：骰子1-6均匀/过起点固定领2次(常量) · 24格路线动画写死prefab · 新事件类型(BOSS/传送/选路/翻倍/格内商店) · 升级曲线全表唯一 · **珍珠贝进度奖代码读全表不看分组⇒各期只能一样** · 罗盘主题只给尼罗写死。
☠共用行别改原行：ChainPack 463 / 存钱罐 280002/4/5 / 规则 15018/19/21 四期共用⇒给某期差异化要新建行 [[feedback_placeholder_replace_by_new_rows]]。
可疑未核：子活动总数用 cfgId 查累计奖分组(实际按组号105-108存)⇒恒 0，影不影响领完判定未确认。
相关：[[reference-x3-voyage-piggybank]] · [[project_x3_anniversary_blockA]]

## 「x10 罗盘扣了但只走几步/没汇总弹窗」排查法（2026-10-28 AI-43624）
- 服务端 `OnStartActivityVoyageReq`（server/.../ActivityMeta.Voyage.cs）：先 ReduceItem 全扣，再循环 num 步，**奖励在循环后一次性 AddItemList**；ack 用 Defer 发 ⇒ 循环中途抛异常＝罗盘已扣、奖励一个不发、ack 带部分 stepInfos、extarCfgInfo 空（客户端不弹汇总）。
- 客户端 UIActvVoyage 逐步链式播放（转盘 OnFinished→MoveNextStep→MoveStepComplete→HandleEvent→事件弹窗 OnHidden 发 OnVoyageEventUIClose→HandleEventComplete），任一环断（界面隐藏会 Kill 序列 / 回调异常 / 弹窗未关）都会停在半路且不弹汇总，但服务端奖励已全到。
- 判据＝数仓 ods_user_asset：`activity_voyage` 扣 Item_1057×10 的同一 created_at 有没有 `activity_voyage_reward` 行。有＝客户端表现问题（奖励已到）；没有＝服务端中途异常（真丢，要补发+修）。
- 实例 AI-43624（2688717@2710，10-28 11:19~11:20 连用 3 次 x10）：三次扣 10 罗盘的同一时刻都有整批奖励入账 ⇒ 服务端完整，属客户端播放中断；奖励已在背包，回复玩家即可，无需补发。
- ☠判「这次 x10 有没有发奖」必须看同一 created_at 的**全部** `activity_voyage_reward` 行，不能只看罗盘 Item_1057（罗盘只是奖池一格；10-28 他人分析只看罗盘，把第 3 次 x10「钻石 600+3 种道具」误判成「奖励为零」）。

## 身份锚点：「P2 打飞艇」≠ 大富翁玩法（2026-11-02）
- P2「打飞艇」=独立跨服月度活动「飞艇击落战」（客户端 `E:\P2\client\client\Assets\P2\MiniGames\MonkeyShoot\`，3D 狙击+跨服共享血量+总榜/日榜，卖弹药包）；P2 里「大富翁内打 BOSS」是另一个＝异族大富翁（骰点=伤害、个人怪）。用户说「大富翁加打飞艇」时先分清这两个。
- 用户 11-02 定 X3 圣诞走原样搬飞艇击落战（方案B，服12–17+客18–27人天），暂搁置；摸底=`KB\产出-数值设计\X3_12月圣诞节\01_P2打飞艇_源现状摸底.md`。
