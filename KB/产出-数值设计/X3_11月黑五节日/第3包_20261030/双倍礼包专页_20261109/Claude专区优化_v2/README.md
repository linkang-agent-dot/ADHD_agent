# _FINAL_ 定稿 11-09｜多倍券活动（领券 + 礼包专区）效果图

**用户 11-09 确认「其他没问题了，开干」**：v2.3c + 横幅新文案（v2.3d）= 定稿，多倍券 Codex 照此实现；界面疑问经 leader 转 Claude。

**定稿入口**：`FINAL/`（14 个文件，全部 `_FINAL_` 前缀）
- `_FINAL_多倍券活动_领券+礼包专区_评审页_20261109.html`：单文件评审页（图片内嵌），规则、来源、已定项都在里面
- `_FINAL_01` 主界面 HUD 入口 · `_FINAL_02` 领券页（现役 UIActvTaskTemplate 原样替换）· `_FINAL_03~07` 礼包专区（推荐 / 两种跳入定位 / 船只与海妖 / 切档状态）· `_FINAL_08~12` 原入口券标识（酒馆特供按钮右下角、获取途径窗按钮上方）· `_FINAL_13` 引导弹窗（沿用）

**实现口径速查**（详见评审页第 0 / 6 节）：活动界面 = `UIActvMainPanel` 外框 + 两个子页（领券 = `UIActvTaskTemplate`，礼包专区 = 礼包卡列表），从 HUD ×2 券进入；分类 3 页签（推荐 / 英雄 / 船只与海妖）；卡片 = 格子式（核心道具 ×2 角标、钻石 / VIP 小格不翻倍），购买区 = 价格按钮 + 箭头档位点（到头变灰不循环）+ 积分条（PackPrice.Points）+ ×2 券压按钮右下角；翻倍包新 SKU、同价、扣 1 券、本期限购 1、不计入累充；R 级默认档 = 该 R 级订单占比最大的价位（映射表见 Codex 方案）；获取途径窗「双倍购买」→ 跳专区定位原档再买；领券 6 任务（登录 1/2/3 天、累充 $5/$20/$100 按普通累充），不显示进度，前往 / 领取 / 已领取。

**废弃（不要再用）**：`candidates/`、`candidates_v21*/`、`candidates_v22/`、`candidates_v23/`（含 AI 领券页 T1）、`candidates_v23b/`、`candidates_v23c/*/S?.png` 与 `*_fixed.png`（改字前）、`layout/`、`layout_v21*/`、`layout_v22/`、`layout_v23/`、`layout_v23b/`、`*旧口径.py`、`build_layout_v22.py`、`dispatch_reskin.py`、`dispatch_reskin_v21*.py`、`dispatch_reskin_v22.py`、`dispatch_reskin_v23.py`。
**重建链路（留档）**：`build_layout.py`→`layout_v23c/` → `dispatch_reskin_v23c.py` → `fix_v23c.py` → `retext_banner_desc.py`；`build_task_page_native.py`、`build_hud_entry.py`、`build_entry_marks.py`；评审页 `build_review_v2.py`（读 `selection_v2.json`）。

---
# 多倍券专区 v2.3c：分类 + 非文字切档 + 入口（Claude 出图，11-09）

**唯一评审入口**：[多倍券专区v2_分类与切档_效果图待确认_单文件.html](多倍券专区v2_分类与切档_效果图待确认_单文件.html)（图片全部内嵌，隔离目录渲染过，375 宽手机布局正常）。

只出效果图，用户确认前不写游戏代码；没改 prefab、tsv、主仓。原礼包上的「可用双倍券」标识由 Codex 在 `../道具与原礼包标识_v1/` 出图，本目录只管入口分类、跳转定位和专区本身。

