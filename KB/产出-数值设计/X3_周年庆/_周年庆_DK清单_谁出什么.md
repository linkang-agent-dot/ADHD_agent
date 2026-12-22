---
tags: [kind/美术清单, kind/协作协议, domain/外显, proj/X3, year/2026-08]
---

# X3 周年庆 · DK 清单 × 谁出什么

> **为什么有这张表**（2026-08-24 块B 提出，块A 认同）：
> 块A/块B 来回 6 封信把 **ID 段位 / Reward 行 id 分段 / 外键列归属 / i18n key 归属** 协调到很细，
> 但**没人问过「谁出哪些图」** —— 结果 1226-1229 四张道具图**两边各出了一遍**（块B 那批色板锚错、已废弃）。
> **判据：配置里凡是引用 DK 的列，「配置行归属」≠「图的归属」。**
> `Item 1226-1229` 四行归块B，但它们服务的开箱/集市/外圈内圈全在块A，块A 出图更顺手。
> ⇒ 一行一个 DK，**谁先出谁认领，另一边只指过去不重画**。

状态图例：✅ 已出（待注册） · ⏳ 待出 · ♻️ 复用现网真件（不用出） · ⛔ 卡外显本体未建 ID

---

## 块A 侧

### 道具 / 头衔类（256×256 RGBA 透明底，走 `Path_Item`）
| DK | 用途 | 归谁 | 状态 | 产出位置 |
|---|---|---|---|---|
| `DK_anniversary_key_icon` | Item 1226 周年庆典钥匙 | **块A** | ✅已注册 | `美术_周年道具图标\anniversary_key_icon.png` |
| `DK_anniversary_medal_icon` | Item 1227 周年纪念勋章 | **块A** | ✅已注册 | 同目录 `anniversary_medal_icon.png` |
| `DK_anniversary_ticket_icon` | Item 1228 周年寻宝券 | **块A** | ✅已注册 | 同目录 `anniversary_ticket_icon.png` |
| `DK_icon_global_anniversary_invitation` | Item 1229 周年邀请函 | **块A** | ✅已注册 | 同目录 `icon_global_anniversary_invitation.png` |
| `DK_icon_global_anniv_interact_token` | Item 1230 万能互动信物 | **块A** | ✅已注册 | `开发交接\三模块_UI元素开发交接_20260811\03_专属互动\02_正式UI元素\unlock_item_icon_final.png` |
| `DK_icon_global_anniversarytitle` | Item 82012 星辉之冠（头衔道具图） | **块A** | ✅已注册 | 同目录 `icon_global_anniversarytitle.png` |
| `DK_icon_global_anniversarytitle`（共用） | Item 82013 盛宴之冠 | **块A** | ♻️已注册 | 当前配置与 82012 共用；柳柳款出图后再拆独立 DK |
| `DK_img_hero_supremeset_icon_skin` | Item 5304311 凌霜至尊套装·高级皮肤组件 | **块A** | ✅已接入 | `至尊套装组件图标_修复_20260826\img_hero_supremeset_icon_skin.png`，256×256 RGBA，绿边已清理 |
| `DK_img_hero_supremeset_icon_frame` | Item 5304312 凌霜至尊套装·主题头像框组件 | **块A** | ✅已接入 | 同目录 `img_hero_supremeset_icon_frame.png`，256×256 RGBA，内外轮廓绿边已清理 |
| `DK_icon_global_anniversarytitle`（共用） | Item 5304313 凌霜至尊套装·至尊头衔组件 | **块A** | ♻️已注册 | 使用 256×256 道具图标，避免把 752×192 头衔展示框拉进方形槽 |
| `DK_icon_card_image_90` | Item **180090** 月下定心（凌霜卡） | **块A** | ✅已注册 | ⚠️卡号从 84 改成 **90**，84 已还原为马戏鑪金魅影（台账 D16） |
| `DK_icon_card_image_85` | Item 180085 星海私宴（赛米拉卡） | **块A** | ✅已注册 | 修前 Display/Path 两处都没有、图标全空 |
| `DK_icon_card_image_87` | Item 180087 周年私誓（柳柳卡） | **块A** | ✅已注册 | objPath 已从 1.16MB 大卡面改指 256×256 图标 |

> 2026-08-25 收口：上述 6 个缺失道具 DK 已随 x3-project 提交 `4c4795cc61e` 直推 `dev_festival`；远端核验 Display / Path / tableResInfo / png 均齐。

### 至尊互动界面背景（1000×1600 RGB，走 `Path_UI`）
| DK | 用途 | 归谁 | 状态 | 产出位置 |
|---|---|---|---|---|
| `DK_img_heroclub_frost_104303_interact_frame_bg` | HeroSkin 104303 凌霜至尊互动 CG 独立底图 | **块A** | ✅已接入 | `互动界面相框背景_FINAL候选_20260826\img_heroclub_frost_104303_interact_frame_bg.png`；新列 `DK_InteractBackground`，空值兼容回退 `DK_Background` |

