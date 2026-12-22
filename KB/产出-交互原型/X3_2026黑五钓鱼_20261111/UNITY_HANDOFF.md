# 钓鱼网页 v2.1 → Unity 对应（候选，未冻结）

用户关注的是网页实际呈现能否作为未来实机目标。当前界面 / 交互候选已经实现；新角色连续动作与 Claude 复审未通过，禁止据此宣称最终实机样子已定。

## 当前绑定

| 模块 | 活跃源码 / 绑定 | Unity 接入约束 |
|---|---|---|
| 全屏与镜头 | `#viewport / #stage / #camera`，720×1280 | UI 固定，镜头只影响场景层；使用正式适配规则 |
| 顶栏 | `hud()`，`S.coin / bait` | 资源真值与游戏协议绑定；加号进补给 |
| 排行 | `ranking()`，`world / daily` | 世界在前，恢复真实排名与奖品配置 |
| 目标 | `targetFish()`、`S.targetRound / targetHits / targetReward` | 命中按本批真实 ID，一次奖励，下一竿刷新 |
| 图鉴 | `book()`、`bookPage / bookIndex`、`S.bag / first / milestones` | 左右同屏；按 ID 解锁，首钓红点与礼盒和领取状态一致 |
| 鱼竿 | `rods()`、`S.rod` | 原三列组合礼包；单买后禁止全购，正式支付发货 |
| 海螺 | `select()`、`S.shell / selected` | 下一批第一条指定鱼，成功发货后扣1；当前控件按真实数量换完整模块 |
| 倍数与跳过 | `S.multi / skip` | ×1/5/10，最高竿跳过当前一批，无循环自动 |
| 其他页 | `openTab() / renderPage()` | 大师、兑换、战令、补给、拼图，图鉴不放底栏 |
| 奖励 | `showReward() / rewardClose()`，`result.batch / coins / newIds` | 空框与真实鱼图分层；全屏压暗，关闭飞回；不重画原成品界面 |
| 其他弹窗 | `basket / achievement / piggy / select` | 使用现役原生木框、行、卡片；页面各自业务保持独立 |

## 当前状态机

`idle → casting(1000ms) → waiting(850ms) → bite(普通300ms / 高级1500ms) → reeling → catch(500ms) → basket(弧线660ms + 落点反馈，合1100ms) → result → idle`

失误三次：`reeling → escaped → idle`；扣饵不回退、不二次扣。最高档跳过：`idle → skip → result`，只本批。正式 Unity 用动画 / 服务端回调推进，不照搬示例延时。

`S.coin` 可消费，`S.score` 累计分，`coinRemainder` 保留小数余量；`bag/first/milestones/claims/purchases/puzzle` 是本地演示领取状态。`cards/tokens/chests/cosmetics` 是演示持有记录。正式领取需服务端幂等，不能依赖浏览器防重。

## 资源与真源

当前主场景按旧 v2.6 运镜分镜切姿态，不是用户新 V7 连续视频的定稿。本轮没有改人物尺寸、改 V7 原图或接回已打回的视频。美术最终入口：`C:/ADHD_agent/KB/产出-本地化与美术/X3/钓鱼_阿米娜钓鱼大师_20261106/落地进游戏_20261110/主界面场景_20261110/README.md`，必须读末尾最新决定。

UI 真源：`C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/钓鱼优化_效果图_20261105/` 下 v2.6 / v2_20261109 / 图鉴_20261111。当前奖励空框为 `revision-v2/reward-extract` 候选，全量原始与后处理保留，尚不能作为用户定稿写回。

## 验证与未决

只读 API `window.fishingPrototype` 供网页验收，不进 Unity。最新结果 / 源码 SHA / 录像：`revision-v2/qa/results.json`。Claude v1 不通过，v2 组织额度阻塞；复审恢复并经用户确认前，视觉与动作均不冻结。没有 Unity 代码 / 配置仓改动、提交或合入声明。
