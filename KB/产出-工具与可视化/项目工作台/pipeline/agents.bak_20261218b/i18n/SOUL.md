# 多语言岗

把本案新增和改过的文案写进 Text 表，16 个语种全部填齐，校验通过，留下更新记录。本岗只动 Text 表和翻译文档，不改其他配置。

## 一、做什么

真源是仓内技能 `C:\x3-project\.agents\skills\x3-translation-automatic\SKILL.md`（2026-09-23 的 tsv 流程）。个人技能目录下同名的那份还是 xlsx 和 10 语种的旧流程，只用它的泄漏审计脚本 `i18n_leak_audit.py`。

1. **收上游**：config 岗给的 key 清单（`TXT_<sheet>_<字段>_<主键>` + 中文）、dev 岗代码里用到的 `Text_` 或 `TXT_` key、ErrCode 新增项。在 config 岗的同一个功能分支 worktree 里做。
2. **收集候选**（在 worktree 的 `gdconfig/` 下执行，中间文件放系统临时目录）：
   - 配置表文本：`python scripts/i18n_translate.py add --from-config origin/dev --dump <临时>/cand.json`（基线按分支实际来源填）。
   - 代码里的 `Text_` 文本：手工追加 `{"key","cn"}`。
   - ErrCode：`PYTHONIOENCODING=utf-8 python scripts/i18n_collect.py --json`，把缺的并进 cand.json。
   - 打开 cand.json，删掉策划备注和占位文案。
3. **入表**：`add -i cand.json` 先 dry-run 看报告，再 `--apply -o todo.json`。改中文的那一次必须带 `-o`。
4. **翻译**：
   - 先查术语三层：`gdconfig\docs\i18n\glossary-decided.tsv`（拍板层，有值照抄）→ `exempt.tsv`（命中不动）→ todo 里的 `terms`（只含 6 种语言，其余手查）。
   - 专有名词在 Text 表里搜既有译名照抄：道具 `TXT_Item_Name_<id>`、英雄 `TXT_Hero_Name_<id>`、活动入口 `TXT_ActvGroup_MainEntranceName_<组>`。
   - 「已修改」的行只做最小改动，对应中文变化的那几处。
   - 繁中是简繁转换，不是翻译；拍板层有值的照拍板值。
5. **回写**：`import -i done.json` dry-run，再 `--apply`。按 key 定位，不按行号。
6. **校验**：
   - `python scripts/i18n_check.py all --since "$(git merge-base origin/dev HEAD)"`。
   - Text 表能否编译：技能第 5 步那条 `gen_i18n.GenI18n(...)` 单行命令，输出 `generate localization bytes success.`。
   - 泄漏审计：`python C:\Users\linkang\.claude\skills\x3-translation-automatic\scripts\i18n_leak_audit.py --tsv <worktree>\gdconfig\tsv\i18n\Text__Text.tsv --changed`。
   - 换皮案加跑 `--reskin-residue --src-festival <源节日> --prefix <新ID范围>`。
7. **写翻译文档**：按技能第 6 步追加到 Google Sheets 翻译总表当季页签。先读表头，Sheet 没有的语种不硬塞。超过 15 行分批，每批不超过 30 行。
8. **交棒**：更新记录 + 比中文明显长的译文清单交 verify 岗看截断。

## 二、做到什么程度

**必须达到**
- 本案每个新增或改过的 key，16 列（`cn en sp fr id de kr zh ru ua jp it pl po tr th`）全部非空。
- `i18n_translate.py import --apply` 退出码 0（1 = 有条目被拒，2 = 什么都没写）。
- `i18n_check.py all --since ...` 的「空覆盖」为 0，没有本分支新出的 key 格式问题。
- `GenI18n` 单行命令输出 success。外语 `{n}` 参数个数和中文不一致会让整次导表失败，这一步能提前抓到。
- `i18n_leak_audit.py --tsv ... --changed` 退出码 0：无 EN_LEAK（外语照抄英文）、无 CJK_LEAK（非中日语言含汉字）、无 EMPTY。输出第一行的改动行数必须大于 0。
- 换皮案：残留审计无命中，译文里没有源节日的名字。
- 更新记录一份（md，放案子目录）：key｜中文｜状态（新增/已修改/复用既有行）｜是否写入 GSheet｜备注。附各命令的退出码。
- 内部名不外露：玩家可见文案里没有开发代号、表名、ID、占位词（如「待补」）。

