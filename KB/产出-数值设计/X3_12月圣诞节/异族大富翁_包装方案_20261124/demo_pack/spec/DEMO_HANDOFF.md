# X3 圣诞「异族大富翁」《圣夜猎雪》网页可玩 Demo 交接说明书

> **致接手开发网页 Demo 的 AGY 窗口**：  
> 本目录 `demo_pack/` 已为你备齐全部**视觉真透明切图资源（RGBA PNG）**、**16 格 45° 斜菱形精确坐标与数值 JSON 契约**、**9 状态机动画规范**以及**3 张高清动画/BOSS/弹窗分镜效果图**。你无需再重新生成美术或猜测数值，直接读取本目录资源即可开发出 1:1 高还原、丝滑可玩的 9:16 竖屏 H5 Demo！

---

## 一、目录与资源清单（均已通过真透明 RGBA 与尺寸验真）

```text
demo_pack/
├─ 动画与资源总览.html                         ← 给 Leader 审阅的交互式总览页（单文件内嵌图）
├─ storyboards/                               ← 3 张 1080×1920 视觉/动效规范参考图（请先 read_file 查阅！）
│  ├─ 01_完整回合动画分镜.png                   ← 6 步完整战斗回合动画分镜 + 精确时间轴
│  ├─ 02_三档3D_BOSS与冰封封格状态效果图.png     ← Lv1 雪怪 / Lv2 胡桃夹子 / Lv3 坎卜斯 + 封格/技能态
│  └─ 03_三大专属弹窗效果图_魔骰_定向骰_复活.png  ← 极光魔骰转盘 / 银月定向骰选点 / 眩晕复活弹窗
├─ spec/                                      ← 机器可读配置契约（直接加载或内联进 Demo）
│  ├─ config_16tiles.json                     ← 16 格坐标(x,y)/(nx,ny)、P2 数值、4 档 BOSS 队列、魔骰、里程碑
│  ├─ animation_spec.json                     ← 9 状态 FSM、毫秒耗时、缓动曲线、震屏/飘字/跳过动画规则
│  └─ DEMO_HANDOFF.md                         ← 本文档
└─ assets/                                    ← 直接供 <img src> 或 Canvas 绘制的干净素材包
   ├─ bg_arena_16_clean.png                   ← 1080×1920 干净可交互 16 格雪国竞技场底图（空祭坛+空菱形雪道）
   ├─ boss/                                   ← 3 只 512×512 RGBA（底边 y=496 对齐，锚点 (540, 906)）
   │  ├─ boss_lv1_yeti.png                    ← Lv.1 窃礼雪怪（冰抗 -50%）
   │  ├─ boss_lv2_nutcracker.png              ← Lv.2 冰霜胡桃夹子统领（物抗 -50%）
   │  └─ boss_lv3_krampus.png                 ← Lv.3 霜角坎卜斯（双抗 / Lv.4 三抗王换色变体）
   ├─ hero/                                   ← 3 态 320×320 RGBA（底边 y=308 对齐）
   │  ├─ hero_elina_idle.png                  ← 3D 艾琳娜待机
   │  ├─ hero_elina_atk.png                   ← 3D 艾琳娜拉弓攻击
   │  └─ hero_elina_dizzy.png                 ← 3D 艾琳娜倒地眩晕（配金星）
   ├─ tiles/                                  ← 12 件 256×256 RGBA（建议渲染宽 148px，按 Y 坐标从小到大绘制）
   │  ├─ tile_start.png / tile_magic.png / tile_ice.png / tile_fire.png
   │  ├─ tile_weapon_pierce.png / tile_weapon_heavy.png / tile_weapon_light.png
   │  ├─ tile_heal_big.png / tile_heal_small.png / tile_heal_tree.png
   │  ├─ tile_upgrade.png
   │  └─ tile_lock_ice.png                    ← 镂空冰晶封格牢笼（叠加在被封格子正上方，仍能透出建筑！）
   ├─ icons/                                  ← 256×256 / 128×128 RGBA 道具、抗性、技能、卡 97 图标
   │  ├─ dice_normal.png / dice_fixed.png / dice_magic.png / coin_medal.png
   │  ├─ chest_stage.png / crest_victory.png / card_97.png / card_97_face.png
   │  ├─ piggy_bank.png / hero_token.png / xmas_box.png / rank_icon.png / shop_icon.png
   │  └─ buff_phys.png / buff_ice.png / buff_fire.png / skill_heavy.png / skill_heal.png / skill_lock.png
   ├─ vfx/                                    ← 256×256 RGBA 透明战斗粒子/弹道贴图
   │  └─ vfx_fire_ball.png / vfx_ice_shard.png / vfx_silver_arrow.png / vfx_hit_burst.png / vfx_gift_box.png
   └─ ui/                                     ← X3 原生圣诞顶底栏与九宫格按钮/品质框真图
      └─ ui_xmas_top.png / ui_xmas_bot.png / ui_btn_blue.png / ui_btn_gold.png
         ui_btn_green.png / ui_btn_gray.png / ui_ribbon_red.png / ui_frame_gold.png / ui_frame_red.png
```

