---
name: x3-festival-precheck
description: >-
  X3 节日封包前总检（上线前体检 / 出包前自查 / 节日验收）。把「节日活动配置 + i18n + 美术DK + 客户端代码 + 提单部署」
  **定位＝东西都做完之后跑它兜底**，不参与"怎么配"。按判据来源分四步：
  ① 机检（precheck.py 一条命令扫 25+ 项）→ ② 语义查（派 task-checker type=festival-review，
  查要 dump 内容才知道对不对的）→ ③ 真机（只有跑起来才暴露的，按改动分三档）→ ④ 提单核对。
  未过项直接开 Jira 单。清单来源＝X3NEW 2192 条缺陷里筛出的 424 条节日 BUG 逐单读根因 ＋三节日换皮实战坑。
  触发词：节日检查、封包前检查、上线前检查、活动上线体检、节日自查、出包前过一遍、节日验收清单、
  这个节日能不能发、活动配好了帮我查一遍、precheck。
  ⚠️ 本 skill 管「上线前把关」；换皮开工正查走 .cursor\x3-config-library\must-check.md；改配置走 x3-config-export。
---

# X3 节日封包前总检

## 什么时候用

- 节日配置写完、准备封包 / 提测 / 提单前 —— **这是本 skill 的主场**。
- 版本合并（dev_festival ↔ dev）之后、发版之前，确认没被合并冲掉。
- 有人问「这个节日还有什么没检查的」。

不适用：换皮刚开工（走 `must-check.md` 正查）、单点改配置（走 `x3-config-export`）、
线上已出事要定位（走 `workflow_bugfix_ops`）。

## 输入

开跑前要拿齐 5 样（ActvGroup / ref / 上期关键词+cfgID / 提单清单 / 玩法清单）——
**拿不齐就别跑，结论会是假的**。逐项说明见 `references/checklist.md` 开头那张表。

## 定位：只有一个时机 —— **东西都做完了，跑它兜底**

不管配置/美术/代码/翻译是谁做的、做了多久，**做完之后过一遍**，告诉你还有什么没对。
它不参与「怎么配」——那是 `must-check.md`（换皮正查）和 `x3-config-export`（改配置）的事。
**你要是还没配完，来早了。**

所以流程不按时机切，按**判据来源**切 —— 一条判据能被什么东西判出来，决定它该谁查：

| 查法 | 判据来源 | 谁执行 |
|---|---|---|
| **① 机检** | 配置表字段、引用关系、i18n key —— 脚本一条命令扫得出 | `precheck.py` |
| **② 语义查** | 要 dump 内容 / 跟克隆源逐行比才知道对不对 | 派 `task-checker type=festival-review` |
| **③ 真机** | 只有跑起来才暴露（交互、时序、跨天） | QA / 自己，**按改动分三档** |
| **④ 提单核对** | 只有对着运营清单才知道 | 提单的人 |

四步顺序执行，前一步的报告是后一步的输入。

> ☠ **别再把它拆成「配前/配中/配后」阶段**（2026-09-22 拆过一次又改回来）：它只有一个时机，拆成阶段会把「配的时候该做的事」和「兑底查」混在一起，还会把同一件事（自查/交叉查）重复列两遍。**分步的唯一依据是「这条判据能被什么东西判出来」。**
细则见 `references/checklist.md`。

### ① 机检 —— 一条命令

```bash
python C:\Users\linkang\.claude\skills\x3-festival-precheck\scripts\precheck.py ^
  --repo C:\x3-project\gdconfig --group 147,148 ^
  --ref origin/dev_festival --prev-kw 马戏,深海 ^
  --prev-id 101028,102244 --client C:\x3-project ^
  --out 封包前机检_<节日>_<日期>.md
```

退出码：有 BLOCK = 1，否则 0（可挂 CI / 收工自检）。
报告分 🔴BLOCK / 🟡WARN / ✅OK 三档 —— **WARN 不是"可以忽略"，是"脚本判不了，要人看一眼"**。