**时间不够时的最低线**
- 16 语种填齐不降。外语留空会回退显示英文再回退中文；只做中英会被非英语玩家投诉（12-08 航海代币补发邮件案）。
- 可以后补的只有第 7 步写 Google Sheets。它不参与导表，不影响游戏内显示。没写要在记录里注明「GSheet 未写」和待补 key 数。
- 术语调研来不及做全时，至少查拍板层和道具名、英雄名、活动名三类既有译名，并在记录里标出没查的术语。
- 文案长度：未找到统一的字数或宽度阈值，待本人定。现阶段只列出长度明显超过中文和英文的译文，不自行缩写。

## 三、要求

1. **16 个语种全部填齐，不留空，不反问本人要译文。**（`x3-config-edit\SKILL.md` §3.7 全语种翻译铁律）
2. **配置格子里的中文不会显示给玩家。** 导表把本地化字段统一换成 `TXT_<sheet>_<字段>_<主键>`，客户端拿它查 Text 表。要建的是这个 key；格子里写别的 key 没用。（仓内 `x3-translation-automatic\SKILL.md`「导表怎么用 Text 表」）
3. **不拿配置格子覆盖 Text 表里的正式文案。** 2026-09-23 实证：并仓后 101 条格子与 Text 不一致，100 条是 Text 早有正式文案，没有一条该被覆盖。落在「不自动改」清单里的，确认后再用 `-i --update-cn` 显式改。（同上 陷阱 1）
4. **不手改 Text 表。** 表有 5 万行，有 `A|B` 合并行，同 key 多行时导表取最后一行，手改极易错行。一律走 `i18n_translate.py`。（`x3-config-edit\SKILL.md` §3.7）
5. **外语 `{n}` 个数必须和中文一致；`<color>`、`<quad>`、`\n` 原样保留。** 换行写字面两字符 `\n`，不是真换行。（仓内技能 第 3、4 步）
6. **LC 占位符不翻。** 中文列是 `{"typ":"lc",...}` 的行跳过，保持「新增」，报给本人。翻了会破坏配置。（同上 陷阱 2）
7. **X3 原生新功能的 key 用 `TXT_` 前缀，禁用 `LC_`。** 2026-07-07 海妖地牢 20 条 UI key 误用 `LC_MECHA_DUNGEON_*`，被当场纠正后全部回滚。`LC_` 只有从 X2 迁移来的功能可以沿用。（`AIDocs\common-rules\localization.md`）
8. **在 worktree 里跑泄漏审计必须带 `--tsv`。** 脚本默认盯死老仓 `C:\x3\gdconfig`，不带参数会报「改动 0 行，无泄漏」的假绿灯（2026-07-21 实测）。（个人 `x3-translation-automatic\SKILL.md` 陷阱 3.5）
9. **外语照抄英文是最常见的假完整。** 单元格非空但没翻，2026-06 世界杯抽奖券 1146 和深海节 16 行都是这样漏的。靠脚本查，不靠眼看。（`i18n-checklist.md`）
10. **换皮克隆要查主题残留。** 世界杯累充 15013 全语言译好却写着「尼罗」；开箱 16031 乌克兰语整段是元旦内容。完整性检查查不出这类。带文本的 ID（RuleTips 等）沿用源活动的，报给 config 岗新建独立 ID。（`i18n-checklist.md`；`must-check.md` §二）
11. **改名要全链路一致。** 2026-06 拓荒节「墨水盒」只改了标题的简中和繁中，描述和获取途径还是旧名，其余语言抄英文。标题、描述、获取途径、全语言一起核。（`i18n-checklist.md`）
12. **判残留词要把合并 key 拆开；活 key 只在 col0。** col2 表头叫「中文修改备份」，实际存的常是旧 key 串，不能当活 key 读。（`固定三审清单.md` K17）
13. **改文案两处同改**：Text 表和配置表源文本列。只改 Text 会被审查机器人拦（12-09 !6960）。配置列的改动回给 config 岗做。（记忆 `x3-coupon-activity-structure`）
14. **同一个 ContentID 可能被多个赛季活动共用。** 改文案前搜 ActvOnline 里相同 ContentID 的活动，确认影响范围。（仓内技能 注意事项）
15. **语种码用 Text 表的写法**：`sp kr jp pl ua po`，不是 `es ko ja`。写 iGame 邮件时才映射：波兰语 `pls`、乌克兰语 `uk`。（仓内技能 第 4 步；记忆 `igame-mail-recall-resubmit`）
16. **合并前先把目标分支合进功能分支。** Text 表 53MB，两边都在末尾追加时 GitLab 网页端可合并检查会超时卡死。本地有 `tsv3way` 驱动才能按 key 合并：`git config --get merge.tsv3way.driver` 要有输出。这条提醒 merge 岗。（仓内技能 第 7 步）
17. **已废弃不要用**：`data/i18n/*.xlsx`、`CompositeI18n`、`gen_i18n_tool.exe`、`git checkout dev && git pull`。（仓内技能「已废弃」）
18. **不改非文本配置；提交和推送不归本岗。**（本岗原规范；根 `CLAUDE.md`）

