---
name: feedback-gsheet-write-rules
description: 往 GSheet 写东西的全部铁律一份清单——授权/备份/定位最后一行/禁 INSERT_ROWS/全列克隆/写后回读/字符转义/页签不存在静默 no-op/1011 i18n 表免备份/策划案格式（色值·列阶梯·分页签·OVERFLOW 不换行）
metadata:
  node_type: memory
  type: feedback
  modified: 2026-12-01T09:50:43.775Z
  merged_from:
    - feedback_gsheet_write_rules
    - feedback_gsheet_write_rules
    - feedback_gsheet_write_rules
    - feedback_gsheet_write_rules
    - feedback_gsheet_write_rules
    - feedback_gsheet_write_rules
    - feedback_gsheet_write_rules
  originSessionId: b8df6227-2ee2-4300-8ab7-b1e6c16aca7e
---

# GSheet 写入铁律（2026-09-23 七份 feedback 合并）

> 工具入口：`gsheet_utils`（`find_last_data_row()` / `ensure_grid()` / `update_range()` / `get_values()` / `add_tab()` / `list_tabs()` / `get_sheet_gid()` / `backup_tab`），见 `KB\运营skill\Skills-游戏配置\GSheet工具集.md`；X2/P2 活动写入脚本 `write_activity.py` 已内置 B1~B6 安全规则，手动写也必须遵守。X2 表 SheetID 一律 resolve，见 [[reference_x2_config_library]]。

## 一、授权与备份
- ☠ **必须等用户明确说「可以写 / 确认 / 写入」才动手**，上下文推断（如「这两个不用改」）不算授权；Auto 模式也一样——共享表写入不可逆。（write_safety）
- ☠ **备份必须在第一次写入之前**：`_bak_{日期}_{页签名}`（`_bak_` 前缀防被搜索工具优先选中）。Why：05-18~19 拓荒节备份在污染后才建，2121 的 21211001 丢失无法恢复。回滚=从 `_bak_` 页签复制回主页签，确认后删 backup。
- ✅ **例外：X2/P2 本地化表 1011（i18n，含 EVENT/METRO/MENU 等页签）改文案不备份**，直接改真源页签，不走 `backup_tab`/`duplicateSheet`。Why：用户 06-09 定；导表可回滚，且 1011 已 54 个页签，backup 页签会干扰 gsheet_query 默认选中页。**只限 1011**，2112/2013/2135 等仍先备份。
- ⚠️ 写用户的表前**先读回来比对一次**：多人/多会话同表，你上一轮写的随时可能被改过（09-02 同一天把大富翁页签覆盖了两次）。覆盖范围只能是自己上一次写的那段，文首标「以上内容未改动」。能写新页签就别往用户正在编辑的页签里插。（append_row_detect）

## 二、写前核对（配置表）
1. ☠ **确认目标页签名**：QA tab 与线上 tab 名不同（`activity_calendar_QA` vs `activity_calendar`），写前显式打印 tab 名确认是 QA。
2. **读表头行**：列数、列名、frozenRowCount。
3. ☠ **读参考行逐列全比**，不能只看显眼几列（占星节集卡册 1108 漏 FXDisplayKey，因为只比了前 4 个 DK 字段）。
4. ☠ **确认 SheetID 对应项目**：X2/P2 同编号表（如 1111）SheetID 不同（占星节误写进 P2 的 1111）。
5. **查目标 ID 是否已存在**，跳过已有行防重复写（2112 崩溃后重跑重复写入）。
6. ☠ **写入位置=同类 ID 段之后**，不是无脑追加表末尾（占星节 1111 的 11114017-19 被追加到 row 2188 而非 row 644 之后）。
7. **建新页签前先 `list_tabs()`**：用户常已建好同主题页签（周年已有 `X3-周卡(26周年庆自选周卡)` / `X3-扭蛋机(26周年庆转盘)` / `X3-星光BP(26周年庆集结基金)`），新建=造重复源（[[feedback_dont_deviate_from_user_prepared_assets]]）。

## 三、定位最后一行（最常翻车）
- ☠ **严禁用 `len(values)` / `get_values('A1:A400')` 返回长度当最后一行**：API 裁掉尾部空行，且表体 A 列空的行会让返回提前截断。09-02 周年寻宝页签实有 64 行，「连锁礼包」表体 A 列空（$4.99/$9.99 写在 B 列），只返回 41 行 ⇒ 从 44 行追加，压掉用户刚改的 44~64 行，只能靠版本记录恢复。
- ✅ 正确：遍历 ID 列 `max(i+1 for i, b in enumerate(all_b) if b and b[0].strip())`，统一用 `gsheet_utils.find_last_data_row()`；追加用户内容时读整块 `A1:H400` 从后往前找整行全空的最后一行，打印边界人工确认。`list_tabs` 第 3 字段是网格 rowCount，只能当上界。
- ⚠️ 2135 中间有空行再接旧数据时 fwcli 在空 ID 行解析失败 ⇒ 新增行 B 列 ID 必须连续。