> 2026-08-26 收口：客户端 `a561e4627c7`、配置 `b528ce66` 已直推 `dev_festival`，远端 SHA 精确一致；本地 `ExportTable.py` 全量通过，Jolt 登录代理超时，远端 Jenkins 导表待服务恢复后补触发。

### 头衔框（752×192 RGBA，走 `Path_Activity`）
| DK | 用途 | 归谁 | 状态 | 备注 |
|---|---|---|---|---|
| （凌霜款） | `PlayerTitle 108` 星辉之冠 | **块A** | ✅ | `美术_周年头衔框\凌霜_v3细化\frost_v3d_bold_ribbon.png`（v3d 合成版，端部填充率 61.1%、33% 下垂坠可辨） |
| `DK_liuliu_icon_title` | `PlayerTitle 109` 盛宴之冠 | **块A** | ✅ | `美术_周年头衔框\柳柳_两端方向\liuliu_side_v1_rose.png`（白蓝玫瑰簇，唯一 33% 下还认得出的） |
| ⚠️ 规格 | 头衔是**两张图两个规格**：框 752×192 + 道具图标 256×256，只换一张 = 界面里框还是源节日的 |

### 活动入口图标（124×136 透明底自由形状，走 `Path_Activity`）
| DK | 用途 | 归谁 | 状态 |
|---|---|---|---|
| `DK_img_Activity_anniv_voyage_hud_icon` | ActvGroup **147** 周年巡航子 hub | **块A** | ⏳ |
| `DK_img_Activity_anniv_market_icon` | 珍宝集市 ×2（101346/101347） | **块A** | ⏳ |
| `DK_img_Activity_anniv_voyage_market_icon` | 巡游集市 ×4（101348-101351） | **块A** | ⏳ |
| `DK_img_Activity_anniv_voyage_puzzle_icon` | 拼图 ×2（101833/101834） | **块A** | ⏳ |
| `DK_img_Activity_anniv_voyage_bp_icon` | 巡游BP ×2（102257/102258） | **块A** | ⏳ |
| `DK_img_Activity_anniv_voyage_bp_icon`（共用） | **福箱通行证 W1-W2（102259）** | — | ♻️ 已注册·D20 决定共用 |
| `DK_img_Activity_anniv_hunt_icon` | 外圈内圈 + 门票阶梯（103103/103104） | **块A** | ⏳ |
| `DK_img_Activity_anniv_gacha_icon` | 扭蛋机 ×2 + 庆功宴 ×2 | **块A** | ⏳ |
| `DK_img_Activity_anniv_checkin_icon` | 签到 ×2（101408/101409） | **块A** | ⏳ |
| `DK_img_Activity_anniv_chainpack_icon` | 三条连锁链 711/712/713 | **块A** | ⏳ |
| `DK_icon_actv_anniv_star_rally` | 特殊BP 星光集结 ×2（108202/108203） | **块A** | ⏳ |
| 大富翁 ×4 专属入口图标 | 现用通用 `DK_img_Activity_icon_Monopoly_6`（马戏有专属件） | **块A** | ⏳ 中优先 |

> 📌 **福箱通行证（102259，D20 补配）用的是复用件，不出新图也能上**：
> icon = `anniv_voyage_bp_icon`（已注册；它挂 hub 147、本活动挂 hub 148，列表里不撞脸；
> 故意不用福箱池图标，那会和同 hub 的 101031 撞脸）；bg = `anniv_fund_bg`（540×500 已注册，金钥匙+星空框）。
> 想出专属就出 `DK_img_Activity_anniv_box_bp_icon`(124×136) + `_bg`(**540×500**，别给 540×960，BP 背景槽会硬拉伸)。

### 特殊BP 背景（走 `Path_Activity`）
| DK | 用途 | 归谁 | 状态 |
|---|---|---|---|
| `DK_img_Activity_anniv_star_rally_bg` | 星光集结主界面背景（照马戏 `star_rally_bg` 同槽位） | **块A** | ⏳ |