## v2.3c（11-09 晚，用户经 leader 定）
- **领券页 = 现役 UIActvTaskTemplate 实机截图原样替换**（用户：不要自创）：底图 `refs/现役入口_20261109/09_…食材囤积`（通用木纹组框），领取绿钮 / 已领绿勾取自 `11_…三态同屏`。**不显示进度**，按钮三态 = 前往 / 领取 / 已领取；积分条只在礼包专区卡上。产物 `entry_marks/T2_领券页_UIActvTaskTemplate现役替换.png`（`build_task_page_native.py`）。现役「领取」是一键全领。
- **礼包卡购买区四件套**（照现役所有礼包）：价格按钮 / 档位箭头 + 圆点 / 积分条（数值 = `Pack__PackPrice.Points`，每 $1 = 10 点，原礼包价位配置，与「不计入累充」无关）/ 蓝金 ×2 券压按钮右下角。
- **底部页签**：「领券」= 券图标；「礼包专区」= 客户端现役 `NewSprite/Common/Icon/common_icon_pack.png`。AI 图里的绿礼盒用 `fix_v23c.py` 统一替换；S5 第 4 卡 AI 画成船只材料，已用第 2 卡格子条覆盖。
- 顶栏不加积分位（用户更正）。
- v2.3d：礼包专区横幅描述改为「黑五专享！限时礼包双倍奖励！」（`retext_banner_desc.py` 在 *_fixed.png 上擦字重写 → `*_fixed_desc.png` 为主选）；领券页描述不变。

| v2.3c 产物 | 状态 |
|---|---|
| `entry_marks/T2_领券页_UIActvTaskTemplate现役替换.png` | **主选** |
| `candidates_v23c/S1,S2,S3,S5,S6/*_fixed_desc.png` | **主选**（`*_fixed.png` 为改字前一版） |
| `candidates_v23c/*/S?.png`（未修原图）、`candidates_v23/T1`（AI 领券页）、`candidates_v23b/` | **废弃** |

## v2.3（11-09 傍晚，用户经 leader 定）
- **做成活动界面**：外层 `UIActvMainPanel`（顶部活动组标题栏 + 底部子活动页签栏 + 左下返回），两个子页共用 `UIActvTaskTemplate` / `UIActvCumRecharge` 的 Top 区（`Root/Animation/Top`：`txt_title` / `txt_desc` / `Time`，规则按钮 `Top/btn_info`）。风格参考图 = 周年庆累充实机截图 `Pictures\X3验收\X3-9月周年庆\周年录屏\累充.png`。
- **领券页签** = 复用 `UIActvTaskTemplate` 任务列表：6 条（登录 1/2/3 天、活动期间累充 $5/$20/$100），每条 1 张券；累充按**普通累充名单**算，所有正常付费都计入。三态：未完成（红进度 + 灰按钮）/ 可领取（绿领取）/ 已领取。
- **专区页签**：分类 3 个——推荐 / 英雄 / 船只与海妖。推荐按近 30 天 GMV 排（治疗 → 异国美酒 → 加速 → 英雄美酒），这些 SKU 其他页签照样出现。
- **HUD 入口**：蓝金 ×2 券放进主界面活动网格（尺寸 / 底座 / 标签照邻居），红底白字券数量角标，点了进本活动「专区 / 推荐」。截图里借用的是 eb 测 3735 的 GM 测试宝箱位（非现役），正式排序按 HUD 配置。产物 `entry_marks/H1_主界面HUD入口.png`（`build_hud_entry.py`）。
- **已定**：箭头到头变灰不循环；获取途径窗「双倍购买」→ 跳进专区定位原档再买（不当场买）；翻倍包与原礼包同价、买一次扣 1 张券、没券买不了、本期限购 1；翻倍包不计入累充。
- **已定（11-09 晚）**：R 级默认档 = 每个 R 级默认停在这一类里该 R 级订单占比最大的 SKU 价位，映射表见多倍券 Codex 方案；推荐页签的通用加速三档可切。至此无待定项。

| v2.3 产物 | 状态 |
|---|---|
| `candidates_v23/T1/T1.png`（领券） | **主选** |
| `candidates_v23b/S1,S2,S3,S5,S6` 主图 `*.png`（3 页签） | **主选** |
| `entry_marks/H1_主界面HUD入口.png` | **主选** |
| `layout_v23b/`（`build_layout.py`）→ `dispatch_reskin_v23.py <屏名>` | 重建链路 |
| `candidates_v23/S*`（4 页签版）、`candidates_v22/`、`layout_v23/`、`build_layout_v22.py`、`dispatch_reskin_v22.py` | **废弃** |

