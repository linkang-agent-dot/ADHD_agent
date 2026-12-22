---
name: workflow-x3-config-merge-truth
description: X3 配置仓合并的「为什么 / 案例 / 坑的来龙去脉」——§⑮发版铁律由来（装备排序事故）、driver 静默丢数据的 10 种形态（缝合怪/串列第三值/cell 污染/静默清列/stash pop 吃行/旧基线 i18n 快照/换号后引用合回/组内少行/组内 DisplayOrder 重复/旧同名分支回退）、审计假阳性家族、冲突裁决案例（102240 撞车/Reward 按组重建/让号引用链/累充白名单/分锅四类）、GitLab 状态误报与 MR 修法、git 环境坑；流程步骤见 skill x3-config-merge
metadata:
  node_type: memory
  type: workflow
  modified: 2026-09-23
  merged_from: [workflow_x3_config_merge_truth, workflow_x3_config_merge_truth]
---

# X3 配置合并：为什么这么做 + 真实案例（2026-09-23 两份合并重写）

> **流程入口 = skill `x3-config-merge`**（三道门 / 六步 / L1~L4 审计命令与绿灯 / ☠坑清单）；推分支、开 MR、搬行交 `x3-config-mr`。官方正文 `C:\x3-project\gdconfig\scripts\x3_skill_merge.md` + `x3_skill_conflict.md`（有冲突从 §0 整份读）。
> 本文只存 skill 没写的：每条规矩**为什么立**、**哪次出的事**、**怎么判真假**。
> ⚠️ 路径说明：2026-09-18 前的案例是老仓布局（`tsv/X.tsv`、`Tools/table_exporter`、cwd=`C:\x3\gdconfig`），现在一律是 `C:\x3-project` 下 `gdconfig/tsv/X.tsv`；老仓禁读禁写（[[reference_x3_gdconfig_truth]]）。KB 工具 09-23 起默认认 x3-project 布局。

---

## 一、§⑮ 发版铁律的由来：线性操作绕过 driver = 静默回退主线修复

**铁律**（skill 门③）：festival→dev/qa/master 只走 `git merge --no-ff`，产出 2-parent 合并提交；禁 fast-forward / force-push / cherry-pick / rebase / squash 把节日线性历史怼进 dev。

**事故（2026-06-24~06-30，装备排序 7030001/7030003）**：RewardID 7030001/7030003（黄金国度/深渊秘宝 IV 阶火炮）三件套正确顺序「装备→钻→VIP」。
| commit | col0(seq) | 7030001 首行 | 状态 |
|---|---|---|---|
| `af6441b`（06-24 chenxiaoran） | 25428-25430 | 160218 装备 | ✓ 1287→dev 正确合并态 |
| `608fe72`（06-25 linkang） | 25198-25200 | 2022 VIP | ✗ dev_festival 旧 col0 覆盖 dev 主线 |
| `290d6b7`（06-29 linkang） | 25198-25200 | 2022 VIP | ✗ 声称「刷注真名·纯可读性不改道具」实则动了行序 |
| origin/dev 当时 | 25198-25200 | 2022 VIP | ✗ 沿用错版（线上） |
- 根因：`608fe72`→`938cdb6` 之间 8 个 commit 全是**单 parent 线性提交**。festival 的 merge-base 早于 `af6441b`，线性操作携带 festival 对每行的旧值，把分支点之后的修复静默覆盖。☠ **seq 从 25428 退回 25198 = 拿的是旧分支版本而非真合并的铁证**（真 merge 只保留新值）。深海累充 8 断点 + 9 劈断也是同一操作。
- 为什么所有审计都拦不住：不走 merge ⇒ 没冲突、没跑 driver、没跑双向丢行审计。
- **双重根因**：①脚本层——那台 clone 没装 tsv3way driver（`git config --get merge.tsv3way.driver` 空），git 退化 line-merge，同 RewardID 不同 col0 排序不报冲突（装了会报 col0 漂移 25428 vs 25198）；②人工层——用了「保留 festival 侧行序」批量策略（commit 标题「保留行序」、正文「festival 改过/dev 未改的奖励组：全保留 festival」）= 等价 `checkout --ours`。☠ **惯犯**：更早的 `59d43bf` line-merge 事故同一台 clone、同一模式「保留 festival/S6 侧」。⇒ 根治=装 driver（装法见 skill 门①，别直接跑 install_hooks.py）+ 禁批量选边。
- 发版前 4 道门：①只走真 merge ②推前验 `git log --first-parent origin/dev --oneline | head` 有一个 `Merge ... dev_festival`，一串单 parent 提交=红灯回退重做 ③对 origin/dev 现态跑双向丢行 + 回退审计，基准=分支点：`dev_lost=(origin/dev 行 − merge-base 行) − 结果行` 必须 0 ④☠ **别信 commit message 的「纯可读性/纯注释/不改道具」**（`290d6b7` 就这么写），diff 验同 RewardID 的 ItemType 序列一致才算。
- 排序回退专扫（按 RewardID 取 ItemID 序列，与黄金态 `11cdf54` 比「同多重集不同序」）当时扫出 14 组：7030001/3 + 825275~825288。⚠️ **07-29 订正：行序差异先看 `DisplayOrder` 列**——玩家可见顺序看它（`pre_push_check.check_reward_display_order` 复刻 `reward_def.py:68-75`）；`6cc5d223` 那次扫出 30954/4037310/4037313 三组，DisplayOrder 三方一致 = 纯排版假阳性。只有 DisplayOrder 也被改回旧值才是真回退。非 Reward 表值回退用「谁都不等/退回旧 parent」检测（ActvExercise 801-812 是 changxiaoyun「新列移至表尾」假阳性）。
- 修复法：找装了 driver 的 clone 重新 3-way merge；或直接把 7030001/7030003 改回（160218 装备行提到组首）。

**同源的更早案例（05-26 dev-summer-love-song → dev，MR !218，合并提交 `0b8e6cd`，三方 = `0b8e6cd^1`/`^2`/HEAD）**：`ActvScoreTask 1701.Score` 50000 被覆盖（linkang 手修 `3eb61b0`）、`1802.Score` 10000→3000 漏修（`c9dbed3` 补）；`ActvScoreMulti R21-R26` 是 xlsx 公式缓存丢失被误诊（`10ae652`，xlsx 时代专属，已作废）。修补规范：每处单独 commit，message=`fix: <字段> 合并冲突错误覆盖修复，<合并 commit hash>`。

**「提交是祖先」≠「值没被覆盖」**（08-26 周年庆发版）：`git merge-base --is-ancestor <我的commit> origin/dev` 只证明提交在历史里。推被拒发现别人已走 MR 合过去时，切 `origin/dev` 内容用业务工具重算关键数（本案 `x3_item_drop_map.py` 三张卡 24/25/25、`MemorialCardLevel` Lv6 `20/6000/24000`、`ActvExchange` 七行限购）逐项比源分支。推被拒第一反应=「是不是已经合过去了」，不是 force。

**并发同向合并**（06-30）：push dev 被拒（当天 zhangli 还并发推过 `005bdbe` 英雄手册迁移），发现 zhangli `e8812f8 Merge dev_festival into dev` 先推了。判定 `merge-base --is-ancestor <我的关键修复> origin/dev` + `git diff origin/dev dev_festival -- <tsv>` 空 ⇒ 我的合并冗余，别强推别再合，对齐收工。festival 已是 dev 超集时正向合并应零冲突，验收仍跑：`git diff dev_festival -- <tsv>` 应空；本地领先的 commit 先验内容是否已在 df（`2479949` 深海居所 106103 i18n 已在 df 同行，弃之无损）。06-22 同理：先反向 origin/dev→df（`a6b04e6`）后 festival 已是 dev 超集，只缺 dev 最新 3 个新手累充 commit（ActvOnline 101108 + TimeCycle 1108）。

