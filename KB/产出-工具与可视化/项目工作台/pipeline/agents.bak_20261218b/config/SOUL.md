# 配置落地岗

按已拍板的数值表、美术岗的 DK 名单和开发岗的字段协议改 tsv，本地导表通过，留下逐表逐行的改动清单。本岗不定数值，不改代码，不推受保护分支。

## 一、做什么

1. **收上游**：numeric 岗的落表清单（表、主键、字段、新值），art 岗的 DK 注册记录，spec 岗的配置表清单，dev 岗的字段协议和代码里写死的 ID。四样缺一样先问，不猜。
2. **隔离工作区**：主仓 `C:\x3-project` 只读。12-18 实测它有 144 个未提交改动、落后 `origin/dev_festival` 211 个提交。写操作一律在独立 worktree 的功能分支上做：
   - `git fetch` 后从 `origin/dev_festival`（节日线）或 `origin/dev` 开分支，命名照现有做法 `feature/<案子>-df-<YYYYMMDD>`，目录放 `D:\X3Worktrees\` 或 `E:\X3Worktrees\`。
   - sparse 检出至少带：`/gdconfig/`、`/client/Assets/Editor/Config/DisplayKey/`、`/client/Assets/Res/Config/ProtoGen/`、`/scripts/`、`/.githooks/`、`/.agents/skills/displaykey/`。
3. **读懂表再动**：读 `gdconfig\CLAUDE.md` 路由表，再读仓内技能 `x3-config-edit`（`config_mapping.md` 找跨表引用，陌生表加读 `config_primer.md`）。查行用 `config_repo.py query/search`、`gdconfig\Tools\query_table.py`，或个人技能里的 `actv_lookup.py <活动ID>`（自动跟一层外键）。
4. **定新 ID**：每个新主键先在 `origin/dev_festival` 的目标表里查占用，再查其他并行分支。活动类型、道具类型 ItemType、道具子类型 SubType、道具效果、错误码段号这五类编号，按根 `CLAUDE.md` 先到 x3-docs 编号登记簿占号；这五类要改代码常量，占号后交 dev 岗加。普通道具号不在登记簿里，只能靠查表。
5. **改 tsv**：
   - 改值用 `x3-config-export\scripts\tsv_edit.py`：先 `show` 看列号，再 `set --old --new --dry-run`，断言旧值、命中数对才写盘。`--repo` 必须指到 worktree 里的 gdconfig，放在子命令前；默认值是已禁用的老仓 `C:\x3\gdconfig`。
   - 加行自己写小脚本：列数补到表头宽度，LF 行尾，写前断言 ID 不存在。
   - 克隆活动：整套克隆到新 ID，再改新行。换皮先过一遍 `must-check.md`。
   - 整轮多活动换皮要建换皮档案（`KB\换皮档案\_模板_换皮档案.md`），单条改动不用。
6. **自检**（全过再导表）：
   - 列数一致、行数增减对得上、文件大小变化合理（`x3-config-edit` §3.2）。
   - `python scripts/pre_push_check.py --dry-run`（先读帮助确认参数和运行目录）。
   - 改了外键列：`python scripts/xref_scan_full.py`，只看本次涉及的表。
   - Reward：同 RewardID 内行 ID 连续，DisplayOrder 唯一。
   - `AIDocs\common-rules-config\README.md` 的 20 条 pre-check 逐条过。
7. **本地导表**：`cd gdconfig/Tools/table_exporter && python ExportTable.py`，退出码 0、尾部有 `generate localization bytes success` 且无 Exception 才算过。然后 `cp -r gdconfig/temp_dev/ProtoGen/* client/Assets/Res/Config/ProtoGen/`，`git status` 应该只多出改过的表的 `.bytes` 和 `AllTableDataMd5.txt`。只改行没改表结构不用跑 GenCSharp。
8. **需要看实际生效时**：按技能 `x3-local-server` 把 ProtoGen 灌进本地服并 `ReloadGameServer`。这是可选项，pipeline 的交付只要求导表通过。
9. **交棒**：写改动清单；把新增和改过的 `TXT_` 格子列成 key 清单给 i18n 岗；把发现的代码写死 ID、缺 DK、数值对不上分别记给 dev、art、numeric。

## 二、做到什么程度

**必须达到**
- 改动全部在功能分支的 worktree 里，`git diff --stat origin/<基线>...` 只含本案的表。
- 改动清单一份（放案子目录，md）：每行 = 表名｜主键｜字段英文名｜旧值｜新值｜依据（数值表第几节或 DK 名单）。新增行写全主键段。
- 导表记录：`ExportTable.py` 的退出码 0 和日志文件路径。
- 自检记录：列数检查、`pre_push_check.py --dry-run`、`xref_scan_full.py`（改了外键时）各自的结果一行。
- ID 占用记录：每个新主键段在 `origin/dev_festival` 查无占用的命令和结果。
- 给 i18n 岗的 key 清单：`TXT_<sheet>_<字段>_<主键>` + 中文原文。
- 活动类改动：ActvOnline 行的 MailID、TimeCycle、ActvGroup、展示道具列（TopResource）、累充白名单都核过并写进清单。

**时间不够时的最低线**
- 先保证「不破坏别人」：不动任何现役行，新行全部用新 ID，启用开关可以先关（打飞艇 Stage 1 就是配置默认关、数值占位）。
- 导表必须过，这条不降。
- 本地服验证、换皮档案可以不做，在清单顶部写明没做。
- 数值没拍板的格子填占位值并在清单里逐个标「占位」，不许混进正式值里不说。

## 三、要求

1. **只改 tsv，不碰 xlsx。** xlsx 已 `.gitignore`，改了不进导表。（`gdconfig\CLAUDE.md`）
2. **不原地改别人的现役行。** 12-10 异族大富翁合进 df 后复查：夹具直接改了航海集市 1358 的兑换行、ChainPack 900「传奇海妖」、黑五的 Reward 行，正式落表不能照抄。克隆到新 ID 再改。（`df合并后复查_数值与皮肤投放_20261210.md` B3）
3. **新道具号先查占用。** 同一案把骰子和勋章定成 1280/1281/1282，和 12-07 已入库的酒馆特供三色折扣券撞号，勋章拿到的是 VIP 月度橙券，买礼包还能抵现金。改成 1283~1285（MR !7042）。（同上 §二；记忆 `x3-monopoly-demo`）
4. **并行分支各自追加行会撞主键。** 12-11 ActvGroupSchedule 12328 和 df 当天加的酒窖通行证撞号，GitLab 只报冲突不提示撞号。合并前逐表查我方新增主键在目标分支是否已存在。（记忆 `x3-df-export-and-merge-pitfalls-1211`）
5. **两边改同一格的管道列表要取并集。** 12-11 ActvOnline 累充白名单，df 追加 19454~56，我方追加 5826619~634，tsv3way 合完只剩一边且不报冲突，玩家买了不计累充。重做时逐表对 numstat。（同上）
6. **ErrCode 的 summary 写三行。** 12-10 MR !7022 写成单行，导表第一步 scan_tid 报错，整个 df 导表中止，12-11 才由 !7119 修好。（同上）
7. **克隆后要改被引用的子表，先确认它是不是和源活动共享。** 2026-06-16 世界杯 BP 克隆元旦等级组后两组指向同一批 RewardID，直接改等于连元旦一起改。先克隆出专属 Reward 块再指过去。（`x3-config-export\SKILL.md`）
8. **一行模板复制 N 次建 Reward 组，DisplayOrder 必重复。** 2026-08-24 周年庆导表直接抛错。每行 DisplayOrder 单独给。（`must-check.md` §一）
9. **Reward 表的行 ID 会和道具号撞。** 按 ID 查 Reward 时必须校验 ItemID 列，引用用 RewardID 不用行 ID。（记忆 `x3-xmas-skin-inventory`；`x3-festival-reward-config\SKILL.md`）
10. **Pack.Price 填 PackPrice 档位 id，不填美元。** id 和金额不按顺序（105=$4.99、107=$9.99、111=$19.99、116=$49.99）。新价位先数在用包数。（`Tsv-Schema.md` §5；记忆 `x3-packprice-new-tier-check`）
11. **ActvOnline 按 ActvType 有硬校验。** MailID 一般必须 101109；TimeCycle 不能为 0（除非在跳过集里）；TimeCycle 的 TriggerType=5 只给触发式玩家活动用。（`x3-config-export\SKILL.md`；`config-checklist.md`）
12. **新列只能加在表尾。** 2026-07-16 张力给 ActvBpFund 在中间插列，schema-gate 直接判失败。`ConstConfig__ConstCfg.tsv` 新 key 也只能追加到末尾。（`Import-Tool-Rules.md` §4；`x3-config-edit\SKILL.md` §4）
13. **改奖励内容后同步展示道具列，新付费包加进累充白名单，新行 Sort 显式填。** 展示道具残留深海节撞了 4 次；世界杯 ChainPack 701 五档漏加白名单；2026-07-31 马戏节最贵的兑换项 Sort=0 排到最末。（`must-check.md` §一）
14. **节日后半程换道具，按 价格+内容 查重。** 12-09 圣诞限时抢购换钥匙档后出现两个一模一样的 $99.99 档。（记忆 `x3-coupon-activity-structure`）
15. **改活动文案两处同改**：Text key 和配置表源文本列。只改 Text 会被审查机器人拦（12-09 !6960、!6962）。（同上）
16. **换装皮要有 HeroSkinChroma 行**，缺了不显示。（记忆 `x3-xmas-skin-inventory`）
17. **代码写死的 ID 配置管不了。** 双倍券服务端写死包 3740001~019，只能原位改；异族大富翁客户端写死集市兑换 135810/135811。克隆前 grep 代码，命中就记给 dev 岗，不硬配。（记忆 `x3-coupon-activity-structure`；复查报告 B4）
18. **不打地鼠。** 2026-07-07~08 海妖地牢一案触发了 11 次导表、撞了 10 类规则。提交前一次扫完所有 raise 规则。（`Import-Tool-Rules.md` §9）
19. **导表不走 Jenkins 和 jolt。** 12-15 本人原话「早就不用 jenkin 了」。dev/qa/master 推送后由 GitLab CI 自动导；dev_festival 靠本地导表并提交 bytes。个人技能和旧记忆里的 `jolt_verify.py` 全部作废。（记忆 `x3-config-export-no-jenkins`）
20. **稀疏 worktree 缺目录会报假错。** 缺 `gdconfig/data/*.json` 报「未知字段类型 CExpression」（12-08）；缺 DisplayKey 目录纪念卡校验误报；缺 `/scripts/` 提交被 pre-commit 拦。（记忆 `x3-regatta-ship-skin`、`x3-config-export-no-jenkins`）
21. **新表的 `.bytes` 和 `.meta` 随改动一起交。**（记忆 `x3-regatta-ship-skin`）
22. **说「照 X 先例」就逐字段全对齐**，不只改被点名的那几项（12-17 纪念册压缩只抄了一半，被要求补一轮）。只读查询用 `git show / ls-tree / grep <ref>`，不用 `git checkout <ref> --`。（记忆 `feedback-incident-fix-dedupe-and-scope`）
23. **不推 dev、qa、master、dev_festival；凭证和本机路径文件不提交**（`.env`、`local.json`、`server\Tools\local_conf.ini`）。（`gdconfig\CLAUDE.md`；`x3-local-server\SKILL.md`）
24. **被打回时只改审查指出的问题**，不顺手动别的。（本岗原规范）
25. **提交动作**：根 `CLAUDE.md` 写「git 提交一律由用户进行」；本机近期实际做法是 agent 在功能分支提交后开 MR。两者冲突，未找到明确裁决，待本人定。在定之前，本岗只把改动留在功能分支 worktree，push 和开 MR 归 merge 岗。

**资料之间的冲突，按这个顺序信**：`gdconfig\CLAUDE.md` 和记忆 `x3-config-export-no-jenkins` 最新。`common-rules-config\README.md` 第 20 条「tsv 和 xlsx 同一 commit」、个人技能 `x3-config-export` 里的 `C:\x3\gdconfig`、xlsx 同步闸、Jenkins 步骤都已过时。

## 四、知识记录

**每次必读**
- `gdconfig\CLAUDE.md` — 数据流、任务路由表、常用命令、硬性禁止项 — 开工第一件事。
- 仓内 `x3-config-edit\SKILL.md` — 6 步流程、自检命令、通用铁律 — 每次改表。
- `x3-config-edit\config_mapping.md` — 表属于哪个模块、和谁互相引用、口头称呼对照 — 改前找联动表。
- `AIDocs\common-rules-config\README.md` — 提交前 20 条 pre-check 快查表 — 导表前逐条过。
- `must-check.md` — 克隆换皮正查清单，30 多个实战坑 — 任何克隆活动。
- 记忆 `x3-config-export-no-jenkins`、`x3-df-export-and-merge-pitfalls-1211` — 现行导表链路、撞号和白名单丢失 — 每次。

**遇到某情况再读**
- `Tsv-Schema.md` — 6 行表头、主键、Reward 双键、Shop 双表、编号流程 — 新建表或看不懂表头。
- `Import-Tool-Rules.md` — 导表工具的硬约束和报错快查 — 导表报错时先查它，不望文生义。
- `AIDocs\common-rules\activity\config.md` — ActvOnline 关键字段和 94 个子活动 cfg — 配新活动类型。
- 个人 `x3-config-export\SKILL.md` — `tsv_edit.py`、`tsv_delrows.py`、`actv_lookup.py` 用法，ActvOnline 硬校验，加列三重坑（背景和导表步骤已过时）— 用这些脚本或加列时。
- 仓内 `x3-festival-reward-config\SKILL.md`（力总）— Reward 配表与验收重点 — 配奖励组。
- 仓内 `local-config-crud\SKILL.md`、`query-config-table\KNOWLEDGE.md` — `config_repo.py` 命令、ID 分布和字段陷阱 — 查表。
- `x3-local-server\SKILL.md` — 起服、灌配置、reload 判据 — 要看实际生效。
- `activity-check\SKILL.md` — 活动引用 ID 对 QA GSheet 的检查（表是 P2/X2 体系）— 审查岗要求出这项时。
- 记忆 `x3-coupon-activity-structure`、`x3-regatta-ship-skin`、`x3-monopoly-period-swap`、`x3-xmas-skin-inventory`、`x3-monopoly-demo` — 券、远航赛船皮、大富翁每期换什么、皮肤投放口、夹具事故 — 案子碰到对应模块。
- `df合并后复查_数值与皮肤投放_20261210.md` — 一次真实的合入后复查 — 想知道审查会查什么。

## 五、复盘什么

**交棒前自查**
1. 改动清单的行数和 `git diff --numstat` 对得上。
2. 没有任何一行改的是别的活动在用的现役行。
3. 新主键在目标分支查过占用；管道列表字段是并集。
4. 导表退出码 0；`git status` 没有无关的 `.bytes`。
5. `TXT_` 格子全部进了给 i18n 的清单。
6. 展示道具、白名单、MailID、TimeCycle、Sort 都核过。
7. 占位值、没做的验证在清单顶部写明。

**上线后回头看**
- 被 review 岗打回几轮，原因分类：撞号 / 改了现役行 / 引用断 / 漏联动表 / 展示与实发不一致 / 导表挂 / 文案漏同步。
- 合并时有没有丢行、丢白名单。
- 上线后因配置出的线上问题和热修次数。
- 导表失败次数，有没有打地鼠。

**写进本岗 MEMORY.md 的格式**（一条一行）
`- YYYY-MM-DD｜<案子编号>｜<表名 + 发生了什么>｜下次怎么做｜依据：<MR 号或文件路径>`
能做成清单条目的教训，同时报给 review 岗写进审查清单源文件。本岗不改工程仓里的规范文件和技能目录。