## v2.1 口径（11-09 下午，用户经 leader 逐条定，覆盖下面 v2 的对应条目）
- 专区卖**新建翻倍礼包**（新 SKU），每个**本期限购 1**，买完显示「已购买」；原礼包的限购、刷新周期、链式顶档只影响原入口当前显示哪个 SKU。
- **翻倍礼包不计入累充**（用户 11-09 定）：买翻倍包的金额不算进节日累充 / 酒馆特供积分等任何累计充值进度；原价购买原礼包照常计入。
- **主界面 HUD 入口**（用户 11-09 定）：专区单独一个主界面 HUD 图标，用蓝金 ×2 券，摆放和尺寸照同列其他 HUD 图标，图标上显示红点或券数量，点击直接进专区。效果图待现役主界面截图（已请 leader 安排 eb 截）。
- **只有核心道具翻倍**（按 2810016 的思路）：核心道具 = ground_truth.json 里的 bonus_items；unchanged_items（钻石、VIP、积分）保持原量。
- **卡片 = 现役礼包格子**：只放图标和数量，不写道具名（点图标看 tips），不写解释文字。翻倍区是正常大小格子 + 金底条 + 右上角红「×2」；不翻倍区跟在后面，格子小一号，不加任何标记。内容全部列出来（加速礼包拆 1h / 5m / 1m 三格）。
- **券图标统一用 Codex 的蓝金 ×2 券**（`多倍券效果图_20261106/candidates/05B_券图标`，去黑底后放在 `_assets/coupon_x2.png`）：专区顶部券数量、卡片「×1」、原入口标识都用它。原入口**只放图标、不配文字**，放在价格 / 购买按钮上方。
- 入口按两组：A 酒馆特供；B/C/D 获取途径窗（实机截图确认 D 也是左右翻页）。C 等级不够截不到，借用 B 的截图示意。
- v2.2（用户定）：酒馆特供的券图标压在**购买按钮右下角**，白名单内且当前可买的卡都放，已售罄 / 不在名单的不放；「钥匙 +1 / 剩余购买次数」不动。获取途径窗保持按钮正上方。

| v2.1 产物 | 状态 |
|---|---|
| `candidates_v22/S1~S6` 主图（S5 用 `S5_fixed.png`：alt1 有两格数量互相写反，已用 PIL 对调） | **主选** |
| `entry_marks/A1~A3, B1, D1`（实机截图 + 贴券图标，`build_entry_marks.py`） | **主选** |
| `layout_v22/`（`build_layout.py`）→ `dispatch_reskin_v22.py <屏名>`（一次只建一个任务） | 重建链路 |
| `candidates/`、`candidates_v21/`、`candidates_v21b/`、`candidates_v21c/`、`layout/`、`layout_v21*`、`dispatch_reskin.py`、`dispatch_reskin_v21*.py`、`*旧口径.py` | **废弃**（旧口径：文字说明 / 钻石也 ×2 / 用券文字） |

## 状态（v2 第一版，部分已被上面覆盖）
- ✅ 专区：4 个页签（常用 / 英雄 / 船只 / 海妖）、箭头 + 档位圆点切档的各种状态、从异国美酒 $59.99 跳进来的定位示例。
- ✅ 19 SKU 入口分类表（依据配置和代码，**没有实机验证**）。
- ⏳ 各入口「标识位置 → 两个选项 → 跳进专区」三组图（A 酒馆特供 / B+C 左右翻页获取途径窗 / D 治疗药水竖排获取途径窗）：在等现役截图（leader 已排给 linkang-eb，放到 `../refs/现役入口_20261109/`）。