其余机检命令（累充白名单差集、Reward 组体检、DK 三层、i18n 自动 key、导表校验）见
`references/commands.md`，命令全部对过 argparse，可直接抄。


## 新付费点连带项 A–F（2026-11-13）

`precheck.py` 默认同时跑以下机检；`--payment-links-only` 只保留A–F，**不会跳过分支核验和iGame对账**。输入为 `--group 168,173` 或 `--ao <本节日AO清单>`，两者互斥；**`--ref` 必须显式传，推荐 `origin/dev_festival`**，省略/空值退出2，绝不回落工作区。启动即锁定为一个commit SHA，配置和服务端代码均读该SHA。

| 检查 | 规则 | 等级 |
|---|---|---|
| A / PAY-A | 按本节日正式引用链圈IsOn=1、Price非零且GemPrice为空的Pack；累充空白名单按全局900计分；每日充值仅有902任务才核白名单，只有901不消费白名单；其余逐AO、逐同窗包查缺口，缺包须精确文件豁免 | BLOCK |
| B / PAY-B01 | 有付费包/付费消耗的主玩法，没有对应Content的累充AO把其包纳入白名单；对应关系看宿主绑定或真实奖励道具链，不能拿别的玩法累充凑数 | BLOCK |
| B / PAY-B02/03 | 缺每日充值/BP、上期同玩法有而本期没有的配套 | WARN |
| C / PAY-C | Content配ServerRank时，ActvType需在ServerActivityRankMeta准入、建榜、发奖、删榜四条路径有case；新发奖委托GetLocalSettleRankTypes时继续读该方法；只在注释中出现不算 | BLOCK |
| D / PAY-D | 实际兑换NeedItem或启用商城ShopItemCfg.ConsumeItem类回收必须11001×1（1分钟通用加速）；抽奖消耗类必须R2100、实际1002×1；展开Reward核单价和随机范围；用途未知也拦。已批准例外须精确AO/道具/Reward/单价及用户原话出处 | BLOCK |
| E / PAY-E | 明确AO及其实际Pack/Reward/Content链在该ref tip存在；只在工作区存在不算。BP/权益解锁包本来可无Reward，不凭空要求奖励 | BLOCK |
| F / PAY-F | AO-09/10b独立单、附属累充/每日/BP逐项对iGame完整分页；子活动由真实宿主单承接，不能重复要求子单；共享子活动的每个宿主、同AO每期和目标服都要覆盖 | BLOCK |

B按leader 12:45裁定直接分级，**没有strict开关**；对应累充为空白名单时，全局900也可承接，但仍须证明对应主玩法，不能拿无关全局活动充数。A/B支持显式豁免，必须确切AO、类别、理由和证据；A另列确切Pack。D仅支持已批准的精确回收例外：AO、道具、Reward、批准单价、理由、证据、用户原话及出处缺一无效。禁通配符，Reward内容变更也必须重新核准；JSON保留rule_pass=false和批准记录，不伪装成符合通则。C/E/F没有此豁免。示例与命令见commands.md。

表关系复用全链路扫描的已验证口径：ChainPack、ActivityBoundPacks、BP、拜访、许愿池、每日礼包、大富翁/挖孔成就与存钱罐；特别包含`ActvBpFund.ServerRewardGroup → ActvBpFundServerReward.UnlockPack`（820029不能只扫两张BP直购包）。FK按CSV逻辑表头取列，不按物理行/列号，也不按Pack名字或全表数字撞号圈包。

精确窗口和服范围可传`--schedule-json`（activities数组，ao/start/end/servers）；缺少绝对排期时，A保守保留未知窗包并WARN，F只可证明该AO存在未过期有效单、另WARN“本期窗口未核”，**不得把它说成排期全验通过**。上期对比传`--prev-group`；没给则明示未核。库存可传`--balances-json`（as_of/source/balances），否则总敞口必须显示“未核”。