## 四、写入方式
- ☠ **禁用 `values.append` + `INSERT_ROWS`**：会插到 API 判定的「表格边界」=表头后第一行，新行排到旧行前、ID 顺序颠倒（占星节 1107/1123、拓荒节 2121/2118/2115 均踩）；也禁 `append` + `OVERWRITE`（从头覆写）。
- ✅ 追加=两步：`batchUpdate → insertDimension`（0-based startIndex=last_data_row_index, endIndex=+N）→ `values.update` 写这 N 行。
- 各方式写后必验重点：insertDimension+update→前后行 ID 连续（行号算错会覆盖）；直接 values.update→行列位置（range 算错写串）。
- ☠ **克隆行必须全列**（读源行 A:AZ），截断会让 INT 列为空 fwcli 逐列报错（1365）；校验列数=表头列数，不足前补空列；新行要有 p2_title 空列。
- ☠ **A 列空值导致整行右移**：X2 部分表 A 列为空，append 会从 B 列开始写 ⇒ 关键写入用明确 range 的 values.update。
- ⚠️ 2013 表列数到 AE（A_INT_country_use_type 在 AE），写/查到 AD 会漏最后一列，必须显式补 0。
- ⚠️ 超长 JSON（>7000 字符）自动 fallback 逐 cell 写。
- ☠ **`update_range` 写不存在的页签＝静默 no-op**（09-03 实证）：`ensure_grid()` 只对已存在页签生效，页签不存在不报错不建表，脚本打印「已写入 101 行」纯属幻觉，回读 `[]`。建新页签必须先 `add_tab()`；`get_sheet_gid()` 返回 `None`=页签不存在铁证。

## 五、字符转义与工程坑
- ✅ **API 本身能通，别花时间验证连通性**（用户原话：「gsheet 这边肯定是能跑的，就是兼容问题比较多」）。测试重心放脏数据：带双引号的活动名、带撇号 `'s` 的英文 LC、带 `\n` 的描述、`=` 开头会被当公式执行；dryRun 比对「写入前 JSON」vs「写入后实际 cell」字符差异，不只看状态码。
- ⚠️ **单次 gws 写入 JSON body 超 ~5KB** 触发 `Argument list too long` / `ENAMETOOLONG` ⇒ 分批：≤500 短字符串 / ≤5 复杂行。参考 `C:/Users/linkang/skills/iap-sync-to-master/sync_iap.js`（5/批 9 列）、`backfill_note.js`（500/批 1 列）。
- ⚠️ **`tls handshake eof`** transient：读写都加指数退避重试 1→2→4→8→16s（5 次够覆盖 99%）；**stdout 含 error 不代表没写进去**。
- ⚠️ Windows bash 下 `--range "'sheet'!A1:B2"` 被 shell 错解析 ⇒ 写 `--range "sheet!A1:B2"`（不带内层单引号）。中文页签名 PowerShell 传参可能乱码 ⇒ 用 Python + Unicode escape。

## 六、删除与崩溃恢复
- ☠ **禁止按行号盲删**（删一行后续行号全偏移，拓荒节误删 IPO 行）⇒ 先读目标行内容确认 → **从后往前删**。
- ☠ 脚本报错/崩溃后**先验 GSheet 实际状态**再决定重跑（API 可能崩溃前已生效）。

## 七、写后必验
1. 行数：预期 N 行实际读回 N 行（拓荒节 2116 只写进 1 行，9 行丢失）。
2. 行顺序：写入行前后各 3 行 ID 递增、位置正确。
3. 列完整性：列数=表头列数，无空洞，末尾空列有占位。
4. 抽 1 行核关键 JSON 字段。
5. 换皮/替换场景：相关表全表搜旧 ID（如旧 recharge_actv）确认无残留。
- ✅ **一定 `get_values()` 回读**，别信脚本自己的成功打印。

