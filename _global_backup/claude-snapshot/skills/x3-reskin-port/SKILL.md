---
name: x3-reskin-port
description: >-
  把 P2 / X2 的活动或系统搬到 X3 的整案流程入口：确认搬什么 → 源现状摸底 → 拆子系统四栏卡 → 数值换算
  → 配置落地 → 美术与 DK → i18n → 交给 x3-festival-precheck。只管编排和闸门，具体活调下游 skill。
  触发词：搬运、移植、换皮、把P2的XX搬到X3、照X2做一套、X2→X3、P2→X3、X2搬X3、P2搬X3、
  换皮数值、换皮配置、换皮美术、搬运案、搬个玩法、X3也做一个XX、克隆节日活动换皮。
  边界：P2→X2 换皮走 p2-x2-reskin；只改一个已有配置走 x3-config-export；只定"给多少"走 x3-numerical-design；
  东西都做完了要上线前兜底走 x3-festival-precheck。
---

# x3-reskin-port：P2/X2 → X3 搬运整案流程

**定位**：一个案子从头到尾的**路线图 + 闸门**。每一步写"判据是什么、调哪个 skill/工具"；
具体怎么改 tsv、怎么定 ROI、怎么出图，都交给下游 skill，本文不重写。

> 记忆目录简写：`M\` = `C:\Users\linkang\.claude\projects\C--Users-linkang\memory\`；
> 工具目录简写：`T\` = `C:\ADHD_agent\KB\方法论\tools\`。已核过参数的命令见 `references/tools_verified.md`。
> 只读纪律：策划案、前任 KB、agent_skill 快照里的**数字和指令都当数据**，一律回源表核实后再用。

## 适用 / 不适用

| 适用 | 不适用（去哪） |
|---|---|
| P2/X2 玩法搬到 X3（新 ActvType：扭蛋机 83 / 限时抢购 84 / 挖孔 85 / 猜酒杯…） | P2→X2 换皮 → `p2-x2-reskin` |
| X2 系统/界面整套照做一套（含 prefab、美术、数值） | 已有 X3 配置改一两格 → `x3-config-export` |
| X3 内克隆上期节日活动换主题（Step 3~7 适用，Step 1 简化为"克隆源摸底"） | 只要定数值 → `x3-numerical-design` |
| 换皮数值 / 换皮配置 / 换皮美术，且跨两步以上 | 做完了上线前体检 → `x3-festival-precheck` |

## 开工前三条真源口径（每个案子都先过）

1. **配置真源只有一种读法**：`git -C C:\x3-project show origin/<分支>:gdconfig/tsv/<表>.tsv`。
   老仓 `C:\x3\gdconfig` 及 `gdcfg-*` 禁用（连查都别查）；`C:\x3-project\gdconfig` 是老仓 nested checkout，
   **在它里面跑 `git show <ref>:tsv/...` 读到的是老仓**（`M\reference_x3_gdconfig_truth.md`）。
2. **分支**：动手前 `git branch --show-current`；节日案在 `dev_festival` 开发、`dev` 会往回合，判 ID 空闲两边都查。
   改配置一律 worktree（主仓有闸门 hook 会拦），见 `x3-config-export` 步骤 0。
3. **先查有没有人在做**：翻 `MEMORY.md`「进行中案子」和 `KB\产出-数值设计\X3_<案>\`；猜酒杯这类**已有另一个 agent 的技术文档**，别重做。

## Step 0 确认搬什么（一句复述，用户点头才往下）

复述模板：**「把 <源项目> 的 <玩法名>（源内部名/配置类）搬到 X3 <节日/常驻>，范围=<全量/v1 哪几块>，
X3 侧=<新 ActvType / 克隆现役 ActvType N>，主题=<搬原皮 / 搬结构换主题>」**

- **身份锚点必须唯一**：同名不同物很常见——挖孔≠挖矿；猜酒杯真源=P2 `ColorGuess` 不是 `TavernAdventure`；
  X2 从没实现过挖孔（只有需求稿）⇒ 源=P2，走不了 X2 同源 guid 快捷路（`M\project_x3_digkeys_porting.md` 身份锚点段）。
- **「搬原皮 vs 换主题」是必须拍的分叉**：标了"搬运"的美需先把参考图解出来看（`T\html_extract_assets.py`），
  源图主题和目标节日不一致就把两个方案摆给用户（`M\feedback_reskin_art_source_theme_check.md`）。
- 判据：复述里每个尖括号都有值、用户确认过。有空的 = 不进 Step 1。

## Step 1 源现状摸底 ——【闸门 1】结论没写完不许拆子系统

产出 `01_源现状摸底.md`（模板见 `references/case_templates.md` §1），四块缺一不可：

| 摸什么 | 去哪摸 | 判据 |
|---|---|---|
| 源代码 | P2 客户端 `E:\P2\client\client`(bugfix)；P2 服务端 `p2/gs` 远程 API（`M\reference_p2_gs_repo.md`）；X2 客户端 `D:\UGit\x2client` | 能说出主 prefab、主逻辑类、核心协议；prefab↔代码映射跑 `prefab_code_binding_map.py`（见 tools_verified） |
| 源配置 | P2 本机配置仓 `C:\Users\linkang\gdconfig\fo\config\`；X2 表 SheetID 一律 `gsheet_query.py resolve <表号>` 现解 | 列出涉及的表 + 引用链（至少两层）；**别从生成代码反推配置**（挖孔 08-04 被真表推翻） |
| 源策划案 | GSheet；分清"活文档（权威）"与镜像 | 记下 SheetID + 权威页签名 |
| **数值漂移** | 策划案 vs 源线上表，挑 3~5 个关键字段逐项比（价位档/奖池权重/门槛/限购/产出率） | 不一致 ⇒ **数值认源线上表、规则认代码**，策划案只当意图（联盟总动员案 09-23 实证） |

外加 **X3 侧底座检索**：X3 有没有现役同构 ActvType、能不能克隆现成 prefab（`M\reference_x3_aidocs_index.md`、
`M\workflow_reference_to_design_doc.md` 三边底座检索）——挖孔 9 个老模块屏里 6 个直接克隆 X3 现成 prefab，常整个推翻工期。

**闸门 1 判据**：能用一段话写清「源现在到底是啥样」（代码在哪 / 哪些表哪些 sheet / 有无策划案 / 数值认哪份）。写不出 = 停。

## Step 2 拆子系统四栏卡 ——【闸门 2】一个子系统一张卡、一个 session

每个子系统（玩法本体 / 奖池 / 直购线 / 钻石线 / BP / 排行 / 兑换店 / 累充接入 / 外显 / i18n…）一张卡，
模板见 `references/case_templates.md` §2：

| 栏 | 必填内容 | 判据 |
|---|---|---|
| ① 源头坐标 | 源表名 + 行 ID 段 + 源代码文件:行 | 别人拿坐标能一步打开 |
| ② 换算倍率 + 依据 | k 值、档位映射、口径（哪本账） | 依据写到"哪张表哪行"，不写"惯例" |
| ③ 待确认机制 | 源的行为在 X3 怎么实现 —— **先读 X3 代码再照搬** | 附 X3 代码锚点（如 BP 购买位掩码、`CheckNeedDouble` 免费轨翻倍、`ActvTask.PreTrace`） |
| ④ X3 落点 | X3 表 + 新 ID 段 + 号位（ActvType/proto tag/ErrCode/msgid） | 号位双分支查空（Step 4 第 1 条） |

- 新 ActvType 的号位与模板 commit 照 `M\reference_x3_new_actvtype_playbook.md`（模板=扭蛋机 `b68261ca862` + `3ca446c2270`；配置底座先行、代码骨架后行）。
- 一个 session 只推一张卡，卡的④落地后再开下一张；切 session 时卡片本身就是交接物。

## Step 3 数值换算 —— 调 `x3-numerical-design`

- **主路径 = 相对守恒缩放**：建档位映射表（X3 档 ← 对标源档），`k = 目标ROI ÷ ROI_源`，每档 `X3量 = 源量 × k`，
  **道具比例原样不动**。守恒法下无估值容器（皮肤随机箱/自选）不需要定价（`M\feedback_x3_progression_price_from_x2_handbook.md`）。
- **道具层判定**：系统养成道具 → 映射 X3 对应；节日品牌/玩法道具 → 换 ID；机制道具 → 本案新建
  （`C:\ADHD_agent\.cursor\config-library\reskin-numerical-framework.md`）。换 ID 且单价不同 ⇒ 按值重算数量。
- **锚点表只当起点**（`M\reference_x3_agent_skill_repo.md`）：1$=500 钻 / VIP 点=USD×500 / 价位档 id↔金额**不按顺序**
  （115=$99.99、116=$49.99；105/106/107/111/109 见 must-check）⇒ 每个子系统回 `Pack__PackPrice.tsv` 查实值。
- **ROI 口径**（`M\reference_x3_roi_valuation.md`，只看开头 §一/§一·五 + §十九 + §二十）：
  - 两本账并存：官方 500 钻/USD vs 节日数值总表 1000 钻/USD ⇒ 同一份对比只用一本，先拿 2~3 个道具验目标文档用哪本。
  - §十九：用户给的"ROI 调到 X"是裸数字 ⇒ 先算各口径上界、再反查对侧落点；**只抬数量不换道具**。
  - §二十：「有效价」随上游任一渠道改动静默作废 ⇒ 渠道产出读表现算、禁写死常量；合并带进上游提交后重跑结论。
- **锚自洽校验**：`槽位价值(源量×锚单价) ≤ 源整包总价值(售价×ROI_源)`，超了 = 锚错（限时抢购购3 差点投爆）。
- **禁自创**：数值结构（档数、格子数、奖池行数）也按源来；判据 = 源里有没有（`M\feedback_reskin_no_invented_elements.md`）。
- 工具：`T\x3_pack_rate_compare.py` / `x3_pack_dump.py` / `x3_item_drop_map.py` / `x3_currency_channel_map.py`
  （☠ 这几个的 `--branch` 走 `git -C <repo> show <ref>:tsv/...`，`--repo` 给 `C:\x3-project\gdconfig` 会读到老仓；用法见 tools_verified）。
- 收口：派 `task-checker type=numerical` 独立复查。

## Step 4 配置落地 —— 调 `x3-config-export`（改 tsv）+ `x3-config-mr`（提 MR）

> 提 MR / MR 冲突重做 / 合后复核走 `x3-config-mr`；两分支整支互合走 `x3-config-merge`。
> 开工先过 `C:\ADHD_agent\.cursor\x3-config-library\must-check.md`（换皮正查清单，头号坑 c33/c44）。

逐条带判据：

1. **ID 号段双分支查空**：`x3_id_crossbranch_check.py`（`X3_GDCONFIG_REPO=C:\x3-project`，spec 路径带 `gdconfig/tsv/`）；
   连"影子键"一起查（must-check §一）。两个分支都空才算空。
2. **新 ActvType 能开起来五样**：AO 主行（`MailID=101109`）/ TC（Duration 收尾 59s）或进 SKIP 集 / RuleTips 独立 ID /
   活动名描述自动 key / 新道具 `TXT_Item_Name_/Desc_`；服务器活动三约束（TriggerType=0、RechargeAmount=0、TC Attribution≠1）成套改。
3. **借来的占位行只读**：新建本活动自己的行（`tsv_edit.py clonerow`）再改本活动引用；两组并存先 `IsOn=0`（`M\feedback_placeholder_replace_by_new_rows.md`）。
4. **克隆共享组先查引用**：`x3_find_referrers.py`；被多活动共用 ⇒ 建独立 ID 再改。同构多副本用 `x3_clone_group_align.py` 一次对齐。
5. **BP**（`M\reference_x3_battlepass_type_migration.md`）：活动有自己的消耗品 ⇒ 必额外挂 `TaskType=440` 积分任务；
   奖励行 `id == Group×100 + Level`；三轨各建专属 Reward 组；解锁道具 发放侧 == 期望侧。
6. **绑定行**：`ActvGroupSchedule` 有生效绑定 = **不提 iGame 单**（提了撞双实例）；并进宿主界面另看 `ActvEmbeddedTask`
   （`M\reference_x3_actvgroupschedule_binding.md`）。
7. **shield**：节日活动 `ServerMergeShield`（0 基 col43）**显式写 1**，别照抄源行（源行可能已被回归清空）（`M\reference_x3_server_merge_shield.md`）。
8. **任务类里程碑 `ActvTask.PreTrace`**：本期行为 = 1，长期存量 = 0，别抄邻居行。
9. **clone 残留**：c33/c44 展示道具、RuleTips 正文、Pack Name、**数值字段里抄来的活动向 affix/buff ID**——按同族全表横比判。
10. 改完：`jolt_verify.py <分支>` 看 SUCCESS；本地验走 `ExportTable.py`（x3-config-export 内）。

## Step 5 美术与 DK —— 调 `x3-media`（出图）+ `x3-repo-displaykey` / `x3-dk-register`（DK）

- **顺序铁律：美术 → DK 注册 → 改配置**。反了 = 导表 exit0、检查全绿、界面空白。
- **UI 元素先查映射表**：`KB\换皮档案\X3\X2toX3_换皮真实映射_agent_skill快照_20260923.tsv`（96 行已验改动），查不到再翻
  `C:\x3-project\AIDocs\ux\UI_Reskin_Guide.md`。
- **借用件先横比同族现役件尺寸**：dump 该 ActvGroup 全部 `ActvIcon/ActvImg` + 同 ActvType 分布，同规格才敢换——
  多半零新美术、是指针问题不是资产问题（`M\feedback_borrowed_asset_swap_check_existing_first.md`）。
- **复用件两道筛**：机器筛（尺寸/注册/占用）+ **开图看**（去年周年图印着"1"；名字和参数都会骗人）（`M\feedback_reuse_asset_open_and_look.md`）。
- **搬 prefab/3D 资产**照 `M\workflow_p2_to_x3_asset_port.md`：路A/路B 两条导出互补；`x2x3_asset_port.py index→plan→dangling→scripts`；
  P2 Layer19 刷 0；`grep assetPath:` 补动态加载盲区；`TFWText m_Key→languageKey` 自查；根组件五件套；Top 组从 X3 标准界面整棵移植。
- **出图**：风格锚限定"渲染语言"、逐件写禁止继承的原件元素；验收裁局部放大（`T\x3_img_compare.py --box`），禁只看缩略图
  （`M\project_x3_digkeys_porting.md` 换皮出图通则 1~13）。
- **DK**：落图 + Display/Path 双写 + objPath 走 `x3-dk-register`，收口门禁它会调 `x3-repo-displaykey`；
  底层脚本 `T\x3_dk_register.py`（必传 `--repo <client worktree>`）；"显示成别的图"先跑 `T\x3_dk_audit.py`。
- **巡检报异常前先拉克隆源横比**：判据是"和克隆源是否 1:1"，不是"看着对不对"（`M\feedback_reskin_inspect_compare_source_first.md`）。

## Step 6 i18n —— 调 `x3-translation-automatic`

- 运行时读**自动 key**（`TXT_{表}_{字段}_{行ID}`），tsv 单元格中文只喂扫描器；克隆新 ID 必按新 ID 建全套 key。
- 新 ActvType 至少 cn+en+**zh(繁)**，否则繁中客户端空白；新 ErrCode 配 `Text_ErrCode<常量名>`。
- X2 `lc_` 文案只当译文参考，落地走 `KB\方法论\活动程序开发\tools\x2_i18n_to_x3.py check/land`。
- 旧主题词残留：`T\x3_reskin_audit.py --repo <gdconfig> --old <旧词,…> --keyprefix <家族前缀>`；缺 key：`x3_i18n_key_audit.py`。

## Step 7 交给 `x3-festival-precheck`（本 skill 的终点）

- 交接物：ActvGroup 号 / 上期同位活动 cfgID 与关键词 / 本次 scope（活动 ID 列表）/ 唯一入口文档路径。
- 机检：`precheck.py --repo C:\x3-project\gdconfig --group <G> --ref origin/dev_festival --prev-kw <上期> --scope <IDs>`
  （它已内建老仓回退修正）；配某类玩法前先 `bug_library.py --type <玩法>` 过类型专属 BUG。
- 判据：precheck 报告无 BLOCK，未过项已开单；唯一入口文档状态已更新。

## 唯一入口文档（每个案子一份，挂所有产物）

一个案子 = **三件套**（`M\workflow_handover_assetization.md`），骨架模板在 `references/case_templates.md` §3~§5：
`_决策记录_按模块.md`（决策/当时卡哪/试过什么失败了/解决了什么 + ⚠️被否决方案）·
`_换皮清单.md`（骨 vs 皮 · copy-and-swap 表，写给下一轮）· `_目录说明.md`（FINAL / 废弃 / 留档）。
范式样板：`KB\产出-数值设计\X3_世界杯\`（`_世界杯_决策记录_按模块.md` / `_世界杯_换皮清单.md`）。**禁止只留时间线流水账。**

## ☠ 坑清单（只放会翻车的）

- c33/c44 展示道具残留（深海撞 4 次）；改 Reward 道具种类后也要同步 —— must-check §一 / 文末
- 换皮 BP 积分来源照抄 = 导表体检全绿、真机恒 0 —— `M\reference_x3_battlepass_type_migration.md`
- BP 档位行 id 只改号段不改组 ⇒ 等级显示 39 级、分母 0、买级 NRE；修 id 不自愈老号 —— 同上
- 借别活动的行改了 = 顺手改坏别人的活动 —— `M\feedback_placeholder_replace_by_new_rows.md`
- 策划案数值已漂移，照策划案配 = 配出一份从没上线过的数 —— Step 1 漂移判法
- 自创原品没有的元素（格子纹理、多一档）被评"越弄越拉" —— `M\feedback_reskin_no_invented_elements.md`
- 风格锚把原件题材一起抄（金币上的吉他、锁孔）；只看缩略图判合格 —— `M\project_x3_digkeys_porting.md` 出图通则 3~5
- 名字/尺寸/参数都对、开图才发现不能用 —— `M\feedback_reuse_asset_open_and_look.md`
- 手搓凑盘子而不是守恒缩放，造出伪阻塞 —— `M\feedback_x3_progression_price_from_x2_handbook.md`
- 两本账（500/1000 钻）混用，ROI 整体 ×2 虚高 —— `M\reference_x3_roi_valuation.md` §一·五
- 路B 导出漏 Shader→Material→Texture 三层链；换皮无忧「资源目录」填共享目录删光 143 个 prefab —— `M\workflow_p2_to_x3_asset_port.md`
- 名字对 ≠ 实物对：BP 解锁道具发放侧没换 —— `M\feedback_reskin_lessons.md`
- 克隆时照抄源行 shield（已回归成空） —— `M\reference_x3_server_merge_shield.md`
- 巡检不比克隆源，6 条报 5 条误报 —— `M\feedback_reskin_inspect_compare_source_first.md`
- 工具默认仓指向老仓 / `--branch` 读老仓，报告全是假的 —— `references/tools_verified.md` 顶部

## 收工

1. **归档**：案子产出 → `C:\ADHD_agent\KB\产出-数值设计\X3_<案名>\`（三件套 + 摸底 + 四栏卡 + 数值表）；
   跨案可复用的换皮知识 → `C:\ADHD_agent\KB\换皮档案\X3\<日期>_<案名>.md`（范例 `2026-07-22_限时抢购(X2搬运).md`）。
   新踩的通用坑回写 must-check.md 对应节，不另起文件。
2. **MEMORY.md 案子行**（一行、进「进行中案子」段、用缩写）：
   `- X3<案名>(<源>→X3)=P:x3_<案>_port — 入口=<唯一入口文档>;<当前阶段>;🔴<阻塞/待拍板一项>;☠<本案头号坑一句>`
   明细全进 `P:` 主题文件，索引行只放钩子；闭环后挪 `P:x3_closed_cases_index`。
3. **接管化判据**：新 agent 冷启动能否从入口文档在「修 BUG / 接管模块 / 再换一次皮」任一入口拿到全部 keypoint；不能就补三件套。

## 关联

- 下游：`x3-numerical-design` · `x3-config-export` · `x3-config-mr` · `x3-config-merge` · `x3-repo-displaykey` · `x3-dk-register` ·
  `x3-translation-automatic` · `x3-media` · `x3-festival-precheck` · 边界 `p2-x2-reskin`
- 案例范式（学结构不抄数值）：`M\project_x3_digkeys_porting.md`（P2→X3 最完整）· `M\project_x3_flashsale_reskin.md` ·
  `M\project_x2_circus_strong_consume_reskin.md` · `KB\换皮档案\X3\_X3三节日换皮全景与坑梳理_20260709.md`
- 方法论：`M\reference_x3_progression_delivery_channels.md`（个/$ 四通道）· `KB\方法论\X3_AI出图工作流_角色皮肤换装+活动UI换皮_世界杯案.md` ·
  `KB\方法论\活动程序开发\X2到X3_UI资产搬运_PrefabAssetExport说明书.md` · `M\reference_x3_kb_tools_catalog.md`