iGame默认prod，只GET `/ark/activity/list` 并读全total页；认证失败/缺页/重复页/total变化报数据未核BLOCK，不把最近300条当全集。`--igame-snapshot`可复用完整只读快照；`--as-of`仅按createdAt截断留存记录，不能还原删单和历史状态。工具改造自查不执行提单/GM/导表/Unity/改配置。

自查：`scripts/test_payment_links.py`覆盖关键正反例；`scripts/regress_payment_links.py`在六起事故的固定历史ref回放，结果必须命中对应检查的BLOCK，不能用无关报错/别的BLOCK充数。当前tip另跑一次，命令与JSON/Markdown报告一起保留。

### ② 语义查 —— 派独立 agent，不自己查自己

```
Agent(subagent_type="task-checker")
  type = festival-review
  groups / ref / r1_report（第 ① 步的 --out 产物）/ prev_kw / prev_ids / ticket_list
```
清单＝`C:\ADHD_agent\.claude\quality-gate\festival-review-checklist.md`（单一来源，只读 agent 照它执行）。
它**不重跑机检**，只做两件事：查机器判不了的语义层（奖励组是不是借来的 / BP 至尊轨 / 兑换三元组），
以及**核对第 ① 步报告里每条 🔴 是否都有「已修」或「已确认接受 + 理由」** —— 有一条悬着就 fail。

拿到 `CHECK_DONE` 后：`blocking_failures` 非空 ⇒ 不许说"检查完了"，列给用户问『修 / 跳过』。

### ③ 真机 —— 出一份实例化走查清单，不是再给一张通用表

**真机环境一律用「线上老包 + 新 DLC」，不用新出的整包**（2026-12-17 用户定）。新整包会把 `Resources/`、`StreamingAssets/`、AOT 改动一起编进去，测出来全绿，但线上玩家拿到的是老包 + DLC。圣夜纪念册就是这么漏的：新包验收全过，提审时老包 + DLC 全界面白框（MR !7632）。老包取线上在用的版本号；只有确实要出整包的改动，才另外补一轮新包验证。

**能静态判的一律不进真机**（入口字段 / 价格档位 / 图标注册 / 文案 key / MailID 兜底 已落进 `precheck.py`）。

剩下的照 **`bug-fix` skill 阶段 7 的范式**（`C:\x3-project\.claude\skills\bug-fix\SKILL.md`）产出：
**每个活动一块，P0/P1/P2 分级，每条写清「前置 + 步骤 + 预期」，附数据准备和验收勾选项。**
判据＝**拿到的人不读代码、不问人就能做完**。

先筛哪些活动要出：新玩法 → P0+P1 全出；换皮 → 只出 P0 + 该玩法专属 🔴；只调数值 → 不出。
模板与数据准备见 checklist 的 3.2~3.5。环境走 `test-env-prepare-x3`，端到端验证走 `x3-feature-test`。

### ④ 提单核对与兜底

提单口径（哪些必须单独提、哪些提了会双开）、服列表、结算与补发兜底。见 checklist 的第 ④ 步。

## 新增机检 BG-01 / SKIN-01 / TITLE-01~04（2026-11-16 黑五实证）

这一批问题是用户在实机上看出来的，原有审查没报出来。现已加进 `precheck.py`，**跑的时候必须传 `--client C:\x3-project`**：图片走 LFS，只有工作区里才能读到尺寸和文件，不传这几项会跳过并报 WARN。

| 机检 | 查什么 | 本期漏网 |
|---|---|---|
| BG-01 | 本期 `ActvImg` 跟同类界面（ActvType+UIOverride+FullBg）往期用的图，尺寸、比例是否一致 | 100657 挚礼、101049/101051 限时抢购：540×500 小横幅被拉满整屏，糊；103794 / 106031：待核会不会被裁 |
| SKIN-01 | 能拿到的皮肤，`DK_Video` 和 `DK_Spine` 是否都空 | 103603 哈妮黑金、104004 秋林宁芙：预览只有静态图，像卡住 |
| TITLE-01~04 | 铭牌四件套：Category 只能是 1 或 2；`DK_np_<ID>` 三张图齐；`NameplateDeco` 已登记；道具文案不写「头衔」 | 330 黑金鉴藏家、133~135 深渊冠：Category=0，穿不上；50 个铭牌道具文案写成「头衔」 |
| ATLAS-01 | 受管图集分页族：源图集加各页的 packables，要等于 scope 文件夹里的全部 Sprite，不能多、不能少、不能重复 | NP_133~135/330 的 12 张图只进了主图集的渲染数据，没进 _P2 分页，出包会挂（!5644 修） |