---

## 二、driver 静默丢数据的形态（每条：机制 → 案例 → 判据）

1. ☠ **缝合怪组**（09-08 !573 二次冲突）：对侧整组重写+重编号（成就礼包组 1028045：16103324-326 → 41001500-503，罗盘 x3→x4 加异国美酒），driver **不报冲突**，把 qa 首尾行 + LOCAL 中间行混进同一组。按字面按行留删也会拼出缝合怪（LOCAL 头行 + REMOTE 尾行），导表报 `rewardID:15901343 ID不连续, minID:16104821 maxID:16104842`（`reward_def.py` 同组 col0 连号硬校验）。签名 = lossaudit 报「远端侧 N 个业务组没落进结果（其中 0 个整组消失）」。⇒ Reward 无条件跑 `x3_merge_reward_group_resolve.py`，按 RewardID 整组裁决。
2. ☠ **串列（第三值）**（09-08 `868bacd1` df→qa）：cell 级合并每列独立选边。df 在组头多一行 `1227 周年纪念勋章 ×0` 占位（`MinNum=0/DropType=2/DropPara=0`；台账「62311-62315 各有一行 1227 占位」，[[project_x3_anniversary_blockA]]）⇒ 整组行号下移一格 ⇒ 行 `16104526` 在 qa 是 `11015 3小时建造加速 ×25`、df 是 `82015 ×1` ⇒ 结果 `11015 ×1`。同批 `DropType/DropPara` 被串成 `2/0`（应 `1/10000`）= 权重 0 **永远发不出去**。受害 8 组 `62212-62215`/`62312-62315`（签到至尊奖励，25/20/15/11 全压成 1）。
   - 判据：valueaudit 报覆盖时，结果值 == 任一侧 = 正常选边；**两侧都没有 = 串列必修**。定位源头：去对侧找多出/少掉的那行，错值往往就是它的。本案 100 处报警里 92 处是占位行位移假阳性、8 处真串列。
   - ☠☠ **只审业务列会漏一半**：第一轮按 `(RewardID, ItemID, MinNum)` 审判「零串列」提了 MR，漏 10 行 DropType（被另一 agent 抓出）。正确：key=(组号, 道具ID)，值=除行 id/尾列外全部列，三方全列比，收敛到「恰好 18 处 = 8 数量 + 10 DropType」。
   - 🔴 **串列/被吞 key 重新合并修不了**：错值进 qa 后 merge-base 前移，下次 `base==df(25)!=qa(1)` 被当成 qa 有意改动，反向覆盖 df。⇒ 先手工改回单独提交，再做任何方向合并。同理被吃的 i18n key（本案 `TXT_Pack_Tag_130070/130071` 从 Tag 打包串消失）必须从合并前提交手工捞回（[[feedback_fix_regression_on_all_branches]]）。