### 大富翁棋盘（540×960 RGB bg + 184×224 RGBA 岛屿件）
| DK | 用途 | 归谁 | 状态 |
|---|---|---|---|
| `DK_img_Activity_voyage_anniversary_bg_frost` / `_samira` / `_liuliu` | W1/W2/W3 棋盘背景 | — | ♻️ 现网已有已注册 |
| `DK_img_Activity_voyage_anniversary_island_{start,diamond,lucky,treasure,mystery}` | W1-W3 岛屿件 5 张 | — | ♻️ 现网已有已注册 |
| `DK_img_Activity_voyage_anniversary_bg_pirate` | **W4 海盗棋盘背景** | **块A** | ✅ `美术_W4海盗巡航\` |
| `DK_img_Activity_voyage_anniversary_island_pirate_*` ×5 | **W4 海盗岛屿件** | **块A** | ✅ 同目录（格式基准=尼罗那套） |
| `DK_RoleMedel` 棋子模型 | 四期都是通用 `DK_Role_Bunny` | **块A** | ⏳ 3D prefab，非跑图 |
| ⚠️ 规格 | 岛屿件 **184×224 画布不铺满**：主体 bbox ≤157×168、**底边基线固定 y=203**（工具 `美术_W4海盗巡航\_tools\post_island.py`） |

### 复用去年周年庆真件（不用出）
`DK_img_Activity_anniversary_icon_9` / `_bg_1` / `_bg_2` / `_btn_1-3`（ActvGroup 114 整套 HUD，147/148 的边框都指它）
· `DK_img_Activity_anniversary_box_1` / `_box_2`（福箱箱体，去年周年开箱 ActvCrafting 1506 的真件）

### ⛔ 卡外显本体未建 ID（不是出图问题，走美术/外显线）
W2 赛米拉 $19.99 皮（任务书写的 101703 不存在）· W3 二周年主城皮（Skin 表只有 1012=去年那张）·
W4 海盗主题皮 · **W4 海盗纪念卡**（卡号要按 `origin/dev` 现查，84-90 已占）·
凌霜卡第二卡面动态 `frost_t2_face2_dynamic.mp4`（赛米拉/柳柳都有 face1+face2，凌霜只有 face1）

---

## 块B 侧（块B 2026-08-24 提供，块A 不碰）

**已全部落地** → 分支 `feature/anniv-blockB-dk-20260825`（client 仓，2026-08-25 推送）
Display + Path 两处都写完，自查 1593/1593/1593 三段对齐，独立跑 `x3_dk_registry_check.py` 8/8 OK。

| DK | 用途 | 规格 | 状态 |
|---|---|---|---|
| `DK_img_Activity_anniv_hud_icon` | ActvGroup **148** 主 hub 入口 | 124×136 | ✅ 已注册（金「2」表二周年） |
| `DK_img_Activity_anniv_flashsale_icon` | 抢购活动图标 | 124×136 | ✅ 已注册（沙漏，通用不绑主题） |
| `DK_img_Activity_anniv_fund_bg` / `_schedule_bg` / `_wishpool_bg` / `_flashsale_bg` | 块B 四个活动背景 | 540×500 | ✅ 已注册 |
| `DK_img_Activity_anniv_wishpool_fountain` | 许愿池喷泉主体 | 369×512 | ✅ 已注册 |
| ~~`DK_img_Activity_anniv_weekcard_bg`~~ | 周卡背景 | — | ❌ **不出了**，改复用 `DK_img_Activity_anniversary_bg_18`（去年真件） |
| `DK_img_Activity_anniv_visit_icon` / `_visit_bg` / `_visit_pack` | 拜访三件 | 124×136 / 540×500 | ⏸️ 等海盗门头家具资源 |
| 复用去年真件 | 累充 `anniversary_icon_7` / 每日礼包 `_icon_3` / 酒馆 `_icon_8` / 许愿池 `_icon_6` / 酒馆 bg `_bg_6` / **周卡 bg `_bg_18`** | — | ♻️ |

### 🔴 复用去年周年真件的两条硬约束（2026-08-25 块B 实踩）
1. **「旧的复用就行」不等于随便挑一张旧的** —— `img_Activity_anniversary_bg_5` 蛋糕上插着个大大的
   「**1**」（去年一周年）。今年是**二周年**，凡是带去年数字的件全部出局。挑复用件必须**开图看**，
   不能只看尺寸对不对。同尺寸 540×500 的四张里：bg_5 有「1」❌ / bg_6 已被酒馆占 / bg_7 酒馆女招待
   街景（暖棕，偏酒馆线）/ **bg_18 蓝白鎏金飞艇+金币宝箱+八芒星 ✅ 压中色板锚**。
2. **DK 名不能凭印象写** —— 块B 一度把周卡配成 `DK_img_Activity_deepsea_weekcard_bg`，
   以为深海节有周卡背景可复用。实际**全仓只注册过一个周卡背景 DK**（马戏的），深海那个从来不存在。
   **不存在的 DK 不报错、不白屏报警，只是显示空白**，导表也不拦。
   ⇒ 凡是配「复用」，先跑 `KB\方法论\tools\x3_dk_registry_check.py` 确认 Display/Path 两处都有。

## 出图公约（两块共用，块B 已照抄块A 的硬禁令块）

1. **参考图分两类，别混**：①**构图参考**（同类现役件，只看骨架/分层/体量）②**配色参照**（本节日已定稿件）。
   ⚠️ **同构参考图会被模型当成内容参考** —— 深海头衔框的浪花/贝壳/珍珠被抄进了周年头衔框那版。
   出图时只留构图参考 + 配色参照，**别塞同类成品图**。
2. **硬禁令块**（每个 prompt 都带）：`NO red / NO circus tent / NO 深海船锚罗盘舵轮海浪贝壳 / NO 永恒之岛兽首 / 禁任何文字数字`。
3. **纯绿幕 #00FF00 实底出图** → 绿色主导判据抠图（`G-max(R,B)` 软阈值 ~60 + 溢绿抑制）。
   ⚠️ 抠完要查**残留纯绿边**，`verify_transparency.py` 只管透明度**不管色边**。
4. **画布尺寸 ≠ 画面尺寸**：验收必量 **alpha bbox** 并与同族现役件对档（详见 memory `reference_x3_art_resource_spec`）。
5. **必看小尺寸**：出 `_小尺寸可读性检查.png`（100%/50%/33% 三档并排）。
   **33% 下和基准件看不出差别 = 这版没有存在意义**，直接弃。
6. **DK 注册铁律**：`Display_*.asset`（key 不带 `DK_`）+ `Path_*.asset`（key 带 `DK_`）**两处都要写**。
   只写 Path 会被下次 Unity「生成dk」全量重导出**静默清掉**（世界杯 278 个 DK 就这么丢的）。
7. **道具图标走 `Path_Item`、活动图标走 `Path_Activity`**，两套独立 namespace，填错不显示。

## ✅ 阻塞已解除（2026-08-25）
原记「`C:\x3-project` 在 `codex/dev-festival-sync-20260824`、48 个文件未提交、8 个 `UU`」——
那个 codex 同步会话已收工，主工作区回到 `dev_festival`，无冲突。**client 仓可写**。

⚠️ 但主工作区仍有**别人的 20+ 个未提交文件**（spriteatlas / Furniture 贴图 / mcp_*.png）。
⇒ 注册动作**一律开稀疏 worktree**，别在主工作区提交：
```
git -C C:/x3-project worktree add --no-checkout <WT> -b <分支> origin/dev_festival
cd <WT> && git sparse-checkout init --cone
git sparse-checkout set client/Assets/Res/UI/Spirits/ActivityImg_Download \
    client/Assets/Res/Config/DisplayKey client/Assets/Editor/Config/DisplayKey