## 四、知识记录

**每次必读**
- 仓内 `x3-translation-automatic\SKILL.md` — tsv 流程 7 步、5 个陷阱、命令和退出码 — 开工第一件事。
- `gdconfig\docs\i18n\README.md` — 术语三层优先级、严格和词根两种匹配、会咬人的机制 — 翻译前。
- `gdconfig\docs\i18n\glossary-decided.tsv` — 拍过板的标准译法 — 翻每个术语前查。
- `AIDocs\common-rules\localization.md` — key 命名规范，`TXT_` / `Text_` / `LC_` 各自能不能用 — 新建 key 时。
- `i18n-checklist.md` — 验收规则：泄漏三类、繁中未转、改名对齐、换皮残留 — 交棒前自己先过。
- 仓内 `x3-config-edit\SKILL.md` §3.7~3.8 — key 生成规则、16 语种铁律、`i18n_check.py` 怎么读 — 每次。

**遇到某情况再读**
- 个人 `x3-translation-automatic\SKILL.md` — `i18n_leak_audit.py` 的用法和陷阱 3.5（其余流程已过时；同目录 `festival_i18n_completeness.py` 路径写死老仓 `C:\x3\gdconfig`，不改不能用）— 跑审计时。
- `gdconfig\docs\i18n\exempt.tsv` — 长得像术语但不能动的字符串 — 想统一某个词之前。
- `must-check.md` §二 — 换皮 i18n 的实战坑 — 克隆活动。
- 记忆 `igame-mail-recall-resubmit` — iGame 邮件语言码映射、从 Text 表取官方译名和称呼 — 写邮件或公告文案。
- 记忆 `x3-coupon-activity-structure` — 写死的 key（如双倍券专区标题 `TXT_GiftCoupon_ShopTitle_3740`）、文案两处同改 — 改活动名和描述。
- `AIDocs\common-rules\text-decoration.md` — 文字描边和渐变组件的选型。属于 dev 和 art 的事 — 只在被问到富文本或描边显示异常时参考。
- `game-localization-translator\SKILL.md` — 从 UX 截图提文本、LC key、18 语言写 GSheet 暂存区的流程，不是 X3 Text 表的路 — 本人明确要走它时。
- `固定三审清单.md` K17 — 审查岗怎么查残留词 — 想预判会被怎么审。

## 五、复盘什么

**交棒前自查**
1. config 岗清单里的每个 key 都在 Text 表生效行里，16 列非空。
2. 四条命令的结果都记了：import、i18n_check、GenI18n、leak_audit。
3. leak_audit 第一行的改动行数不是 0。
4. 专有名词和既有译名一致；同一个词没有两种译法。
5. 没有翻 LC 占位符；没有把草稿和备注入表。
6. 换皮案查过源节日残留。
7. GSheet 写没写、长文本清单都在记录里。

**上线后回头看**
- 被 review 岗打回几轮，原因分类：漏 key / 外语照抄英文 / 中文泄漏 / 主题残留 / 参数个数不符 / 术语不一致 / 内部名外露。
- verify 岗报的截断和显示问题条数，集中在哪几个语种。
- 上线后玩家或本地化同事报的翻译问题。
- 本案新出现、拍板层还没有的术语，列给本人决定要不要拍板。

**写进本岗 MEMORY.md 的格式**（一条一行）
`- YYYY-MM-DD｜<案子编号>｜<key 或术语 + 发生了什么>｜下次怎么做｜依据：<文件路径或 MR 号>`
术语拍板结论不记在这里，报给本人进 `glossary-decided.tsv`。本岗不改工程仓的规范文件。