## 八、策划案写进 GSheet 的格式
> 格式范本：`尼罗活动优化`（spreadsheetId=1Xp2dhL985Rnj7tYJIbhIPrkCbfcIQopULuhlqXIBzXg, gid=512364649）；结构金标准：推币机单服版（`1MJbuYbnPS-M092mImveO0UYyi-RAg7t9_LXu0Aouuzg`，9 个独立页签）、航海之路原版（5 个分页签）。
- ☠ **大纲按项目内部逻辑链写，禁清单填空**：付费断层在哪 → 原因 → 对应动作；章节能推导出下一章；每个设计动作有数据/行为链支撑（假设也要写依据）。
- ☠ **按关注点拆独立页签，绝不混页**（06-02 大富翁把「分页签+分列分层」压成单页签单列流水账，被指「很变态」整页返工）：`规则说明 / 数值设定 / 界面键值 / 美术需求 / 音效需求 / 配置表 / 打点 / 文案 / 验收`。
- ✅ **规则说明用列阶梯**：A=大节(一/二/三) → B=一级编号(3.1) → C=二级编号/功能点(3.1.1) → D=标注格 → E=正文 → F~=参数/事件矩阵（带表头行，真表格横铺，禁斜杠串）。
- ✅ **配置表 4-5 行横铺 schema**：行=类型(cs)/数据类型(int)/引用(Item·外表.字段)/中文字段/英文字段[/示例]，字段横向铺列；禁 `ID/IslandGroup/...` 斜杠串一格。
- ✅ [客户端处理]（粉 #FF99FF）/[配置说明]（米黄 #FCEBCC）用标注格分隔，别混进正文句子。
- ☠ **禁止给单元格设 WRAP 换行**（06-10 用户反馈，推翻早期「C 列起 WRAP」）：全表 OVERFLOW_CELL 溢出显示。
- 颜色常量（RGB 0-1）：GREEN r0.557 g0.878 b0.522（#8EE085，大标题行）/ ORANGE r1 g0.6 b0（#FF9900，需程序/有实质变动）/ LBLUE r0.988 g0.898 b0.804（记为 #CFE2FF，仅换美术/改配置）/ GRAY r0.851 g0.851 b0.851（#D9D9D9，纯复用不变）/ PEACH r0.99 g0.90 b0.80（#FCEBCC，配置说明）/ PINK r1 g0.6 b1（#FF99FF，客户端处理）/ TABLE_HEADER_BG r0.85 g0.9 b0.95（内嵌表头）。⚠️ LBLUE 的 RGB 与 hex 不一致（RGB 实为米色），沿用原脚本值，改前与用户确认。
- 字号：大标题（付费深度提升思路/活动排期/模块名）18 粗 GREEN；二级标题（一、设计目标）11 粗白底；内嵌表头 10 粗 TABLE_HEADER_BG；小计行 10 粗；正文 10；默认全表 10 号。
- 列宽 px：A160（一级标题/模块名）B90（标注格）C320（正文）D120 E100 F240（依据长文本）G80 H80；大标题行高 42，正文 21。
- 颜色语义：排期表 C 列 需程序=ORANGE / 换美术=LBLUE / 不变=GRAY；投放情况 D 列 有变动=ORANGE / 轻微=LBLUE / 不变=白。
- 内容模板：大标题「付费深度提升思路」（1、现有模块优化 1）具体动作；2、无显投放新增）→「付费深度增量预估」表（模块|现状ARPU|预测ARPU|增量|提升幅度|依据）→「{节日}-活动排期总览」（活动开启 list 表：活动|排期|功能开发量评估(颜色)|活动ID；开启范围表：模块|解锁条件|配置表）→「{节日}-各投放情况」表（类型|名称|定价|调整(颜色)|说明）→「{模块名}」分模块详细设计（一、设计目标 1.1 核心目的；二、活动情况 2.1 活动开启 2.1.1/2/3；2.2 功能点 [配置说明]/[客户端处理]；数值配置表）。
- ☠ **写完 Double-Check，claim 完成前不跳**：①对照格式 checklist（大标题绿底 18 粗 / 二级 11 粗 / 表头浅蓝灰粗 / 排期 C 列与投放 D 列颜色语义 / 配置说明米黄 / 客户端处理粉紫 / 小计粗 / 列宽 / 行高 / 默认 10 号 / OVERFLOW）+ 结构规范 4 条 ②读回关键页签单元格，确认列阶梯/横铺真落对列（不是全挤 A 或 C 列）③存疑派 sub-agent 对照推币机/航海之路范本独立审，要「哪儿挤/哪儿混+重构蓝图」④三步过了再说完成。Why：06-02 大富翁第一版没自查直接交，整页返工。

## 九、改表 / 过审策划案提速纪律（06-03 大富翁过审复盘：慢的大头是可避免的浪费）
- **GSheet 读写一律复用 `C:\ADHD_agent\scripts\gsheet_utils.py`，别现写脚本**——现写会重踩 batchGet 崩 / 控制台乱码 / gws.cmd 角括号，每次试错好几轮。(原 sheet_edit_review_efficiency)
- ☠ **改单元格按内容定位（`gs.find_row_by_value`），别手算行号**：大富翁验收 B16/B17 手算错位，覆盖了珍珠贝 #14、漏改等级变色 #15，靠全量复查才抓回。(原 sheet_edit_review_efficiency)
- **删/改老机制前先全表 grep 删除链关键词**（升级/等级/经验/神秘宝藏…），残留点一次列全批量改；别改一处发现一处（那次分了三批才扫干净）。(原 sheet_edit_review_efficiency)
- **派 task-checker 提速**：①把已 dump 好的全量内容文件路径喂它，省它读 sheet 的往返；②prompt 写明「最后一条消息只输出 JSON、那条里不要再调任何工具」，否则卡在中间工具调用、输出崩了要重跑（那次白费 ~3min）。(原 sheet_edit_review_efficiency)

## 已作废说法（防回潮）
- 「策划案 C 列起设 `wrapStrategy: WRAP`」→ 现行全表 OVERFLOW（06-10 用户反馈）。
- 「写入方式不限，append INSERT_ROWS 也行只要写后验」（config_write_checklist）→ 现行禁用 INSERT_ROWS，只用 insertDimension + values.update（append_order / write_safety 两份一致）。

相关：`KB\运营skill\Skills-游戏配置\GSheet工具集.md` · [[feedback_ask_before_modifying_user_content]] · [[feedback_check_live_status_before_reporting]] · [[x2-config-library]]
