---
name: x3-branch-strategy
description: X3 配置改动直接在当前活跃分支上做，不要每个改动新建专属分支
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 22c25965-252c-40fd-9575-d6ee02470233
  modified: 2026-09-23
---

## 规则

X3 gdconfig 仓库的所有配置改动（不论节日优化、累充改造、活动调整等），都**直接 commit + push 到当前活跃开发分支**（通常是 `dev-summer-love-song` 或类似的当期分支）。

**不要**自作主张为某项功能或改动新建专属分支（如 `dev_nile_optimization_v1`）。

**Why:** 2026-05-25 尼罗优化时我建了 `dev_nile_optimization_v1` 想隔离改动，用户反应"这是啥分支啊...你建的吗"，让我"重传一遍到夏日分支"。X3 团队习惯所有改动汇在当期活跃分支上批量导表 + 回归，新建小分支反而增加 jolt 触发次数、MR 管理成本，且让回归曲线不连续。

**How to apply:**
- 改 X3 配置前先 `git branch --show-current` 确认在哪
- 如果当前在 `master` 或非活跃分支，问用户该切哪个，不要默认新建
- 如果当前已经在活跃分支（如 `dev-summer-love-song`），直接改 + commit + push 在该分支上
- 只在用户明确要求"新建分支"时才新建