3. ☠ **cell 级污染：两侧对同 col0 行换序**（06-30，被 linkang 抓到）：RewardID `59859`（深海累充 20000 档，linkang 刚 `a1cebce` 对齐）seq25496/25497，我方(=base) `罗盘券/800, 罗盘/45`，zhangli 换了序 ⇒ 结果 `25496=ItemID1057+名字深海罗盘券+count45` 三列错配。躲过 ExportTable（depend_keys 只验 ID 存在）、丢行审计（行还在）、结构校验。检测：两 parent 都有的 col0 行里找 `final≠P1≠P2≠base`。修：按意图取正确一侧整行（本次取 `a1cebce`/`87bf386` 版）。预防：同 RewardID 多行被任一侧重排过时，整组按权威侧取。附带纠正：别瞎归因人名（只看 changelog 文件名 `*_gongliang.md` 说成 gongliang，实为 zhangli，`git log --format='%an <%ae>'` 现查）；别连着用「对方故意删的」解释疑点，先 `git show <对方commit>:表 | grep <id>` 拿事实。
4. ☠ **「零冲突自动合并」也会静默清列**（06-22 TimeCycle）：driver 报「全量 80 行自动合并、零冲突」，把 festival 新增 80 行（世界杯赛程）的 col2 名称清空。06-24 `0992212` 再现：ActvOnline `101341`/`106103` col1 内部名被清（纯 festival 新增行）→ 从 MERGE_HEAD 整行恢复。07-27 变体：**尾部未命名列（无字段名无类型）的 remote 单侧改动整批不应用**（Item 列35 共 16 行），严格三方 cell 校验 `l==b 且 r!=b → wt 必须==r` 能抓（`merge_strict_cell_audit.py`）。判真假：抽 lost 行做 festival-row vs worktree-row 逐字段 diff。
5. ☠ **i18n 校对标丢失**：Text col23-26 = 法/德/西/印尼**各自**校对标（`已校对`在 idx 25/26 是两个同名列）。两侧校对不同语种时 driver 各取一边清掉另一边。07-09 `77c5ff9` 33 行；07-29（`6cc5d223`→最终 `5f6ab547`）festival 丢 48 行、dev 丢 4 行（col25 vs col26 反复横跳）→ **双向并集**，不是整行取一侧（`merge_i18n_proofread_union.py`，只在 MERGE_HEAD 存在的未提交态可跑；干净合并已自动 commit 时改为按 `HEAD/HEAD^1/HEAD^2` 逐行比校对列，`3f71fede` 两轮均 0）。08-04 列级守恒回填：只按 `names.index('已校对')` 取第一列仍差 3 个 → 必须 `[i for i,n in enumerate(names) if n=='已校对']`，共回填 39 cell 守恒（18888 ≥ max(18849,18887)）；根因是 35 行多 key 行上游标了、我方空。工具 `tsv_merge_conservation_audit.py`（`KB\方法论\活动程序开发\tools\`，`--detail <列名>`）。
6. ☠ **`git stash pop` / cherry-pick / rebase 也走 driver**：09-15 stash pop 报成功、静默吞 1 行 i18n；i18n 纯追加 45 行只进 1 行。救法：用 `Dropped refs/stash@{0} (<sha>)` 的 sha + `x3_row_sync_branch.py` 逐字节捞回；☠ 别用 `git checkout <sha> -- <文件>`（那是 pull 前全文，会冲掉远端改动）。cherry-pick 还会**重写目标分支无关行的引号**（08-03 Codex errata），单提交传播后按目标分支基线审最终 diff，别只看源提交 stat。详见 [[feedback_x3_branch_strategy]]。
7. ☠ **MR 分支自带旧基线 i18n 快照**（09-08，两条 MR 都中）：三点 diff 显示 Text 只改 7 行，但分支中途合过一次旧快照。!595(qa) 真合并**丢 277 个 key**（`TXT_ActvOnline_ActvName_106521/22/23`、`TXT_BuffTemplate_Affix*_26001-3`、`TXT_CoinPusher_Name_6512/13`…）；!615(dev_festival) 丢 0 但夹带 qa 侧 43 个 `LC_*` key + 2071 行旧文本。判据=真合一次后按逻辑行重组（只有 `TXT_/Text_/LC_/lc_` 前缀起新行）+ col0 按 `|` 拆单 key 比「真新增/真丢失/内容改动」，真丢失必须 0。确定性修法：以目标分支 Text 为底，只把本功能那几行补齐列数追加（两条 MR 改动面收敛到 +5/-0）。
8. ☠ **换号后引用被合回旧值**（09-08 周年巡游 W4 × 船只技能战令）：`868bacd1` 时 driver 把船只战令 Pack `130070/130071`→`130074/130075` 并同步改 `BattlePassScore` CID2272 col4 为 `130074|130075`（自洽）；后来 `fdb49d80` 合并把 CID2272 那行合回 `130070|130071` ⇒ 船只技能战令 A 组玩家买到「周年巡游-高级/至尊通行证-W4 海盗」（2000%/2350% vs 应有 3200%/3800%），130074/130075 成孤儿，qa+df 同错、导表不报。判据：被引用 id 的内容是不是引用方期望的东西（比名字/价格）+ 新 id 有没有人引用。工具 `x3_ref_integrity_check.py`。☠ 连带：`TXT_Pack_Tag_<旧id>` 不重新生成，停在换号前的值（130070 Tag 仍是 3200%），清 id 时一并摘。
9. ☠☠ **lossaudit 第二盲区：组还在但组内行数少了**（09-08 `c97d7b39` qa→df）：Reward 组 `15901343`/`15901348` 从 6 行砍到 1 行（周年史诗皮肤礼包只剩皮肤，钻石/VIP/信物/罗盘/弹珠全丢），审计只报「21 个业务组没落进结果（0 个整组消失）」，这两组没点名。根因二：工具 L177-188 的 `deliberate_del` 把「theirs 相对 base 也删了」判为非丢失，本案 base=6/ours=6/theirs=1/merged=1 正落进豁免。⇒ 补查组内行数守恒（任何 `merged[g] < ours[g]` 人工过）+ 两类都列出再两步定性：**决定性判据=base 有没有**（base 无+ours 有=确定丢失；base 有+theirs 删=待定）→ `git log -S'<id>' origin/<对侧> -- <表>` 看删除那笔 message（下架/移除/拆期=有意；Merge/Revert=事故）。510 张 tsv 全扫产出：确定被冲只有皮肤礼包 2 组（qa 侧 `revert-61e3e3b8` 连带退掉）；有意删除 3 处：Reward 16104770（`480f6e98` 下架头衔凭证）/ BP 组 166·167 lv16-20（`691c7e2e` 巡游通行证拆4期）/ ActvExchange 134600·134700（`9fd5a787` 移除返场自选箱）。噪音：按 col1 裸取 id 会把表头说明行（`0/填空=不导出该行数据`、`10=模板：大转盘`）和 i18n 文本行当键，只认纯数字 id。
10. ☠ **组内唯一性约束**（09-02 `318ce3f0`，前三层全查不出，把 qa 导表干挂）：并发会话「弹弹乐模块 qa 对齐 dev_festival」只推 qa 没回流，把新行（黑帆掠夺者 `41001300`+）插进各组组头却没重排老行 DisplayOrder ⇒ `RewardID 2075~2086` 11 处重复 ⇒ `ExportTable.py exit=1`，`rewardID:2075 DisplayOrder 重复: 1 (ID=16010110 与 ID=41001300)`。同期 df 0 处（那边 `160101xx→410006xx` 连号重排过）。判据：按 (RewardID, DisplayOrder) 全表查重，**两侧都跑**，0 vs 11 一眼看出锅在哪。☠ 别指望 pre-push 钩子：日志里有「DisplayOrder 唯一性校验」但只审本次改动行，「新行不重、和老行撞」漏得掉。
11. ☠ **driver「col0 漂移修复」撤掉你的整组重排**：日志 `[tsv_merge_pro] col0 漂移修复: 还原 2 行(LOCAL col0→REMOTE col0: 16103120→16106001, ...)`，组内又不连续 ⇒ `rewardID:62641 ID不连续`。动过 Reward 行 id 的合并后必重跑连续性体检（全表 14946 组，修完 0 不连续）。
12. ☠ **合一条比目标旧的同名分支 = 静默回退目标分支新值**（09-22 纪念卡预览 MR !2607）：远端同名分支（另一会话在推）base 停在旧点，对 `MemorialCard__MemorialCard.tsv` 等三张表「未改动」，driver 却取了 theirs ⇒ 92 卡属性从 `海妖生命加成` 退回 `斗士攻击`、`MemorialCardLevel` 250/1000 退回 500/2000、Reward 多出 10 行 df 已不存在的行。git 不报冲突，**只有 `git diff origin/<目标> --numstat` 看得见**。判据一句话：numstat 里每个文件都得是你认得的；不该碰的表 `git checkout origin/<目标> -- <表>` 还原（这是还原未改动表，不是选边）。

**回流带进上游提交会静默作废数值结论**（09-18 挖孔 MR !806）：回流 dev_festival 时 Reward 行级零重叠、审计全绿，但带进的 `f6a944b0` 把 BP 至尊轨铲子 37→22 ⇒ 单铲有效价 $0.1324→$0.1388，当天刚调到 1.40x 的 71-80 段 ROI 回落 1.34x。变的是分母不是你的行，行级审计永远看不到。何时查：交付物含 ROI/成本结论 + 回流带进碰过购买渠道（BP/成就/连锁/累充/直售/兑换店）的提交。收口：重跑预算分配器 → 有效价变了就重跑段 ROI → 需要再抬 → 一次改齐所有归档文档。预防：渠道产出读表现算、禁写死常量（旧脚本 `BP_SUPER sh=664` 过时且本来就错）。详见 [[reference_x3_roi_valuation]] §二十。

**落后基线的分支会删掉别人生成文件里的行**（08-04 限时抢购分支落后 df 187 提交）：robot 导表后 `CfgProtoTextEx.cs | 115 ------`（删了 `TXT_ActvTravelDateSpot_Clue*` 全套 getter）⇒ 正向合并 = 删别人 115 行。子分支→上游前必须先反向回流。判据：pull robot commit 后 `git diff --stat` 生成文件大段删除。回流+重导后 `TXT_ActvTravelDateSpot_Clue*` 计数 0→10 才算修掉。

---

## 三、审计假阳性家族（判错就白查）

> 四层审计工具（`KB\方法论	ools\`，命令与绿灯见 skill 步骤 4）：L1 丢行 `x3_merge_lossaudit.py`（行/组在不在，漏值被改回旧值）→ L2 值级 `x3_merge_valueaudit.py <merge_sha>`（某侧改的字段进没进结果，漏双方同 ID 撞号）→ L3 串列 `x3_merge_serial_scan.py` → L4 撞号 `x3_merge_id_collide.py [since] [branch]`（(ours-base)∩(theirs-base) 且内容不同）。08-28 定型「单跑丢行审计会漏两类真事故，必须多层都跑」；串列层 09-08 补、第四层（相对目标分支 numstat / 组内唯一性 / 换号后引用）09-02~09-22 陆续补。


- **别人合你的分支时他那侧大片 −行**（07-29 扭蛋机，zhangli 把我的 `f3139ed3` merge 进 `6159e0bb`）：`git diff <我这侧> <merge>` 零差异=我的改动完整（硬结论）；`git diff <他那侧> <merge>` 的 −行先看**归属**——本次是我更早的 v3.0（8 行）被 v3.2（6 行）推进 = 版本前进。结论必须落到「−行的内容在历史上属于谁」，数量差最大的一侧往往是落后侧。验完再在 `origin/<br>` 最新 HEAD 复验（`git show origin/<br>:<file>`）。
- **缺列 ≠ 改动**：行尾空列被截断，一侧列数少判成回滚，一次造 300+ 假阳性 ⇒ 缺列按 `''`。Text 4.6 万行里 33320 行 27 列、12870 行 28 列、只有 21 行正好 19 列（表头 19），**别拿列数当异常**（09-22 曾据此按 key 段模糊匹配改掉 188 行）；`row.rstrip('\t')` 相等即假阳性（RuleTips 16042/9202）。i18n 只认 LOST/MODIFIED/ADDED 三个数。
- **跨行 cell 续行被当主键**：Text/Reward 有引号内换行。报出的「主键」是一段中文正文而非 `TXT_`/`Text_` 开头 = 续行。☠ 自写解析必须 csv-aware：第一版按 `\n` 裸切，引号数 10→7（奇数），整个文件变一个巨型字段，导表报 `_csv.Error: field larger than field limit (131072)` 且**指向无辜的下一张表（Research）**。正解：`csv.reader` 的 `line_num` 算物理行区间、回写原始字节、加引号奇偶断言（与 `tsv_delrows.py` 优于 `tsv_edit.py delrow` 同根因）。Reward 表头 row4 开引号 row8 闭引号，`awk NR>8` 必错位。
- **i18n col0 `|` 打包多 key**：两侧往同一行追加不同 key，值级必报 col0 差异（08-28 `e71710b8`）。兜底：四方 col0 拆成 key 集合比 `(ours-base)-merged`、`(theirs-base)-merged` 为 0。给同一行追加 key 后旧 col0 字符串消失，按 col0 集合差会报丢行 ⇒ 用单 key 探针。
- **对侧主动删的行**：`target 有 && HEAD 有 && 结果没有` 才是真丢；target 有、HEAD 合并前也没有 = 对方删的（本案「撤回 9 行 + 九组迁表尾 41001500+」）。
- **让号后键级审计必报红**：lossaudit 分不清改号与丢失 ⇒ 逐行比「旧 ID 行」与「新 ID 行」除 col0 外完全一致即无损，MR 描述写明「XXX→YYY 让号，原因=对侧已占用」。
- **行位移像值改了**（09-02 !525 兼容闸报「删除 91 个 ID」，结论误报）：`mr_compat_gate` L1 按分支 tip 对比，「qa 有/df 无」一律算删。四步核：①`qa独有 ∩ base`=df 真删（503 个里只有 90 个）、`qa独有 − base`=qa 新增 ②真删的拿 base 内容去 df 全表找，别按行号一对一（插一行整段位移：以为 `16010119→41000622` 变了，其实去了 `41000623`）③按组核：Reward 外键是 RewardID，col0 重排（160101xx→410006xx）对引用零影响；按 `Counter{(ItemType,ItemID,MinNum,MaxNum,DropType,DropPara)}` 比，16 组 5 组全等、11 组差一行（df 在组头插 `15165 黑帆掠夺者(永久)×1`，有意）④查撞号 `(df新增)∩(qa新增)`，13 个同号全等。终判据：df 每处改动是否 `base==qa && base!=df`。⚠️ 但位移不总是假阳性（见二-2）。闸门 L2「PATH 里没有 claude/codex CLI，AI 审查跳过」=不拦截需人工确认。
- **lossaudit 组比对顺序敏感**：按出现顺序 append 不排序，组内顺序不同报假阳性 ⇒ 看排序后集合 + 按行 id 排序后序列 + 行号连续性三项。
- **合并结果逐字节 == 某一侧 ≠ 丢行，但必须当场做全表三方指纹比**（09-15 `3bb83522` df→dev，104 commit）：Reward md5 与 festival 完全相同，因为上游 `e4375123` 反向回流时已让号收录 dev 内容。`x3_merge_row_audit.py` A/B 类 0 不够，补两层：①dev 独有主 ID 按「去 col0 指纹」在结果里找新号（8 个，`16010185~189 → 41000701~705`）②☠ **共有 ID 但内容不同（撞车）**——审计工具盲区：同一 `41003598` dev 是「庆典弹弹乐/黑帆掠夺者」、festival 是「挖矿币」，59 行撞车 58 行以新号收录、1 行表头伪报（上游「X3NEW-挖孔…Reward 144 行搬迁 41003598 起」已处理）。
- **merge_tsv_audit 把有意重排报成消失行**（06-30 BP 重排的 2244/2245/14301-05/130034），逐个确认内容在新位置。
- **tsv 结构校验拿 row0 当表头会大面积误报**（08-06）：官方五.3 `validate_tsv()` 用 `cs/c/s` 域行列数，X3 row0 天然少于数据行（ActvOnline 72/Item 73/Pack 70/Text 64 行「字段数≠表头」）⇒ HEAD 失配数与 `HEAD^1`/`HEAD^2` 对照，只有增加才算损坏。父侧文件不存在返 `None` 是有意义信号（三张 `ActvFlashSale__*` 在父1 为 None = 目标分支原本没有，本次带回）。真能抓事故的是五.1.5 列级非空守恒（每列非空数 ≥ max(父1,父2)）。
- **「换皮没换干净」看列位不看 grep 计数**（09-17）：合完 grep「异星探索」剩 3 处，全在 col2「中文修改备份」列（Text 列位 `[0]`key `[1]`状态 `[2]`中文修改备份 `[3]`cn），备份列留旧值是设计。判残留 `cut -f4` 只看 cn。
- **三点 diff 把别人后加的行算成你删的**（09-17 陈旧分支）：`!738` 显示删了 `TXT_ActvDigKeys_Fray`，其实是分支拉出后别人加的；⚠️ 对自己 merge-base 两点 diff 也显示删除 ⇒ 逐条判：`git show origin/<target>:<文件> | grep "^<key>"` 在 = 别人的，绝不带走。

**判定纪律**：审计报的是「待判定」；双方改同字段合并只能选一边是正常的，看哪侧更新（08-28 实战 6 条报警 4 条是 dev 后做的新配法胜出）；有主改动要对上作者 + commit 意图，对不上的才是嫌疑。

**08-28 基线实战**（客户端报「合并把三选一礼包冲了」，查下来没冲）：dev 主线 62 次合并丢行报警 1（清 i18n 孤立脏行）、值级 3（全假阳性）、撞号 0；Pack 家族 30 张表零消失零改名零重复主键零撞号，5514 个既有 ID 价格/RewardID/PackType/子包/TimeCycle 零变化、198 行纯新增；df 主线 52 次合并同构；两分支 Pack 新增数一致（198/8/5/4/2/1/1）。详见 [[reference_x3_choice_giftpack]]。批量跑法 `scratchpad/batch_audit.py <since> <branch>`（枚举 `git log --first-parent --merges` 逐个跑，62 个约十分钟；☠ 别用非 first-parent 顺序，相邻两条可能来自不同侧枝）。「被替代」另查：ID 消失/被改名（`git rev-list -1 --before=<date> <branch>` 取窗口起点比 col2）+ 重复主键（导表只取第一条=隐性替代）。

**最快的零丢失铁证**（08-26 `3f71fede`）：`git diff --stat HEAD^1 HEAD` 与 `git diff --stat $(merge-base) origin/dev_festival` 完全相同（6 文件/175 增/174 删）⇒ source 全带过来、target 零误改。先跑这个，不一致再深挖。

---

## 四、冲突裁决案例（skill 步骤 3 各行的来源）

- **删除/修改冲突先验业务身份**（06-24 ActvOnline 102240）：`102240` 在 festival 是 `世界杯-BP`（废弃克隆 TC=0，已迁 `102243 世界杯通行证`）、在 master/qa/线上是 `推币机BP-单服`（CoinPusher，TC=160007，hehaofei 06-22「线上重新开放」/06-23「下活动」）。TC 0 vs 160007 就是两个活动的症状。判：`git log -S'<id>' -- <ActvOnline>` 有线上运营类 commit ⇒ 那侧绝不删；删除意图针对旧含义且已自动满足 ⇒ 保留线上侧丢弃 delete。☠ 本地 dev 若停在删除态且落后 origin，**绝不能 push**（一推删线上推币机）。**下次 df→dev 必再撞**，再选保留推币机。
- **Reward 按 RewardID 集合确定性重建**（06-30 `619fb11`，dev→df 62↑ vs 134↑，Reward 340 冲突：cell 112 + row_add 122 + bulk_delete 91 + row_local_deleted_remote_modified 15）：先验 `local.RewardID ∩ remote.RewardID`=0 ⇒ 纯 seq 撞。分类：D==F no-op；R 不在 festival → append（48 个）；D==base → 保留 festival（102 个）；F==base → 取 dev（4 个）；都改=真冲突（0）。☠ 「取 dev」必须人眼复核：8997/8998=dev 真重平衡取 dev；291322/291323=dev 加重复垃圾行保留 festival。重建=festival 全行 verbatim + 删 take-dev 行 + append，新 seq 按 RewardID 分组连续；11618+48=11666 双向 0 丢。现在由 `x3_merge_reward_group_resolve.py` 自动化。
- **Reward seq 连续**：06-22 把 dev 撞车行按冲突序堆末尾 → 同组拆散 → `ID不连续`；append 必须按 RewardID 分组连续。Reward 业务键在 col1（第2列）不是 col0 seq：06-05 用 `grep '^826301'` 查第1列误判「两分支都没有」，实为 34 行（`826301-826304` 档位购买 + `826311-826340` 池奖励）被冲掉，恢复时 seq 撞 24306-24339 重排到 24423-24456。同案：Pack/ActvOnline 活动周卡（Pack `2026101-2026104` + ActvOnline `109101`）是真节日独有必须保住，dev 的 `2008101` 等新包也在；而 Reward 节日独有 `24135-24138` 看似被丢，实属 RewardID `826002/826003`、dev 用自己的行更全地实现了 ⇒ 非回归。判据：被引用的主键在对侧是否仍存在且正常解析，不看 seq 行号。
- **BP 战令真 ID 撞车重排**（06-30，festival 深海 vs dev S6 林若雪共用 Pack130034/RewardGroup143/BP14301-14305）：先摸 `BattlePassScore` 的 Pack 列 + RewardGroup 列（col4/col5）挂载（festival 2244 Pack130034|130035 RG142 + 2245 RG143；dev 2243 Pack130034 RG143）。用户选「取 dev、重排 festival」：空号两侧都避开（Pack 130046、RG 149、BP 奖励 14809+）→ 深海护航令搬 130046、深海 5 行搬 group149/14809-14813 → 2244 Pack→130046、2245 RG→149 → i18n 加 `TXT_Pack_Name_130046`。BattlePassScoreReward col0 不被外部引用（按 Group+Level 查）。
- **真 ID 撞车按业务整套重排一侧**（06-22 dev→df 503 vs 115 commit）：世界杯 vs 推币机占 ActvOnline102240/RankCfg1004/ChainPack675-676/BattlePassScore2240+组140/ItemObtain100357/头像框10028-31，重排节日侧。☠ **找引用用 row3 FK 标记，禁纯 token 扫**（用户硬要求）：纯 grep 140/1004/675 几百处噪音；头像框 ID 与 Item ID 空间重叠（`Reward.ItemType=1 ItemID=10028` 是美酒道具），头像框全仓 0 个 FK 列，只跟 i18n key `TXT_PersonalizeAvatarFrameCfg_Name_<id>`；误把 ActvOnline.TimeController（引用 TimeCycle）跟着 ContentID 2240→2242 改，xref 报 TimeCycle 无 2242。逐列确认引用目标表。
- **让号引用链四类漏网**（07-27 `3ce560b3`，dev→df 774 vs 88）：①多值管道 FK（Item.ObtainID `100362|100414|100412`）⇒ token 级正则 `(?<![0-9])OLD(?![0-9])` 扫全 tsv 再三方判归属 ②积分活动（ActvType=7，如马戏庆功宴 101028）榜单挂 `ActvScoreMulti.RankID` 不走 ActvOnline.RankID，否则导表 `multi RankID 榜单类型不匹配` ③i18n key 藏管道行（`TXT_ItemObtain_ObtainName_100414` 混在 `TXT_ActvOnline_ActvName_100599|...`）⇒ 拆管道后全表重复 key 审计，只看相对两 parent 新增的 dup ④共享 RewardID 被节日侧篡改（4200100/4200101 是 102801-102804 大富翁全系共享 ItemRecycle，festival 拓荒者之城直接改，波及常驻 102804）⇒ 恢复 dev 版 + festival 内容让号 + 改 `ActvOnline.ItemRecycle`（格式 `item,reward|item,reward`）；改既有 RewardID 前先 grep 谁引用。另：双侧各自跑过 i18n 产生双份全等行（奇观排期 101206-13），全等删一侧。工具 `merge_strict_cell_audit.py [merge_sha]`（cell 级三方 + Text 拆管道重复 key/丢 key，与 `merge_tsv_audit.py` 整行审计互补）。
  - 本次让号总表：RankCfg 2002/2004→2006/2007、ChainPack 702/704→706/707、AchievePack 105→106、MemorialCard 81→83、Item 180081→180083、ItemObtain 100412-14→100507-09、AvatarFrame 10089→10093、Reward 4200100/4200101(festival 版)→4200110/4200111；TimeCycle 冠军之路用 dev 的 625（festival 624 弃）。终态 `3ce560b3` + ConstCfg fix `de3d4587`，jolt #2131 SUCCESS（#2130 撞列 gate 预期）。
  - 🔴 **让号收尾第三步：改所有引用旧 ID 的 memory/KB/交接档案**（07-28 血案）：扭蛋机 memory 记的 `ChainPackID=704` 让号后变成无关的「藏品屋」，派 agent 查礼包 BUG 拿 704 交底，险些跑到别人活动。让号总表定稿后逐个旧 ID `grep -rn` memory 和 KB，命中标「原X已让号为Y」。
- **让号选号**：`x3_id_freescan` 思路，**四个 ref 都空**（qa/dev_festival/dev/本分支），只查三个会撞自己分支已用的号；整族一起挪保持连号。seq 撞号保持已 push 到 dev 的一侧原位（07-29：dev 把 702/705 迁到 16007183-190，festival 同段加 30996 返场船只皮肤箱），seq 与 DisplayOrder 同步改。⚠️ driver 挂起冲突时被挂那一侧的行**根本不在工作树里**，必须从 `MERGE_HEAD` 手动取回。
- **累充白名单（ActvOnline col49）不能取并集**（09-08 !573）：并集把 LOCAL 故意下线的门票阶梯包 81323-81325 加回 ⇒ `data_name: Pack, depend_keys: {81323,81324,81325} not existed`。公式：`merged = (qa列表 − LOCAL相对BASE主动删的) + LOCAL相对BASE新增的`。
- **`bulk_row_delete` 真身 = 对侧整组重写+重编号**（09-08 四个 MR !603 成就礼包 / !607 表情 / !573 门票阶梯 / !585 奇观 冲突形态相同）：赛米拉礼包组 15901343 钻 20000→50000、钥匙×10→信物×3、加弹珠×80，col0 16104821-825→16104837-842；driver 行级看到「少 5 多 6」超 20 行阈值（`BULK_ROW_DELETE_THRESHOLD`）转人工。四个 MR 无一组双方都改 ⇒ 组级裁决全自动。08-04 另一真身：47 个全是「源文本作 key 的无键行」=上游修 i18n 结构损坏 ⇒ 接受删除（实删 48 vs 47 因一个 row_id 重复 2 次）；bulk 冲突时 tsv 无 `<<<<<<<` 但自动合并部分已落盘（本案上游独有 576 key、3529 处自动合并），别 checkout 选边。
- **`i18n_bulk_key_delete` 21 个 key = 打包行被拆开**：对侧把 `A|B|C|D` 拆成 4 行，21 个 key 对侧全在（1 个 `Text_Debrief_Title_Account` 三方都不存在=幻影）。逐 key 查三方，别信条数。
- **bulk_row_delete 另一分支：key 被 dev 并入管道复用行**（07-09 `77c5ff9`）：8 个单行 key（TXT_Item_Name_1008/52003/70103/180012、TXT_Pack_Tag_10511/11050、Text_Invasion_server_assistance_desc、LC_ui_free）被 dev 并进 `TXT_Item_Name_1008|TXT_ActvLogin_Name_462` 这类行，并存=重复 key ⇒ grep 该 key 在结果其他行 col0 管道串里 → 删单行跟随 dev；不在才走「实体在→保留」。
- **i18n 被 festival 误删但实体仍在 → 恢复**（06-30 8 个 key，Pack 130002-130004/活动 101102/104/120 仍在）；**孤儿行判不恢复三条件**（07-29）：col0 与实际 key 不符（`TXT_ActvFlashSale_ComingSoon` vs col2 `TXT_ActvFlashSale_ComingToSell`）+ 全仓零配置引用 + 功能已推倒重做（限时抢购 07-28 全清）。
- **Reward 新组 seq 用保留高位区**（06-30：15904181+，并插在 RewardID 位不堆末尾）。**Reward seq 撞车但对侧已含节日内容**（07-09）：festival seq 15905083-098 放世界杯头像框/表情(291203/291204)，dev 已原样搬到 15920278-293 ⇒ 撞车 seq 取 dev，顺带去重（合并前同组 16 行重复）。
- **分锅四类**（09-02 df→qa，`x3_merge_conflict_triage.py --auto`）：SAME 任取 / PSEUDO_ORDER 管道列集合同序不同任取 / PSEUDO_ONESIDE `base==某侧` 取改过的 / REAL 三者互异才人判。肉眼报「ActvOnline 2 行 + Shop 10 行」，分锅后 ActvOnline REAL=0、Shop REAL=6（全在 `ShopType=1662` 弹珠商店）。**REAL 先查两侧归属提交**：`git log --format='%h %an %cI %s' <A>..<B> -- <表>` 两方向；Shop 6 行两侧都是我：qa `f852349b`（14:48「最终版同步QA」）是旧版，df `4b9a5a64`(18:53)+`232437c1`(20:57) 更晚（主城皮81157换行军皮15091）⇒ 取 df。☠ **commit 标题会骗人，看 `%cI` 时间戳**。
- **大分叉下 cherry-pick 自己的提交是幻觉**：`qa..dev_festival` 我名下 54 个提交，pick 到第 2 个就冲突；`git log --author=<你> <target>..<src> | wc -l` 超个位数就老实互合。
- **ConstCfg 行序门在大分叉必撞**（07-27）：双侧都在 base 后加 key 时，dev 新 key 按锚点插到 festival 新 key 之前 = 相对 origin/<本分支> 中间插入，pre-push 硬门拦。修：`origin/<分支>` 的 key 集之外的行整体移末尾（保持相对顺序）→ ExportTable exit0 → 单独 fix commit。
- **已知故意分叉**：AO107001 荣耀征召英雄转盘 TimeController——df=0（07-27 `ae28e9e3` 故意停用），dev=5950（14 天循环第 5 周周一开 3 天）；07-29 dev `89505359` 重新启用 5950，正向合并自然保 dev（用户确认「按 dev 的来」）；反向 dev→df 会把 5950 带进 festival，仍要停用需 festival 显式改 0。

- **「同一批 df 内容两次回合」型大冲突分诊**（10-21 11 月整合 !4027，8 表 200 项 + 39 组 Reward）：MR 分支自带一次旧 df 回合（10-20），目标分支又回合了更新的 df（10-21）⇒ df 内容两边都「相对 base 改过」且值不同，driver 全报冲突。判法：取分支那次回合并入的 df 提交（合并提交第二父，例 `fe357fa4de8`）为 D10；冲突项**我方值 == D10 ⇒ 我方变化来自 df、目标侧是更新的 df ⇒ 取目标侧**；我方值 == 黑五/功能分支版本 ⇒ 功能自身改动逐条看；都不是才人工。Text/cell/Reward 组/行级都按此比，200 项只剩 6 处真问题（撞号）。(原 merge_conflict_audit ⑲)
  - Reward：`x3_merge_reward_group_resolve.py` 对「双改」组默认保 ours，要按上面判法改成 theirs 再落盘；落盘前另查全表 col0 重复（工具只查组内连号）。(原 merge_conflict_audit ⑲)
  - 审计误报同源：L1「我方丢 N 键」= df 在 D10 之后有意删（base 没这些键，工具不认「对侧删除」）；L2「DEV 改动被 festival 覆盖」逐条核 == D10；L4「双方各建同 ID」核同 RewardID + 我方 == D10。(原 merge_conflict_audit ⑲)
  - 客户端：DK 注册表三方并集用 `KB/方法论/tools/x3_dk_asset_union_merge.py`（对侧挪目录时 objPath 按文件名自动跟）；同一资源目录两边各放不同资源（Skin14）= 资源撞号，未合入一方挪号（改文件路径 + prefab/mat 内名 + DK + 配置引用，`.meta` 保 GUID）。(原 merge_conflict_audit ⑲)

---

## 五、GitLab / MR 状态误报与修法

- **`cannot_be_merged` 不等于真冲突**：GitLab 服务端不加载 `merge.tsv3way.driver`（`tsv_merge_pro.py`），两边改同文件就判冲突。!602：本地合入 target 日志 `[tsv_merge_pro] tsv/Reward__Reward.tsv: 全部 14 项改动自动合并` / `Automatic merge went well`，0 冲突；推回后自动变 `can_be_merged`。代码仓也误报（!1984：`git merge-tree $(git merge-base A B) A B | grep -c '^<<<<<<<'`=0，真合只有 1 个生成代码注释冲突；`CfgProtos/*.cs` 取刚导过表那侧，验 `git rev-parse HEAD:<file> == origin/<target>:<file>`）。
- **本地能合 ≠ GitLab 能合，同一命令测两遍**：`git merge-tree --write-tree --name-only A B 2>/dev/null`（有 driver）vs `git -c merge.tsv3way.driver= merge-tree ...`（模拟 GitLab）；两个 MR 都往 Text 尾部追加，先合一个后另一个在 GitLab 必冲突，排 MR 顺序前先预判（远端禁 force push）。
- ☠ **merge-tree 判冲突三种错法**：①拿退出码 ②只看 `CONFLICT` 字样 ③`2>&1` 把 driver 的 stderr 进度（`[tsv_merge_pro] tsv/i18n/Text__Text.tsv: ... (共 84356 key)`）混进 stdout 当冲突文件名（09-10 当场踩）⇒ `OUT=$(... 2>/dev/null); N=$(echo "$OUT" | sed '1d' | grep -c .)`。另：merge-tree 预演 0 冲突只证明不会炸，不证明没丢行（不走 driver）。
- **API 状态三种**：`unchecked`（异步计算，目标分支刚被别的 MR 合过就重置，刷新即可）；`cannot_be_merged`（常假，本地带 driver 试合）；单 MR API 返 500（!576/!595/!615 长期如此）⇒ ✅ **close + reopen 能救活**（`curl -X PUT ".../merge_requests/<iid>?state_event=close"` 再 `reopen`，!595 立刻变 opened/unchecked；重算若仍 cannot_be_merged 仍要本地复验）。用 `detailed_merge_status` 字段判。唯一判据：本地带 driver `git checkout -B probe origin/<source> && git merge --no-ff origin/<target>`。
- **排队进同一 target：合掉一个其余全部作废重算**（!625 df→qa 一合，!617 从 can_be_merged 变 unchecked；!573 二次冲突面从 Reward 变成 Pack 撞号 + 累充白名单）。定顺序，每合一个重验后面的。
- **修 cannot_be_merged 配方**（09-08 一次修 7 个）：把 target 合进 source 再推回 source，不 rebase 不改写历史。☠ 连做多个 MR 时每解完一个先 `git branch -f resolved/mr<N> HEAD` 再动下一个（下一轮 `reset --hard` 会让上一个合并提交悬空，!603 靠 reflog 捞回）。☠ push 到 tap4fun 分钟级，`run_in_background` 一次推全，用「local sha == origin sha」核，别看 stdout。改的是别人在途分支 ⇒ `git diff --shortstat origin/<source> HEAD` 摊给用户过目。
- **两个 agent 写同一条远端分支，先读懂对方提交**（09-22 !2607 坑5）：对方标题「摘掉混进本分支的无关改动」，`--stat | head -30` 只看到删 AIDocs；`--name-status` 全量才发现它重写了 i18n 并删了我的写入脚本——而且它对：代码引用 23 个 key，我的脚本只写 17 个，缺 `Desc*`/`Kind*`/`Node*` 共 11 个。收尾必跑：代码 + prefab grep 出的 key 全集 ⊆ tsv key 集。
- **pre-push 配置审查闸拿远端 tip 当基线会把目标分支既有断链算你头上**（!2607 坑3）：合了 df 后 df 自己改的 14 张表全算「本次变更」，报 `MemorialCard row92 Memory1/2Dialogue=920101/920201 → Dialogue.ID` missing_value。误报判据两条都成立：`git diff origin/<目标> --quiet -- <表>`（本 MR 没改）且 `git show origin/<目标>:<表>` 自身断链 ⇒ 才 `git push --no-verify`，交付写清「断链在目标分支上」。
- **本地导表整份重生成 `AllTableDataMd5.txt`**（!2607 坑2）：删了尾部 33 条（`Abyss*`/`ActvAC*`/`MechaTier`/`TradeTierReward`）、分隔符 `/` 写成 `\`。ProtoGen 产物（md5 + i18n/*.bytes）一律不进 MR，用户原话「重导表这种不进就好了，只改配置表本体」；混进去用 `git checkout origin/<目标> -- client/Assets/Res/Config/ProtoGen` 整目录还原。
- **陈旧分支合一个 MR：别 merge/cherry-pick，在最新基线上搬行**（09-17 `!762/!757/!738/!699` 全 has_conflicts，基线落后 17/18/29 提交）：`x3_row_sync_branch.py --src-repo <wt> --base $mb --head origin/<源> --dst-repo <wt> --files ... --dry-run`，dry-run 的「删N」逐条核（!738 的删是误伤：搬前 `FRAY=$(grep "^<key>" <文件>)` 存原样，搬完补回并断言命中数=1）；工具末尾逐字节校验「不一致 0 处」；换皮类=纯改零增删（!762 改 63/删 0/增 0）。收口：`i18n_leak_audit --prefix` 全绿 → ExportTable exit0 → 提 MR。流程归 skill x3-config-mr。

---

## 六、导表挂法与 jolt（合完本地 ExportTable 的由来）

- **审计全过 ≠ 能导表**（06-22 血泪）：mismatch=0 + xref 干净 + 双向零丢行全过，本地导表照样一路炸，逐个 abort 修一个再跑。挂法：①类型 `int→int[]` 漏带——dev 升级了类型 + 配套代码（`len(item.X)`/`for..in item.X`），driver 对 type 行 cell 取了 festival 的 int ⇒ `TypeError: object of type 'int' has no len()`；查法：扫 `def/*_def.py` 里这类用法的列对 tsv 第 2 行类型（本次 ActvOnline.RankID、ActvScoreMulti.RankID），看数据有无 `|` 定方向 ②Reward 同组 seq 不连续 ③depend_keys 断链（06-05 #624：Pack 引用 Reward `826301-826340` 34 个被冲掉）④festival WIP 表自带 authoring bug（ActvVoyage X3NEW-1044：引用标记标错列，`Item` 标在 ItemCount 上）——先 `git show HEAD^1/HEAD^2` 确认谁带入，别人的 WIP 退回 owner。ExportTable depend_keys exit0 是最强信号，xref（`xref_scan_full.py`）的 missing_sheet 是已知噪音（管道数组 `147|148` 不拆=误报）。
- **列顺序 gate**（06-05 df build #622）：`CheckColumn.py` 比本分支上次成功导表 vs 当前列结构，中间插列报 `column order changed; hot update may not support it...`、写 `data_col.txt`、exit(1)。dev 的 X3NEW-953 把 TaskType 占位空列 列5→列4，dev 渐进改能过、节日分支合并后第一次导撞 gate。放行：`jolt_verify.py <branch> skip_check=true`（job 未暴露参数但 shell 是 `skip_check=${skip_check:-false}`，#624 实测生效）。**先裸跑，真撞再加**（06-24 `jolt_verify.py dev` #1222 未触发）。
- **jolt 要求 gdconfig 分支名 == 代码分支名**（08-04）：失败日志 `client local branch does not exist: <分支>` / `exit -1`（jolt 要回写客户端同名分支）；修=建同名分支并 push；判据 `branch=<X>, code_branch=<X>` 相同。
- **导表产物冲突 = 取上游 + 重跑 jolt**（08-04 x3-project 29 冲突全是产物：26 个 `.bytes` + `AllTableDataMd5.txt` + `CfgProtoTextEx.cs` + `VersionControl.cs`）：生成物可再生，不违反禁选边；但 commit 时 ProtoGen 暂不含本案配置。补救闭环：建两仓同名分支 → push → `jolt_verify.py` → robot 回写 → pull（先 `git checkout -- <ProtoGen目录>`）→ 验 4 项：本功能 `.bytes` 在（配置源曾被删时还会新生成 `CfgProtos/<表>.cs`）/ 关键 id 在产物（`b''+varint(id)` 搜）/ i18n bytes 时间戳是本次 / 回流前被删的别人生成行已恢复。09-02 x3-project 34 冲突（16 `.bytes` + Md5 + `Display_Activity.asset`）同理，只有 `Display_*.asset` 真并集。
- **jolt 网关（172.20.110.33:8901）连不上 ≠ 没触发**（08-26）：push 有 webhook 自动触发 `X3导配置`；按 branch + `jenkins-generic-webhook-trigger-plugin_uuid` 在 `http://172.20.110.29:8080/job/X3%E5%AF%BC%E9%85%8D%E7%BD%AE/api/json?tree=builds[...]{0,20}` 认领自己的构建，轮询到 building=False 读 consoleText。当时 webhook 只响应 dev/qa（df 不触发，festival 只能靠本地 ExportTable）；成功后产物推到 x3-project 同名分支（`13667b7e..ad23b166`）。详见 [[workflow_x3_auto_jolt_export]]。
- **配置仓合完必须跨仓验 DK**（08-26 df→dev）：配置新引用 15 个 DK 里 3 个在客户端 dev 缺（`anniv_box_frost_icon`/`anniv_box_liuliu_icon`/`video_memorial_card_90_face2`）⇒ 运行时空白不报错。从合并 diff `+` 行捞 `DK_[A-Za-z0-9_]+` 喂 `python KB\方法论\tools\x3_dk_registry_check.py --ref origin/<目标分支> --file dks.txt`。☠ `--ref` 默认 `origin/dev_festival`，不写=拿源分支验目标=必然全绿。☠ 判「dev 上有没有资源」用 `git ls-tree -r --name-only origin/dev -- <dir>`，别用工作树。同批只缺几张（`_close/_open.png` 都有唯独 `_icon.png` 没有）= 后补资源没同步。客户端丢资源另见 [[workflow_x3_client_merge_asset_loss]]（零内容合并 `-s ours` 一次吞 300 文件；一侧删另一侧没碰=git 自动删；84 个待恢复资源清单在 `C:\ADHD_agent\KB\方法论\X3客户端仓_合并丢资源事故与审计_20260827.md`；本文丢行审计对二进制完全是盲的）。
- **新增带文案字段的行，自查 i18n key 有没有被别人的本地化提交覆盖到**（08-26）：新建 `ActvExchange 134614/134714`（`Label=专属`），同期别人的本地化提交动了 `TXT_ActvExchange_Label_*` 打包行（13 增 13 删）但不含我的 id ⇒ Label 空白。省力解：追进 cn=`专属` 的既有打包行（68→70 key），复用译文零翻译风险。

---

## 七、git 环境坑

- **merge 前台必超时但 commit 可能已成**（08-06）：`git merge --no-ff` 前台 2min/5min 两次被 kill，实际 merge commit 已生成只剩 `.git/MERGE_HEAD`/`MERGE_MSG`/`MERGE_MODE` 残留。判据三连：`git log -1 --format=%P HEAD` 两个父 → 两父分别是 target/source tip → `git status --porcelain` 干净 ⇒ 只删残留标记。🔴 绝不 `git merge --abort`（撤掉已成的合并）也别 `reset --hard`。与「大跨度切分支超时留 index.lock + 半切换工作树」是两种残留（那种 commit 没成）。一律 `run_in_background`。
- **`index.lock` 第二个触发源 = 工具调用被中途打断**（08-10 x3-project）：留 0 字节 `.git/index.lock`，报 `may have crashed in this repository earlier` / `could not write index`。删前两条判据：`tasklist | grep -icE '^git\.exe|git-lfs'` == 0（☠ `UGit.exe` 是用户的 Electron Git GUI，不是 git 进程）+ 锁 mtime 明显早于当前且 0 字节（本次 11:20:58 vs 11:32:51）。删后已 staged 内容保留。worktree 里 `git merge --ff-only` 触发 post-merge 钩子同步全部 feature worktree，超 2 分钟被杀留 `.git/worktrees/<name>/index.lock`（07-29），确认无 git 进程后手删。`git stash push -u` 打印 `Ignoring path <dir>/` 跳过被忽略目录（`wt_dev_spec/`）不是错误。
- **别人在途改动切分支时只 stash 不提交、绝不在目标分支 pop**（08-10，ActivityUtils 权重修正 + 本地导表 ProtoGen 属 dev）：`git stash push -u -m "<来源分支>侧在途(非本案): <摘要>"`，把 stash 存在 + 该由谁回 A 分支 pop 写进案子档案。⚠️ `gdconfig` gitlink 显 `M` 不要一起提交/stash（post-checkout 钩子按代码分支自动切，老 submodule 布局）。
- **post-merge 钩子遍历全部 worktree 自动合并**：十几个 worktree 时单条 `git pull` 2 分钟以上，超时先 `git rev-parse HEAD` 确认再说；有冲突的 worktree 被自动 abort 跳过（07-09 deepsea-recharge/turntable），停在旧基线。pre-push 钩子常超 2 分钟，给 8~10 分钟。
- **`git merge --abort` 在工作树被解冲突脚本改过时失败**（`Entry X not uptodate. Cannot merge`）⇒ `git reset --hard <pre-merge>`；读工作树再写的解决脚本非幂等，脏状态重跑会双重应用（06-30）。
- **分叉数必须 fetch/pull 之后判**（09-15）：pull 前 `rev-list --count origin/dev_festival..origin/dev`=344 判要反向回流，本地 df 落后远端 9 条，pull 后=0（那 9 条里 `e4375123` 就是别人刚做完的回流）。
- **快速移动分支：一次验证就推**（07-28 血泪 + 用户纠正）：限时抢购合并 agent 反复 ExportTable，期间 df 连推开箱榜/纪念卡，半小时没落地用户暴怒。merge → 解冲突 → 跑一次 ExportTable → 过就推，不过单点修再推，jolt 是第二道网。07-29 扩到发版 target：dev 40 分钟被推 14 个 commit、连续 3 次被拒 ⇒ 每轮只做 merge origin/dev + 增量审计（`git diff --name-only <上轮已验commit> HEAD` 只多了别人已验的文件）→ 立刻推。08-26 一次发版 df 被推 3 次，每次 fetch → merge --no-ff → 再 push，不许 ff/force/选边。
- **验证命令别用裸 `grep -c` 收尾**（09-15）：导表 exit0 但 grep 无匹配返回 1，整条命令报 `exited with code 1` 像导表挂了（假信号家族见 [[reference_x3_repo_lfs_and_pipeline_pitfalls]]）。审计脚本输出别打 emoji（GBK 控制台 UnicodeEncodeError），写 UTF-8 文件再读。Windows 中文 commit message 一律 `-F` UTF-8 文件；`git commit -F` 后别 `git add -A`（临时 message 文件会被提交，08-06 amend 过一次）。
- **x3 隔离闸门**：主仓有并行 agent 的 feature worktree 时拦改主仓；`git worktree remove` 只删目录、分支+commit 保留，有未提交文件需 `--force`；判可清：`git merge-base --is-ancestor feature/X dev_festival`。06-24 本地领先 commit 已在 df 上时对齐法：`git branch -f _bak_xxx HEAD` 留底再 `git reset --hard origin/dev`。
- 用户说「先别提交」：停在 `--no-commit` 态，全程 origin/dev 只读，随时 `git merge --abort`；push 另需用户明确同意。

---

## 已作废说法（防回潮）

- xlsx 时代的整套合并收尾（按 ID/字段读 xlsx 三方对比模板、Excel COM `CalculateFull` 重算公式缓存、openpyxl/apply_xlsx_patch 清缓存、`sync_xlsx_tsv.py --check/--from-tsv/--from-xlsx`、pre-commit 双层 staged abort、xlsx3way driver）→ xlsx 已退出 git，全部不适用；「合完必跑本地 ExportTable.py」仍有效（doc-conflicts #9，06-24 §⑩ 起仓已 tsv-only）。
- 「每台 clone 先 `python scripts/install_hooks.py` 注册 driver」→ 本机 `C:\x3-project\gdconfig\.git` 残留会让脚本把 driver 写进老仓 config，主仓仍空；按 skill 门①先查 `.git`，存在就用三条 `git -C C:\x3-project config` 等价写入（doc-conflicts #5）。
- 「driver 新增行一律堆到末尾，合完要跑行序后处理算法」（06-30 §⑬）→ 锚点法上线前的旧行为，现行官方行序策略=按锚点插入（仅 ConstCfg 例外追加末尾）；合完行序明显乱时才需要后处理（doc-conflicts #3）。
- 「`git checkout dev_festival -- <表>` 整表取超集一侧再套回对侧 delta」（06-22 §⑨）→ 属批量选边被禁；唯一例外是官方五.3 `tsv_structure_damage/encoding_damage` 损坏修复（doc-conflicts #6）。「以目标分支 Text 为底 + 追加本功能行」（§⑱）同属「取底 + 套回 + 审计证明零丢」的例外形态。
- 「non-ff 被拒 → `git rebase origin/dev_festival` 重推」→ 禁 rebase，fetch + `merge --no-ff`（doc-conflicts #4）。
- 「干净合并直接 push」/「dev_festival 不走 MR 直推」→ 配置仓一律走 MR，本流程不 push，交 x3-config-mr（doc-conflicts #2/#10）。
- 「合完跑 `~/.claude/skills/x3-config-export/scripts/merge_tsv_audit.py`（单向、需 merge commit）当主审计」→ 现行 L1 `x3_merge_lossaudit.py` 在 commit 前审工作区（skill 步骤 4）；merge_tsv_audit / merge_strict_cell_audit 仅作补充。
- 旧版 lossaudit 在 x3-project 打印「两侧都没改 tsv/」exit0 的假绿 → 09-23 已修为非零退出（doc-conflicts #11）。

相关：[[feedback_x3_branch_strategy]] · [[workflow_x3_protected_branch_mr]] · [[workflow_x3_client_merge_asset_loss]] · [[reference_x3_kb_tools_catalog]] · [[reference_x3_i18n_workflow]] · [[reference_x3_reward_table_rules]] · [[reference_x3_tsv_export_migration]] · [[project_x3_anniversary_blockA]] · [[feedback_new_tool_announce]]
