# X3 圣诞「打飞艇」大改方案：船上开炮 × NIKKE 视角（2026-11-17 夜，待用户早上拍板）

> 上线 12-26 · 三包封包 12-23 · 本文只读产出，未动仓库 / 共享 Unity
> 效果图（全部现有资源拼，非定稿，非 AI 新图）：`效果图_A_圣诞雪橇.png` / `效果图_B_圣诞飞艇.png` / `效果图_C_巨型礼物怪.png`
> 前置摸底：`..\01_P2打飞艇_源现状摸底.md`
>
> **看图顺序**：先看 `效果图_A2_圣诞雪橇_背身版.png`（视角最接近 NIKKE：英雄背对镜头，玩家从她身后看出去），A/B/C 三张用来对比「打什么」。A/B/C 里的英雄是正面立绘，**视角不对，只是占位**。

### ☠ 英雄必须背身（NIKKE 视角的核心）
- NIKKE 的要点是玩家站在英雄身后往前看，英雄背对镜头。现有英雄 FullLength 立绘全部是正面，不能直接用。
- **现有背身素材盘点**（主仓只读查过）：只有钓鱼玩法阿米娜的视频帧是背身。
  - `client/Assets/Res/Video/VideoRes/FishingGame/AminaSternIdleV7.mp4` 等：夜海加船尾甲板，720×1280。A2 用的就是这一帧（手里拿的是鱼竿）。
  - 其余 `img_fishing_*hero*` 是鱼和奖杯 UI，不是人物。
  - 别的英雄目前没有背身图。
- **美术必出项**：至少 1 张「背身（或侧背身）操炮」英雄立绘，透明底，约 1024×1536，手扶炮架或握拉火绳。
  - 想按玩家英雄动态换人的话，每个英雄各需 1 张，这是 v2 的事；MVP 固定 1 名英雄（阿米娜船长形象可以直接延续钓鱼那套）。
  - 可选：开炮瞬间的后坐动作帧（2–3 帧），或用视频模型从背身图生成循环动作。

## 0. 一句话结论 + 需要你拍板的 3 件事

**结论**：玩法骨架照 P2（全服共享血量 + 弱点 + 集火 + 伤害排行），视角和操作换成 NIKKE 式「后方第三人称 + 准星 + 按住开火」，主题落成**在船舷操甲板炮轰圣诞目标**。客户端用 **2D 分层 + 现有 3D 粒子特效**，不搬 P2 的 MonkeyShoot 3D 场景（约 7,600 行）。
**12-23 封包**：完整版风险高。**MVP 版（砍换英雄 / 齐射爆发 / 部位破坏）能赶上**，砍掉的三项放下个节日。

| # | 拍板项 | 推荐 |
|---|---|---|
| 1 | 12-26 上 MVP 还是完整版 | **MVP**（见 §7） |
| 2 | 打什么（皮） | **A 圣诞雪橇**：现成船皮 `icon_global_ship_skin_christmas` 和 Christmas_ship 特效同源，美术增量最小 |
| 3 | 付费模型 | 大富翁模型：炮弹礼包分档 + 每炮抽奖 + 累计炮数里程碑宝箱 + 独占外显（圣诞炮皮 / 铭牌），见 §5 |

---

## 1. NIKKE 视角调研（公开资料，**未逐帧核**）

> gamelab 未用：本机没有设置 `GAMELAB_APP_KEY`，所以没有拆包。以下内容来自公开攻略和评测，后续可以补实机录屏核对。

| 维度 | NIKKE 做法 | 我们取什么 |
|---|---|---|
| 镜头 | 后方第三人称：角色在画面底部、躲在掩体后，敌人在前方纵深处 | ✅ 英雄 + 船舷在前景底部，目标在画面中上部 |
| 操作 | 按住 = 出掩体瞄准射击，松手 = 回掩体（不射击时掩体替角色挨打，掩体有血量） | ✅ 按住开炮 / 松手装填；❌ 不做掩体挨打（我们是打 boss，不是 PVE 生存） |
| 小队 | 5 人小队，同一时间操控 1 人，可切换 | ⏸ 「换英雄」= 换炮手被动（狙击炮 / 霰弹炮），放 v2 |
| 爆发 | Burst I → II → III 链式释放，打满进入 Full Burst 10 秒高伤窗口，配角色 cut-in | ⏸ 「齐射」：积满能量后 10 秒连射 ×N，放 v2 |
| 弱点 | boss 带红色核心（Core）弱点和部位血条，狙击枪适合打弱点 | ✅ 直接对应 P2 的弱点 ×2；部位破坏放 v2 |
| 打击感 | 伤害飘字分色（弱点 / 暴击 / 普通）、蓄力武器震屏、命中闪白 | ✅ 全做，见 §3 |