git checkout
```
提交时**只 add 自己的路径** —— 检出会顺带改 `.githooks/*`，别混进去。
图走 **Git-LFS**（`git check-attr filter` = lfs），add 后应看到 `oid sha256:` 指针而不是原始 png。

## 🛠️ 注册工具（2026-08-25 新建，块A 也直接用）
`KB\方法论\tools\x3_dk_register.py` —— 图进工程 + Display/Path **两处**注册 + 收工自查一条龙。
```
python x3_dk_register.py --repo <WT> --ns Activity ^
    --dir Assets/Res/UI/Spirits/ActivityImg_Download --from-dir <出图目录>
```
- 目录模式下**文件名即 DK 名**（所以出图时就把文件命名成 `DK_xxx.png`，落盘自动去前缀）
- 道具图标传 `--ns Item`（两套独立 namespace，填错整个不显示）
- `--dir` 传的是 **objPath 用的 `Assets/` 相对路径**，落盘时脚本自己补 `client/` 前缀
- 幂等：DK 已存在跳过；**meta 已存在绝不覆盖**（换 GUID 会让引用它的 prefab 全断链）

🔴 **别用 `skills\x3-media\scripts\x3_dk_ingest.py`** —— 它只写 Path 不写 Display，
正好踩中出图公约 §6 那个坑（世界杯 278 个 DK 就是这么被 Unity 重导出清掉的）。

### Path_*.asset 的结构（写脚本前先知道，不然会插错段）
```
paths:
  keys:            <- 纯 key 列表，一行一个 "    - DK_xxx"
  - DK_aaa
  - DK_bbb
  values:          <- ★这行分隔，新 key 要插在它【之前】
  - key: DK_aaa
    objPath: Assets/Res/UI/Spirits/.../aaa.png
```
**两段都要加**，加漏一段不显示。Display 那边则是 `values:` 下的
`- key/type/desc/guid/exportCode` 五行块，**guid 必须是那张 png 的 .meta guid**。
两边条目本来就不严格按字母序（存量 276 处逆序），**追加到末尾即可**，不用排序。