---

## 二、坐标系与绘制层级铁律（1080×1920 逻辑画布，等比缩放适配浏览器窗口）

1. **响应式 9:16 容器**：外层居中固定 `aspect-ratio: 9 / 16`（逻辑坐标 `1080 × 1920`，桌面端按视口高度 `height: min(96vh, 960px)` 缩放，右侧或顶部可挂收折式【策划调试面板】）。
2. **2.5D 遮挡排序（Painter's Algorithm）**：
   - 层 1：`bg_arena_16_clean.png` 全屏铺底；
   - 层 2：`y < boss_anchor.y (906)` 的后半圈格子（含脚下阴影 + 格子图 + 如有封格则叠 `tile_lock_ice.png` + 极简小等级角标如仅在 Lv≥2 或升级工坊上显示克制小标）；
   - 层 3：中央 3D BOSS（脚底对齐 `(540, 906)`，宽 `330px`，Lv.4 三抗王可用 CSS `filter: hue-rotate(-14deg) saturate(1.25) drop-shadow(0 0 18px #7fe0ff)` 区分）；
   - 层 4：`y >= 906` 的前半圈格子；
   - 层 5：3D 艾琳娜棋子（当前落脚格 `(tx, ty - 18)`，宽 `156px`，脚底配紧贴的绿色 `HP cur/max` 胶囊）；
   - 层 6：VFX 弹道、爆炸光、礼盒飞散、飘字；
   - 层 7：X3 原生 HUD（顶栏、BOSS 四段血条、侧边入口、底部累计伤害里程碑与操控区）；
   - 层 8：三大专属弹窗（极光魔骰 / 银月定向骰 / 眩晕复活）与击杀结算弹窗（`UIItemReceive` 风格）。

---

## 三、核心战斗数值公式与边界条件（严格对齐 P2 `21127704`）

1. **伤害结算与三抗减半**：
   - 每次掷骰先发动 **1 次骰子基础普攻**（`base = 6`，归属物理 `phys`）；
   - 再根据落点格等级 `lv ∈ {1, 2, 3}` 读取 `tile.values[lv - 1]`；
   - **抗性公式**：若该次攻击 `elem` 在 `boss.resists` 中且 `!tile.ignore_damage_immunity`：
     `finalDmg = Math.max(1, Math.floor(rawDmg * (1 - boss.resist_reduction)))`（即减半向下取整；例如 `6 → 3`，`18 → 9`），飘字旁附小标 `抗性-50%`；
   - **破防真伤例外**：`tile_weapon_pierce`（银月破防圣弓，`5/10/15`）带有 `ignore_damage_immunity: true`，**无视一切抗性与减伤**，打满全额伤害并飘紫金高亮字 `破防真伤 -15!`（专门用来破 Lv.4 三抗全满坎卜斯王！）。
2. **血条四段阶段奖**：
   - BOSS 血条设 `75% / 50% / 25% / 0%` 四档宝箱；每次伤害跨过阈值即点亮宝箱并飞出礼盒发放 `stage_reward_medal`（单只 BOSS 每档限领 1 次）。
3. **BOSS 反击与技能优先级**：
   - 每回合结束 `counter_cd -= 1`、`skill_cd -= 1`；
   - 若 `skill_cd <= 0`（且 `bossSilenceTurns == 0`）：重置 `skill_cd = 6` 并按 `500 / 300 / 200` 权重释放【寒霜重击(6伤) / 盗礼回春(+10%最大HP) / 极寒封格(随机锁 1 个非起点非魔骰格 3 回合)】；
   - 否则若 `counter_cd <= 0`：重置 `counter_cd = 2` 并造成 `2` 点反击伤害；
   - 若己方拥有【免伤护盾(`playerImmuneTurns > 0`)】：免疫所有反击/重击伤害并飘蓝字 `护盾免疫!`。