**为什么之前没抓到**（判据和清单条目见 `references/checklist.md` §2.3 新增的三条）：
1. **只查关联性，不查「能不能用」**。DK 注册、文件存在、引用不断，这几项全绿。可 540×500 的图放进整屏界面，图本身是好的、引用也通，只是会糊。机检原来只看「有没有」，不看「对不对」。
2. **「临时屏蔽」没有回收机制**。11-05 `!5131` 把 133~135、11-06 `7e5f42c0f36` 把 330 的 Category 从 2 改成 0，理由是缺铭牌图，「资源齐备后再恢复」。之后没登记恢复截止日，也没有机检盯着，合进了 dev 和 master 就这么上线了。清单里那条外显屏蔽规则本身还把 `Category 2→0` 当成了「客户端隐藏」的例子，没写「上线前必须恢复」。
3. **「占位待美术」只写在审查报告里**。11-11 审查已经标出 100657 用的是 bf_bg_14 占位，但这条没进任何跟踪清单，美术没排，上线前也没人回头看。
4. **决策记录里「先留空」的项没人兜底**。10-31 黑金皮肤决策写了「DKVideo 留空，防止串入原皮视频」，当时只是临时处理，之后没排补出。
5. **文案错误一直被复制**。第一套铭牌（深潮冠）起，道具名就写成「（头衔）」，后面每期都照克隆源抄。i18n 检查只查 key 在不在，不查用词。

## 输出

一份 `封包前机检_<节日>_<日期>.md`（第 ① 步产物）+ ②③④ 的结论，合成一份检查报告：

```
| 步 | 项 | 结论 | 证据 | 处置 |
|---|---|---|---|---|
| 1 | PACK-07 礼包名 i18n | 🔴 缺 15 个 key | 报告第 68 行 | 已建 X3NEW-xxxx |
```

**未过项一律落 Jira 单**，别只在对话里说（建单规格见 memory `reference_jira`：
BUG 必填 5 字段，`customfield_12901 归属功能` 只能选带 `labels=测试` 的子任务）。

## 配某类活动之前，先翻它的 BUG 库

```bash
python scripts\bug_library.py --type 转盘 --since 2026-06-01
```
`references/bug_library_by_type.md` 分两层：
**§1 通用规律 17 条**（每类活动都要查，如「关单≠修复」「限购跨期不重置」「复用 RewardID 导致展示有实发无」）
+ **§2 类型专属**（每个玩法自己的历史坑 + 复查项）。
分层判据＝**换一个玩法还会不会犯**。修完新 BUG 当场按 §3 回写，否则下次照犯。

## 参考

- `references/checklist.md` —— 四步完整清单（**主产物**）
- `references/bug_library_by_type.md` —— **按玩法类型的 BUG 知识库**（通用 / 专属两层，含解决逻辑）
- `references/_bug_index.md` —— 单号索引，`bug_library.py --refresh` 重拉
- `references/bug_history.md` —— 总盘统计：958 条活动域缺陷的复发形态分布
- `references/commands.md` —— 机检命令册（已对 argparse）
- 换皮开工正查：`C:\ADHD_agent\.cursor\x3-config-library\must-check.md`
- 上线后追踪：节日日报的 🐞BUG汇总页签（`C:\ADHD_agent\skills\x3-festival-monitor\_anniv_bug_digest.py`），
  封包前用本 skill，上线后用那个页签接力。