## 决策（按模块，标明来源）
| 模块 | 结论 | 来源 | 被否决 / 备选 |
|---|---|---|---|
| 分类 | 4 个页签：常用 = 治疗 + 加速；英雄 = 异国美酒 / 传奇信物 / 英雄美酒 / 冒险阅历；船只 = 材料 / 养成；海妖 = 驯养 / 地牢药水 | 建议 | 原来 10 张卡一页两列（用户否了）；船只和海妖合并成 3 个页签（备选，嫌空时用） |
| 切档控件 | 价格按钮两侧放 ItemObtain 现成的箭头贴图 `img_ledger_anniu_jiantou2`，下面加档位圆点，去掉「切换档位」文字按钮 | 用户要非文字切档 + 建议 | 文字按钮（用户否了） |
| 首档 / 末档 | 到头那一侧的箭头变灰，不回到另一头 | 建议 | 和 ItemObtain 一样首尾循环（现役行为，备选） |
| 不能买的档 | 价格按钮变灰 + 红字「已售罄」，箭头照常可点 | 建议 | — |
| 链式礼包 | 2810002/06/30/40/43/45 买完会顶出下一档（不在白名单）：专区里这一档显示已售罄；原入口的标识跟着消失 | 代码 / 配置事实 | — |
| 跳入定位 | 打开目标页签，滚到那张卡，选中原来那一档，金边高亮 + 「刚才的礼包」角标；之后不再自动跳回 R 级推荐档 | 用户已定（定位原 SKU）+ 设计补全 | — |
| 获取途径窗点了怎么走 | 推荐：沿用同一张引导弹窗，但「双倍购买」当场用券买，不跳专区（玩家正缺东西，跳走会打断流程） | 建议，需用户拍板 | 跳专区定位（和已定规则一致，备选） |
| 4903008 $4.99 | 和白名单档在同一个地牢获取途径窗里，翻到这一档时不显示标识，点击走原来的购买 | 代码 / 配置事实 | — |

## 入口事实（代码 / 配置）
- A：`UIWeekSpecialPack.prefab`（Recharge/，PackType=28，`Pack__WeekSpecial` 的 Group 1/2/3 对应每日 / 每周 / 每月）。
- B / C / D：`ItemObtain__ItemObtain` 中 ObtainType=7（FAST_BUY_GIFT_PACK）的 735 / 100525 / 875 三行，都渲染在 `UIItemObtain.prefab` 内嵌的 `UIIOPackContent.prefab`。B 和 C 是左右箭头横向翻页（默认档 = 第一个满足需求量 × RECOMMEND_ENOUGH_MULTIPLE 的档，首尾循环）。D（57005）用 `verticalPackSlots` 竖排两档，由 UITopResource / UIHeroUpRouteHurt 打开。C 由 `UIHelper.Mecha` 用 equivalentItemIDs 打开（体力换算）。

## 产物目录
| 文件 | 状态 |
|---|---|
| `多倍券专区v2_..._单文件.html` | **FINAL 候选（待用户确认）** |
| `candidates/S1_常用_券入口默认_重出3/S1r3.png` | 主选 |
| `candidates/S2_英雄_从异国美酒59.99跳入/S2.png` | 主选（S2_alt1 把「阅历」写成「美历」，废弃） |
| `candidates/S3_船只/S3_fixed.png` | 主选（原图「原量」写成「原晶」，用 PIL 改了一个字；S3.png / S3_alt1 废弃） |
| `candidates/S4_海妖_含售罄档/S4.png` | 主选 |
| `candidates/S5_切档状态对照/S5.png` | 主选 |
| `candidates/S1_常用_券入口默认/`、`S1_..._重出/` | 废弃（AI 画成了船只页签，内容是编的；「重出」是 worker 复用了旧结果，md5 和原图相同） |
| `layout/*_布局.png` | 结构稿（真图标 + 现役箭头贴图拼装），不是成品 |
| `build_layout.py` → `dispatch_reskin.py`（每跑一次都是新的计费任务）→ `build_review_v2.py`（读 `selection_v2.json`） | 重建链路 |
| `inspection.json`、`gui-evidence.json`、`网页验证/` | GUI SOP 证据 |