4. **棋子眩晕与复活**：
   - `pawn.hp <= 0` 时切换 `hero_elina_dizzy.png`，弹出复活弹窗；消耗 1 星骰摇出 3 档恢复（星骰为 0 时提供免费救援按钮避免死锁）。
5. **倍率切换（×1 / ×2 / ×5）**：
   - 点击右下金按钮切换倍率，掷骰时按倍率消耗星骰并按倍率放大最终伤害与勋章产出（与 X3 现役大富翁习惯一致，策划试玩爽感拉满！）。
6. **策划试玩调试条（建议默认折叠在画面外侧或顶部小抽屉，不遮挡 9:16 主屏）**：
   - `一键 +20 星骰 / +5 定向骰`
   - `切换魔骰权重：P2 原版(72%空转) / 演示爽玩版(8%空转)`
   - `强制下次触发：魔骰 / 极寒封格 / 艾琳娜眩晕复活 / 立即击杀当前 BOSS`
   - `一键切换 BOSS（Lv1 雪怪 / Lv2 胡桃夹子 / Lv3 坎卜斯 / Lv4 三抗王）`

---

## 四、直接粘贴给另一个 AGY 窗口的开干指令

> 把下面这段话直接发给另一个 AGY 窗口即可启动网页 Demo 开发：

```text
请基于目录 `C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\异族大富翁_包装方案_20261124\demo_pack\` 制作一个高还原、可完整试玩的 X3 圣诞「异族大富翁 · 圣夜猎雪」16 格斜菱形网页版 Demo，输出到 `C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\异族大富翁_包装方案_20261124\demo_pack\playable_demo\index.html`（使用相对路径 `../assets/...` 直接加载全部现成 PNG，同时支持本地 file:// 双击或简易 HTTP 打开即可直接畅玩）。

开工前请先读取以下交接文件与参考效果图：
1. 交接说明书：`demo_pack/spec/DEMO_HANDOFF.md`
2. 16 格精确坐标与数值契约：`demo_pack/spec/config_16tiles.json`
3. 9 状态动画流程规范：`demo_pack/spec/animation_spec.json`
4. 视觉定版主图参考：`frames/01b_主地图_16格菱形版.png`、`frames/02_战斗界面_遭遇霜角坎卜斯.png`、`frames/03_结算奖励界面_击杀夺礼.png`
5. 三张动画/BOSS/弹窗分镜图：`demo_pack/storyboards/01_完整回合动画分镜.png`、`02_三档3D_BOSS与冰封封格状态效果图.png`、`03_三大专属弹窗效果图_魔骰_定向骰_复活.png`

硬性验收要求：
- 严格遵循 `config_16tiles.json` 的 16 格坐标、P2 战斗数值、三抗 -50%、银月破防圣弓无视抗性、圣树永久 +6 血上限、BOSS 反击 CD=2 / 技能 CD=6（重击/回血/极寒封格）、4 档 25% 阶段宝箱与累计伤害 1,800 档《猎月之约》里程碑；
- 严格实现 `animation_spec.json` 的 9 状态完整动效（掷骰滚动、艾琳娜逐格跳跃、火球/冰矛/银月箭抛物线弹道、BOSS 闪白震屏、礼盒爆飞、封格冰牢、跳过动画极速模式）；
- 完整实现三大专属弹窗（极光魔骰 7 档转盘、银月定向骰 1~6 悬停落点预览选点、艾琳娜眩晕倒地复活弹窗）与 X3 风格击杀结算弹窗；
- 画面保持 9:16 居中手游视口与 X3 圣诞高级质感（不要丑陋粗糙的工程风表格UI），在视口外侧附带一个可折叠的「策划试玩调试条」（补骰/切 BOSS/切魔骰演示概率/强触封格与复活）；
- 严禁修改任何 git 仓库或上传外部链接，完成后用本地浏览器实测跑通至少 1 次普通掷骰、1 次定向骰、1 次魔骰、1 次封格、1 次复活与 1 次 BOSS 击杀换盘！
```