## ✅ 大功能开发分支命名走 `dev_xxx` 不走 `feature/*`（2026-08-04 挖孔案用户指示）
挖孔搬运案用户明确要求把 `feature/dig-keys`/`feature/digkeys` 换成从 dev_festival 拉出的新分支，命名 `dev_digkeys`（对齐团队 `dev_zl`/`dev_timecycle`/`dev_541_Siren` 惯例）。以后 X3 新功能长线分支默认 `dev_<功能名>`，feature/* 前缀别再用。

## ✅ festival 分支(dev_festival)不走 MR，直接 push / merge（2026-06-30 用户确认）
> ⚠️ 本节已作废（2026-09-23 清理）：旧说法「dev_festival 不走 MR，直接 push/merge（配置+代码都一样）」→ 现行：仅**客户端仓** df 直推成立；**配置仓（含 dev_festival）一律走 MR**（dev/qa/master 只能到 can_be_merged），流程见 skill x3-config-mr；依据=本文 09-10 段（`cc1ebdaa`）+ skill x3-config-merge references/doc-conflicts.md #10、skill x3-dk-register references/conflicts.md #11

## ⚠️ dev 与 dev_festival 严重分叉（2026-06-18 实测，切分支前必看）
两个 X3 仓的 `dev` 和 `dev_festival` **不是"dev+节日"的关系，是两条大幅分叉的线**：
- x3-project：`dev_festival` 相对 `origin/dev` = **领先163 / 落后907 提交、4106 文件差异**。切到 dev 基底 = 巨量 checkout + 拉 LFS，且会把节日已提交代码在工作树里还原成 dev 版。
- gdconfig 同理分叉（但储蓄罐相关表 Pack500031/PiggyBank行46/Item7002 两条线上内容恰好一致，ID 空号也一致——属巧合，**别假设两条线配置相同**，切分支后必重核 ID/文件）。
- 所以"切到 dev"≠"切到当期节日线"。节日批次活动默认该待在 dev_festival；用户说"dev"时**确认是字面 dev 还是泛指当期线**。
- 本案(异国美酒每日双档)：用户**明确要 dev 基底单独分支**(`X3NEW-wine-piggy-daily-dual`)，已照做并在 dev 上重核 ID/客户端文件通过（与 dev_festival 一致）。

## ⚠️ 改文件的脚本"试跑"必须确认路径真被改到临时目录（2026-06-18 踩坑）
拿 sed 改脚本里硬编码的 `TSV_DIR` 想跑临时副本时，**Windows 路径反斜杠在 sed 里转义易失败→替换没生效→脚本实际跑在真仓库上**（本案 apply 脚本就这样把 3 张 tsv 误改进真 gdconfig）。教训：跑会写文件的脚本前，先 `echo`/`grep` 确认替换后的路径**真的指向临时目录**再执行；或脚本直接支持 `--dir` 入参，别靠 sed 改源码。

## ☠ qa 分支会落后 dev_festival 整整一轮 —— 「QA 测的不是上线版」（2026-09-01 弹珠案实证）

X3 gdconfig 三条线：`dev`（主干）/ `dev_festival`（当期节日）/ `qa`（QA 环境跑的）。
**改动合进 dev_festival ≠ 合进 qa**，两边要分别开 MR（`MR!499→dev_festival` + `MR!500→qa` 是常见成对写法）。

2026-09-01 实测 `origin/qa` vs `origin/dev_festival`（周年弹弹乐）：
| 项 | qa（QA 在测） | dev_festival（真上线版） |
|---|---|---|
| 福利关券产出 `ActvMarbleReward 85013` | 50/70/100/200/100/70/50 | **5/7/10/20/10/7/5**（÷10） |
| `ActvMarble.CaveTargets` | `3,3,3,3,3,3,3` | **`39,45,6,6,15,36,40`**（3 次命中 → 68~75 颗） |
| 弹珠高级店 1662 | 6 档 6,000 券 | **8 档 16,000 券 + 不限量承接** |
| 大富翁集市 1348 | 还在卖 81111 主城皮 @50,000 代币 | 已删（主城皮归寻宝） |

⇒ QA 报「弹珠太甜 / 券花不完」这类体感问题，**先查 qa 有没有跟上 dev_festival**，别急着改数值。
**How to apply:** 节日期做任何「现状诊断」前，先 `git diff --stat origin/dev_festival origin/qa -- tsv/` 看两边差多少；
给 QA 提测前确认对应改动的 qa MR 也合了。

### ⚠️ 修正（2026-09-02 实测）：qa 不是「落后一整轮」，是**双向分叉**

上一段说 qa 落后 dev_festival，说法不准。当天实测：
- `dev_festival` 领先 `qa` **97 个提交**
- **`qa` 也领先 `dev_festival` 190 个提交**
- 52 个 tsv 有差异（Text__Text 差 547 行、Reward 差 1026 行…）

⇒ **「把 dev_festival 合进 qa」不是单向同步，是一次真合并**，会带进 qa 一堆它没有的东西，
也会被 qa 自己那 190 个提交反噬。节日冲刺期**不要整支合**。

**给 qa 同步单个改动的正确姿势 = cherry-pick 单条 + 独立 MR**：
```bash
# 1. 先确认 qa 上目标行的值与 dev_festival 改动前一致（不一致就别 cherry-pick，改意图重配）
git show origin/qa:tsv/<表>.tsv | awk -F'\t' 'NR>6 && $1=="<行ID>"{print}'
# 2. 从 qa 开分支，cherry-pick dev_festival 那个提交
git checkout -b feature/xxx-qa-<日期> origin/qa && git cherry-pick <sha>
# 3. ★在 qa 基线上重跑本地导表（不能拿 dev_festival 上跑过的结果当数）
cd Tools/table_exporter && python ExportTable.py
# 4. push + 开一份 target=qa 的 MR，标题注明「qa 同步，仅此一条改动」
```
☠ 第 3 步不能省：同一个改动在两条基线上的导表校验结果可能不同（依赖别的表的状态）。
> ⚠️ 2026-09-23 已修正：上面「cherry-pick 单条」对 **tsv 表不再适用**——tsv3way 驱动会静默吃行还报成功；tsv 同步一律 `x3_row_sync_branch.py` 逐字节搬行 + numstat 对账（行 ID 分叉则按业务键在目标基线重做）；裁定依据=同文件更晚的 09-07/09-09/09-10 三节；详见 skill `x3-config-mr` SKILL.md「☠ 坑」

## ☠☠ `git stash pop` 在 tsv 仓里也会静默吞行（2026-09-15 dev_festival→dev 合并实探）

**踩到的**：gdconfig 工作区有 3 个在途改动，为了 `pull --ff-only` 先 `git stash push -u` → pull（远端 Text 表动了 5402 行）→ `git stash pop`。
**pop 报成功、不报冲突、正常 Dropped stash**，但 `Text__Text.tsv` 里新增的 `LC_ACTV_flash_sale_live` 那行**没了**
（文件回到“无改动”状态 = 完全等于远端版）。另两个表改动完好——**只吞了跟远端同时改动的那张表**。

**根因**：`stash pop` 内部走三路合并 → 命中 `.gitattributes` 的 **tsv3way merge driver** →
跟已知的「tsv 禁 cherry-pick」是**同一个坑的另一个入口**：驱动吃行且报成功。

⚠️ **这推翻了 memory 多处把 `stash -u → pull --rebase → push → stash pop` 当标准做法的写法**
（[[feedback_decisive_on_reversible_ops]]、[[project_x3_deepsea_festival]] 多条）——
那些场景是 **client 仓的 .meta/.bytes churn**（生成物，丢了可重生），**在 gdconfig 的 tsv 上不成立**。
> ⚠️ 2026-09-23 已修正：官方 `x3_skill_merge.md` 一节把 `git stash -u`/`pop` 列为 checkout 被挡时的标准处置，本坑不推翻官方、只加对账：**默认在 sparse worktree 里操作，主仓不 stash**；非 stash 不可时 pop 后逐表 grep 自己的行 + numstat 对账；裁定依据=官方 `C:\x3-project\gdconfig\scripts\x3_skill_merge.md` 一节；详见 skill `x3-config-merge` references/doc-conflicts.md #1

**正确做法**：
- tsv 在途改动宁可**先 commit 再 pull**（哪怕是临时提交），别走 stash；
- 非走不可：**pop 完必逐表 grep 自己那几行还在不在**，别信 "pop 成功"；
- 真吞了也能救：**stash 被 Dropped 后 commit 对象还在**，用输出里那个 sha（`Dropped refs/stash@{0} (<sha>)`）捐：
  ```bash
  python KB/方法论/tools/x3_row_sync_branch.py     --src-repo <仓> --base <stash_sha>^1 --head <stash_sha>     --dst-repo <仓> --files tsv/i18n/Text__Text.tsv --dry-run
  ```
  它按行 id 逐字节搬回当前（最新）文件，**不会拿旧版本覆盖远端改动**；末尾自带逐字节校验。
  ☠ 别用 `git checkout <stash_sha> -- <文件>` 捐——那是 pull **之前**的全文，会把远端改动全冲掉。

## ☠ 「同步单条改动到 qa」不一定 cherry-pick 得动 —— 表内**行 ID 也会分叉**（2026-09-07 弹珠案实证）

已知 qa 与 dev_festival 是**双向分叉**（本次 dev_festival 领先 112 个提交），所以传播单条改动走 cherry-pick。
但这次 cherry-pick 直接 **`UU` 冲突**，根因不是提交分叉，而是**同一批配置在两支上的行 ID 不同**：

| 表 | qa | dev_festival |
|---|---|---|
| `Reward__Reward.tsv` 弹弹乐榜奖 2075~2082 | 行 ID `41001400~41001429` | 行 ID `41000612~41000658` |
| `Path_Item.asset`（客户端 DK） | **981** 条 | **968** 条 |

内容一样、ID 不一样 ⇒ 我的改动是「删 ID 41000616 那行 / 改 41000613 的数量」，
这些 ID 在 qa 压根不存在，`tsv3way` driver 也调和不了（它按 ID 对齐 cell）。

**判据（cherry-pick 前先看）**：
```bash
# 两支上同一组配置的行 ID 是否一致
git show origin/qa:tsv/Reward__Reward.tsv          | awk -F'\t' '$2=="<组>"{print $1}' | head -3
git show origin/dev_festival:tsv/Reward__Reward.tsv | awk -F'\t' '$2=="<组>"{print $1}' | head -3
```
不一致 ⇒ **别 cherry-pick，改成在 qa 基线重做**，脚本按「**业务键**」定位而不是按行 ID：
Reward 用 `组(RewardID) + ItemID`；ActvMarbleReward 用 `Group + Index`；客户端 DK 用「锚 DK 名」。
提交 message 里要写明「不是 cherry-pick，是 qa 基线重做，对应 dev_festival 的哪几笔」，
否则以后有人拿 `git cherry` 对不上会以为漏传。

**顺带两条**：
- 客户端资源类改动往 qa 传时，**png 和 `.meta` 一定原样搬、guid 保持与另一支相同**，
  别让工具在 qa 侧另生成一个 guid —— 否则两支以后合并时同一张图两个 guid，引用它的 prefab 会断链。
- 配置与客户端 DK 是**一对必须同批合的 MR**：只合配置，`Item.DK` 指向 qa 客户端不存在的 DK ⇒ 图标空白、
  且这条链路**导表和肉眼都不报错**（见 [[workflow_x3_dk_registration]]）。两个 MR 描述里互相点名。

- ☠ **Reward 表「整组迁 fresh 块」的提交禁止 cherry-pick 到另一分支**（2026-09-07 周年成就礼包实撞）：`tsv3way` 合并驱动按 seq 主键合，迁组提交=「删老 seq 36 行 + 新 seq 45 行」，cherry-pick 到 qa 后只落了新 seq 里"内容全新"的 9 行、老行一行没删 ⇒ 同 RewardID 内 seq 不连续，导表 `rewardID:X ID不连续` 必炸（cherry-pick 本身报成功、diff 只有 +9 是唯一红旗）。**正解＝到目标分支 worktree 重跑同一套 `reward_group_migrate.py --start-seq <四分支都空的号>`**，然后逐行断言两侧目标组一致。判据：迁组类提交 cherry-pick 后 `git show --stat` 的 +/- 行数与源提交不一致就别信。

## ★ 同一张表的后续改动，**叠进已开的 MR，别另开第二个**（2026-09-07 实证）

qa MR 已开、还没合，这时又有一批改动动**同一张 tsv** ⇒ 另开第二个 MR 会两个一起改
`ActvMarble.tsv`，先合的那个会让后合的冲突。正确姿势：
1. 把新提交 cherry-pick 到**那条已开 MR 的分支**（本次 `qa_marble_20260907`，三笔零冲突）
2. 在 qa 基线重跑 `ExportTable.py`（exit 0）
3. push 同名分支（MR 自动带上新提交）
4. **PUT 改 MR 描述**，把新增那批也写进去（否则评审只看到老描述、不知道多了什么）
   —— API 姿势见 [[workflow_x3_protected_branch_mr]]（payload 走 UTF8 bytes）

## ☠ dev_festival 是热分支，push 被 non-ff 挤掉是常态
> ⚠️ 本节处置已作废（2026-09-23 清理）：旧说法「non-ff 被挤 → `git fetch` + `git rebase origin/dev_festival` 重推，tsv3way 驱动下 rebase 通常零冲突（`ActvMarble.tsv` 例）」→ 现行：禁 rebase/线性怼（tsv 过驱动会吃行、且绕过合并审计），重新 fetch + `git merge --no-ff origin/<target>`；整支合并走 skill x3-config-merge（§⑮），推分支/开 MR 走 skill x3-config-mr；「df 是热分支、被挤是常态」仍成立；见 skill x3-config-merge references/doc-conflicts.md #4
⚠️ 判「推没推上去」只认 `git merge-base --is-ancestor HEAD origin/dev_festival`，
别看 `ls-remote` 的 sha 等不等于本地 HEAD —— 别人在你之后推了，sha 本来就不等。

### 🔴 上面「叠进已开的 MR」有个前提：**MR 还没被合**（2026-09-08 当天就踩了）

我上午写「同一张表的后续改动 cherry-pick 到已开 MR 的分支」——**漏了一个前提**。
实况：`gdconfig` MR !601 在我继续往 `qa_marble_20260907` 追加提交的**同时被别人合并了**，
合的是当时的 sha（`2c73d1c4`）⇒ 之后推的 3 笔**留在分支上、没进 qa**，
**GitLab 不给任何提示**（分支还在、MR 显示 merged、看起来一切正常）。

后果比"漏合"更糟：qa 停在一个**坏的中间态** —— 特效 DK 停在 `DK_FX_ui_icon_circle11_com`
（空壳，运行时什么都不显示），商店限购停在旧值。**功能是坏的，而且没人会发现。**

**铁律**：往已开 MR 的分支追加提交后，**必须回查两件事**：
```bash
# ① MR 还开着吗（merged 就得另开一个 MR，close/reopen 对 merged 态无效）
curl -s -H "PRIVATE-TOKEN: $env" ".../merge_requests/<iid>" | jq -r .state
# ② 目标分支真的拿到我全部提交了吗（这条最可信，不看 MR 状态）
git fetch origin <目标分支> && git log --oneline origin/<目标分支>..<我的分支>   # 应为空
```
②为空才算完。**非空 = 有提交搁在外面，立刻为剩下那几笔开新 MR。**
⇒ 追加式的做法只适合"MR 刚开、短时间内自己继续改"；只要中间隔了几小时/跨了一顿饭，
先查 state 再决定「叠」还是「另开」。

## ⚠️ cherry-pick 不是万能解（2026-09-09 限时抢购货架重构实证）

上面「同步单条改动 = cherry-pick + 独立 MR」适用于**单表少量行**的改动。
**多表行级改动（新增/删除若干整组行）不能 cherry-pick**：
- tsv3way 是 cell 级驱动，两支行号错位就串列
- 而**两边各自重跑落表脚本更糟** —— 模板行/空号段差异会产出不同行 id 或不同行内容，
  同一业务行在两支上内容不同 = **下次互合串列的种子**

**正解**：一支先落好并跑通导表，另一支用
`KB\方法论\tools\x3_row_sync_branch.py` **按行 id key 逐字节搬行**，
强制逐字节校验（「不一致 0 处」才允许提交）。
这样同一业务行两支内容完全相同，以后互合零串列。

前置得自己确认**两支在相关行同基线**（改前差异应恰好等于本次改动本身，先手动 diff 几个模板行）。
工具只保证行内容一致、不懂业务 —— 导表 exit0 + 断链/组内行 id 连续/限量/白名单仍要自己跑。

实证：26 周年限时抢购货架重构 df→qa，5 张表删 20/改 34/增 36 行，
两支提交行数完全一致（76+/54-）、逐字节校验 0 处不一致。
细节 → [[reference_x3_flashsale_config]] 坑 7 · [[reference_x3_kb_tools_catalog]]

## 2026-09-09 月影华裳同步 qa 的三条补充（双向分叉 + 禁 force push）

**① 目标分支可能已有同功能实现，别假设它是空白**
qa 上自带三笔同功能提交（`f9d932c3e7c` 属性加成 / `b02dd2430d3` 即时刷新 / `65e050d37b1` 口径对齐）。
⇒ 语义重放前先跑「**对方独有行**」审计：把双方非空行做集合差，逐行判是「被我重构掉的旧实现」还是「我漏掉的真逻辑」。
本案 13 条 qa 独有行全是旧实现，但其中 SBS 视频路径、`onAdvanceTab` 门槛必须确认新版仍在
（`unlockItemID` → `costItemID` 这类**改名**会让 grep 假报"丢了"）。

**② 远端 hook 禁 force push（`Found force push in refs/heads/...`，`--force-with-lease` 也拦）**
需要重做分支时只有两条路：
- 重做 MR ⇒ **新分支 + 新 MR + 关旧 MR 留说明**（本案 !2115 → !2117）
- 只是解冲突 ⇒ **合上游进来做 merge commit**（本案 !2085：合 qa + Display_Activity 按并集解，一笔推上去就 `can_be_merged`）

**③ commit message hook 只认 `X3-<单号>` 或 `X3NEW-`**
`X3FIX-` 会被拒（`不符合格式规范错误`）。没有单号就用 `X3NEW-`，别自造前缀。

**④ DisplayKey 资产（`Display_*` / `Path_*`）跨分支冲突一律「并集」，禁选边**
双方都往表尾追加 key ⇒ 必冲突。解法：以目标分支那份为底 + 追加我方独有块，
**改完必须反向核查「目标分支侧零丢失」**（本案两次都是 1675/1673 块为底 + 我方 2~4 块）。
顺带剔掉「我方分支有、但目标分支没有对应资源文件」的 DK，否则在目标分支上留悬空 guid
（本案剔了 `video_siren_purple_tiamat_pirate_4`、`img_Activity_anniv_fund_bg_marble/treasure` 三个）。

## ☠☠ i18n `Text__Text.tsv` 的**纯新增行**永远别 cherry-pick —— 合并驱动会把新增行全吃掉（2026-09-10 LC key 同步实证）

上面几条说的都是「多表 / 迁组 / 行 ID 分叉才别 cherry-pick」。这次的坑更狠：
**单表、纯追加、零删除、零冲突** —— 依然被吃光。

把 qa 的 `ef832119`（`Text__Text.tsv` **+45 -0** 纯追加 43 个 `LC_*` key）
cherry-pick 到刚从 `origin/dev_festival` 新拉的分支上：

```
[tsv_merge_pro] tsv/i18n/Text__Text.tsv: i18n key 集合并全量 0 个自动填充 (共 84451 key)
Auto-merging tsv/i18n/Text__Text.tsv
 1 file changed, 1 insertion(+), 1 deletion(-)     ← 应该是 45 insertions
```

**cherry-pick 报成功、零冲突、零 `UU`**，但结果：
- 43 个 LC key **一个都没进**（逐个 grep 目标文件，缺失 43/43）
- 反而混进一条**跟本次改动毫无关系**的 `TXT_ActvDigKeys_BtnStartScanCost` 引号转义改动

根因：`merge.tsv3way.driver`（`scripts/tsv_merge_pro.py`）对 i18n 表走的是
**「key 集合并」**语义，不是行级 patch —— 它拿两侧的 key 全集去对齐，
源提交里「新增了哪些 key」这个意图在它眼里等价于「目标侧本来就没有这些 key」，
于是一个都不填。那句 `i18n key 集合并全量 0 个自动填充` 就是它在告诉你它啥也没干。

**判据（一眼识破）**：cherry-pick 后 `git diff --numstat` 跟源提交对不上就别信。
本次源提交 `45 0`、cherry-pick 结果 `1 1` —— 差这么远还报成功，就是被驱动吃了。
（同一红旗在 2026-09-07 Reward 迁组案也出现过：源 `-36 +45`、结果只 `+9`。
**规律：凡 tsv 表的 cherry-pick，落地后必须 numstat 对账，不对账就等于没验。**）

**正解**：`KB\方法论\tools\x3_row_sync_branch.py` 逐字节搬行，它自带强制校验：

```bash
python C:\ADHD_agent\KB\方法论\tools\x3_row_sync_branch.py \
  --src-repo <qa worktree> --base <fix提交>^1 --head <fix提交> \
  --dst-repo <df worktree> --files tsv/i18n/Text__Text.tsv --dry-run
# 输出 “删0 改0 新增43 / 逐字节校验 不一致 0 处 [OK]” 才落盘
```

本次结果：`numstat = 43 0` 纯追加、43 行列数全 27（与表内主流一致）、43 个 key 表内唯一、
`ExportTable.py` exit0 零 Exception。→ MR !712 到 `dev_festival`。

**顺带两条**：
- **配置仓 `dev_festival` 实际走 MR**，不是直推（今天 `cc1ebdaa` = "Merge branch 'fix/...' into 'dev_festival'"，
  单引号格式 = GitLab MR 合出来的）。上面 2026-06-30 那条「df 直接 push 不走 MR」对**客户端仓**成立，
  配置仓别照搬。
- **`Text__Text.tsv` 存在 27 列 / 28 列两种行**（df 上 27 列 40874 行、28 列 1922 行，多的那列是行尾空列，
  无内容差异）。所以拿旧修复分支去 merge，会顺带把一批行的尾部空列削掉 —— diff 上显示成
  「94 行被改」，纯噪音。**别用旧分支 merge，从最新目标分支新拉一支只搬你要的行。**

## 搬运案：dev 上的数据可能是「搬运原始态」，不能拿来算数值（2026-09-18 挖孔打捞币）

`C:\x3\gdconfig` 主工作树默认停在 **dev**，但**搬运/换皮类功能的真源在节日分支**（`dev_festival`）。
两边同一批配置行可能**内容完全不同**，而且**不报任何错**：

- 挖孔 12 关奖励组：dev = 核心电量 x1~x6（搬运占位原始态）；dev_festival = 打捞币 x80~x2080 + 信物/技能书/驯养经验
- 全表对比：**119 个奖励组无一相同**
- 连道具名都不同：`8501002` 在 dev 还叫「核心电量」（旧名），dev_festival 已换皮成「打捞币」

**判据**：动手前先把当前分支和 `origin/<节日分支>` 的目标表逐行 diff
（`git show HEAD:tsv/X` vs `git show origin/dev_festival:tsv/X`，按 RewardID/主键分组比内容），
**不是**看 `git log` 有没有相关提交 —— 搬运原始态本来就有提交，看起来很正常。

**代价**：拿 dev 的数据算出来的任何 ROI / 投放结论都是错的，而且数字自洽、看不出错。
这次是先在 dev 上跑完引用扫描和逐关 dump，才发现和分析快照对不上，白跑一轮。

**顺带**：改动落地一律另建 worktree 到节日分支
（`git worktree add <dir> -b <feature> origin/dev_festival`），不在主工作树切分支，
避免和别人在途的 dev 改动互撞。参见 [[workflow_x3_multiagent_worktree]]。