来源：[Prydwen 新手指南](https://www.prydwen.gg/nikke/guides/beginners-guide) · [Prydwen 进阶战斗机制](https://www.prydwen.gg/nikke/guides/advanced-combat-mechanics) · [nikke.gg Burst Chain](https://nikke.gg/mastering-burst-chains-the-core-combat-mechanic-every-nikke-player-needs-to-understand) · [nikke.gg 战斗指南](https://nikke.gg/nikke-goddess-of-victory-battle-guide-strategy-tips-from-the-frontlines/) · [Naavik 拆解](https://naavik.co/deep-dives/nikke-goddess-of-victory-deconstruction/) · [BlueStacks 新手](https://www.bluestacks.com/blog/game-guides/nikke-the-goddess-of-victory/ngv-beginner-guide-en.html)

## 2. 开炮参考（竞品 + X3 现有特效）

| 环节 | 竞品参考 | X3 现有可复用（已核路径存在，均在 `client/Assets/Res/`） |
|---|---|---|
| 炮口火光 | Warship World War：甲板第一人称炮位视角 | `Effect/Prefabs/Ship/Christmas_ship/Fx_At_Christmas_ship_Fire.prefab` · `Effect/Prefabs/Scene/Fx_Coinpusher_Paotai_Fire_01/02.prefab` · `Effect/Materials/muzzlefireSnipe.mat` |
| 弹道 | Warship World War：炮弹追踪镜头跟到命中；玩家反馈希望「按住时显示弹道预览」 | `Christmas_ship/Fx_At_Christmas_ship_Fly.prefab` + `_Trail.prefab` · `Fx_Coinpusher_Paotai_Fly_01/02.prefab` |
| 命中爆炸 | Ebb Tide：不同弹种打不同部位（实心弹打船体、链弹打帆）→ 可借给「部位」做弹种 | `Christmas_ship/Fx_At_Christmas_ship_Hit.prefab` · `Effect/Prefabs/Ship/Common/Explosion14.prefab` · `ExplosionFlagship.prefab`（击杀大爆）· `Fx_Coinpusher_Paotai_Hit_01/02.prefab` |
| 后坐 + 震屏 | Pirate's Boom Boom：双拇指（一指准星、一指开火），前期炮弱、靠天赋加强 | 推币机炮台模型和动作 `MiniGame/Coinpusher/Animation/X2_MG02_Artillery01@attack.FBX`（自带后坐动画）· `Fx_Coinpusher_Paotai_Cast/Buff`（蓄力 / 集火 buff） |
| 装填节奏 | Cannon Strike（PC 概念）：装药量决定弹道和磨损，甲板晃动 | 用 UI 装填条表现：按住约 0.2s 一发，松手 0.7s 回满 |

来源：[Warship World War](https://apps.apple.com/app/id878922917) · [Ebb Tide](https://playgama.com/game/ebb-tide-pirate-tactics) · [Pirate Attack: Sea Battle](https://apps.apple.com/us/app/id1520533431?l=en-us) · [Naval Creed](https://toucharcade.com/games/naval-creed-warships) · [Cannon Strike](https://kevinkim.itch.io/cannon-strike) · [Ships of Glory](https://apps.apple.com/us/app/ships-of-glory/id1467861203)

## 3. X3 版玩法：改什么 / 留什么

**改（视角、操作、反馈）**
- 视角：竖屏，固定后方镜头，不能移动。前景是船舷（圣诞花环）、甲板炮和站在炮旁的英雄（英雄下半身被船舷挡住，相当于掩体）；目标在中上方慢速漂移。
- 操作：按住开炮（连射，每发扣 1 炮弹），拖动准星瞄准，松手装填。准星压在弱点上时变红并放大。
- 反馈：炮口火光 → 弹道拖尾 → 命中爆炸 → 伤害飘字（黄色 `WEAK!` / 橙色 `CRIT` / 白色普通）→ 每发轻微震屏 → 弱点命中闪白，击杀时大爆炸加全屏结算。

**留（P2 骨架，数值框架不动）**
- 全服共享血量（顶部大血条）+ 击杀结算 + 最后一击奖励
- 弱点 ×2 · 故障 ×1.5 · 集火（×10 炮弹 / ×20 伤害，右上角显示倒计时和参与人数）· 狙击 buff · 自修复
- 每炮一次抽奖 + 每 10 炮一个宝箱
- 伤害排行（左上角）+ 本服 / 跨服榜结算

## 4. 骨 vs 皮（换皮 = 只改配置和资源）

| 层 | 内容 | 换皮时动不动 |
|---|---|---|
| **骨**（写一次） | 共享血量、伤害公式、弱点 / 集火 / 故障倍率、抽奖和宝箱、排行结算、协议、炮弹道具、按住开火的状态机、准星命中判定 | 不动 |
| **皮**（配置 + 资源） | 目标图或模型、弱点挂点（相对坐标 + 半径）、部位名文案、受击 / 破损 / 击杀表现、背景、前景船舷和炮皮、英雄立绘、特效三件套（Fire / Fly / Hit）、UI 文案和图标 | 只改表和资源 |

**配置化设计**：新表 `ActvCannonTarget`，一行一个目标皮：

| 字段 | 例 |
|---|---|
| `TargetDK` | `DK_img_xmas_cannon_target_sleigh` |
| `WeakPoints` | `[(0.80,0.30,r=0.06,倍率200,名=TXT_驯鹿), (0.25,0.35,r=0.08,倍率150,名=TXT_礼物袋)]`（相对坐标，以目标图左上为原点） |
| `HitFx` / `FireFx` / `FlyFx` | 特效 prefab 路径 |
| `DamagedDK`（可选） | 半血 / 残血状态图 |
| `KillFx` | 击杀特效 |
| `MoveCurve` | 漂移路径参数 |
| `BgDK` / `RailDK` / `CannonDK` | 背景、前景船舷、炮皮 |

ActvOnline 只指向 TargetID。下个节日换皮只需新增一行加新图，不改代码。

## 5. 圣诞包装候选（打什么）

| 候选 | 效果图 | 现有可复用 | 美术需求 |
|---|---|---|---|
| **A 圣诞雪橇号**（推荐） | `效果图_A` | 船皮图标 `ItemIcons/icon_global_ship_skin_christmas.png`（256，只能当占位）· Christmas_ship 特效三件套 | ① 雪橇大图约 1024 宽，带 2 种状态（完好 / 残血冒烟）② 驯鹿、礼物袋弱点的高亮描边 ③ 击杀时礼物炸开的特效（可改 Explosion14 换色） |
| B 圣诞飞艇 | `效果图_B`（占位用新年天马船 `ItemIconsHigh/icon_global_ship_skin_newyear.png`） | 和 P2 原名「打飞艇」最贴近 | ① 圣诞涂装飞艇大图 + 残血图 ② 气囊、引擎两个弱点 ③ 坠落击杀特效 |
| C 巨型礼物怪 | `效果图_C`（占位用 `ActivityImg_Download/img_Activity_Christmas_box_1.png`） | 礼盒图现成（720） | ① 礼物怪加脸和受击表情，3 种状态 ② 蝴蝶结、侧面裂口两个弱点 ③ 开箱击杀（掉落奖励演出） |

三个候选共用：**背身操炮英雄立绘（必出，见文首）**、前景圣诞花环船舷（现成 `ActivityImg_Download/img_Activity_Christmas_bg_5.png`，需出一张正式的低角度船舷切图）、甲板炮（现成 `Abyss/AbyssMainTurret.png` 占位，正式版建议出 1 套圣诞炮皮 = 付费外显）、英雄（A/B/C 里的 `Role_F_20_Skin03` 是正面立绘，只是占位，视角不对；A2 用钓鱼阿米娜背身帧占位）。

## 6. 付费点（大富翁模型改造）

P2 摸底的问题：收入集中在少数超 R 买 $99.99 炮弹。按 X3 节日结论（大富翁模型 = 多套内容堆料）改造：
1. **炮弹礼包阶梯**：$4.99 到 $99.99 链式礼包，接入现有折扣券（初级 / 高级券直接可用）。
2. **每炮抽奖**：沿用 P2，奖池放节日代币和养成材料。
3. **累计炮数里程碑**（新增）：100 / 300 / 1000 / 3000 炮各一个宝箱，把中小 R 拉进来；顶档放独占外显。
4. **独占外显**（新付费点，对齐「新外显付费点」方向）：圣诞炮皮（开炮时生效，可以在主城展示）+ 排行榜铭牌。
5. 集火是社交触发：开集火消耗付费道具，全服跟打（P2 原有）。

具体数值另开单，走 `x3-numerical-design`，本文不定。

## 7. 技术方案

**2D 还是 3D**：选 **2D 分层 + 3D 粒子**。
- 背景、目标、船舷、英雄、UI 都是 UGUI 图层；炮口、弹道、命中、爆炸用现有粒子 prefab，挂在 UI 相机上。
- 不搬 P2 的 MonkeyShoot 3D 场景：固定镜头不需要 3D 相机和场景，2D 的美术成本、适配和性能都更好控制。
- 目标如果后续想要 3D 模型，可以把皮层的 `TargetDK` 换成 prefab 路径，骨架不变。

**分工和估时**（三层：算法 / 状态 / 接线；人日，单人）

| 端 | 算法 | 状态 | 接线 | 合计 | 说明 |
|---|---|---|---|---|---|
| 协议 | — | — | 1–2 | **1–2** | 开炮（批量上报 N 发、弱点 ID）、全服血量推送、集火广播、排行 |
| 服务端 | 2（伤害公式、倍率、抽奖都照 P2 抄） | 5–7（全服共享血量并发扣减、击杀结算、最后一击、集火窗口、防刷：射速和弱点命中率校验） | 3–4（新 ActvType、ItemRecycle、邮件、☠排行必须在 ServerActivityRankMeta 放行，否则静默不结算） | **10–13** | 共享血量放跨服 Center 或本服由数值定 |
| 配置 | — | — | 3–4 | **3–4** | ActvOnline、新表 ActvCannonTarget、Pack 链、Reward、Rank、Text（16 语种）、DK |
| 客户端 | 2–3（准星命中判定、弱点挂点、批量上报节流） | 4–5（按住连射和装填状态机、炮弹扣减预表现与回滚、血量同步） | 8–10（主界面、特效接线、飘字和震屏、排行、商店、结算、HUD 入口） | **14–18** | 完整版另加换英雄 + 齐射 + 部位破坏 **+6–8** |
| 美术 | | | | 3 张目标图（含状态）+ 船舷切图 + 炮皮 | 特效全部复用 |

**能不能赶 12-23**：今天 11-17，到 12-23 约 25 个工作日。
- 服务端 10–13 天和客户端 14–18 天可以并行，加联调和 QA 约 5 天 → **MVP 约 4 周，能赶上，但没有余量**。
- 完整版客户端要 20–26 天，**赶不上**。
- 保底方案：P2 摸底里的方案 A（个人 boss 塞进大富翁格子，两端各 5–6 天），视角照样可以改成开炮。

**MVP 范围**：固定镜头 + 单英雄 + 按住开炮 + 准星 + 共享血量 + 弱点 + 集火 + 排行 + 炮弹礼包 + 每炮抽奖 + 里程碑宝箱。
**v2**（下个节日）：换英雄、齐射爆发、部位破坏、3D 目标。

## 8. 风险
- 全服共享血量的并发和防刷是最大的不确定项。方案：客户端批量上报，服务端按射速上限截断；弱点命中率超过阈值时按普通伤害计。
- 目标图只有 256 图标级别的现成素材，**正式版必须出大图**，效果图里的糊是占位造成的。
- 12-23 封包没有余量：如果 11-24 前骨架还没开工，直接降级到保底方案 A。
