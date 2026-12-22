---
name: x3-config-edit
description: >-
  X3 配置表查表 + 编辑流程（dev 分支日常）。两种场景：
  (1) 查表/读表/理解表结构 → 直接读 tsv，不进改表流程；
  (2) 改表/刷表/调数值 → 读 tsv 了解 → **改 tsv**（绝不改 xlsx）→ 自校验 → 总结 → 提交推送 → 询问导表。
  当用户说"配表"、"改表"、"编辑配置"、"改配置"、"改 xxx 表"、"加一行"、"调数值"、"调参"、
  "改奖励"、"改活动"、"加 Item"、"改字段"、"修配置"、"配置改一下"、"查表"、"看看 xxx 表"、
  "xxx 字段什么意思"、"读一下 xxx 表"等时触发。
  即使用户只是说"帮我改一下 ActvLogin 第 5 天的奖励"、"把 Hero 1001 的攻击力调到 500"、
  "Pack 表加一个新礼包"、"看下 Reward 240001 是什么"，也应主动使用此技能。
  ⚠️ xlsx 工作流**已废弃**：data/*.xlsx 已不在 git 跟踪（仅工作树本地视图），需要时由
  scripts/sync_xlsx_tsv.py 手动从 tsv 单向重建（**自动重建已下线**：commit/merge/checkout
  都不再触发）。用户要求"改 xlsx"时强警告：xlsx 改动不会进 git 也不会进导表二进制，
  请改 tsv；待用户确认后再动手改 tsv。
---

# X3 配置表技能（查 + 改）

> 同目录文件：
> - `config_primer.md` —— **认知模型 + 共享铁律 + 初次读表协议**（陌生表必读）
> - `config_mapping.md` —— **表→模块映射 + 互相引用关系**（每次触发先读）
> - `reward_and_item.md` —— Reward 表结构 + 自定义 JSON 类型 + 常用 Item ID
> - `batch_change_workflow.md` —— 批量改动的 pending + changelog 工作流

---

## 0. 触发后第一动作（强制顺序）

0. **环境自检（小学生都能合不丢东西的核心防线）**：先确认本机 hooks + tsv3way merge driver 已注册，没装就直接装：
   ```bash
   git config --get core.hooksPath              # 期望: git-hooks
   git config --get merge.tsv3way.driver        # 期望: 含 tsv_merge_pro.py
   ```
   - 任一项缺失 → **直接执行** `setup.bat`（Windows）/ `./setup.sh`（Linux/macOS），等价于 `python scripts/install_hooks.py`
   - 缺 driver 时 merge tsv 会走 git 默认 line-merge，同一行不同 cell 改动会冲突，agent 选边可能丢数据
1. **翻译口头称呼**：Read `config_mapping.md` 的"**零、口头称呼速查**"小节，看用户请求里的中文短语（如"海妖"、"大收藏家"、"挑战红包"、"破冰礼包"）能否对应到正式表名。
   - **命中**：在回话里点明"你说的 '<口头名>' 指的是 `<正式表>` 表的 `<sheet>` 吧？"，让用户确认，避免词汇不对齐
   - **未命中**：用 `git log --all --oneline | grep "<关键词>"` 看历史 commit 里有没有提，找正式表名
2. **识别场景**：用户是要**查表**还是**改表**？（判定见下方"场景识别"）
3. **判断权重**：轻量查 / 轻量改 / 标准改 / 批量改？（见下方"任务权重"）
4. **检查改 xlsx**：用户是否明确要改 xlsx？是 → 发警告 + 询问转 tsv（见下方"阻 xlsx 话术"）
5. **加载子文件**：按权重对应的加载协议读必要的子文件
6. 按对应流程推进

> **改名陷阱**：用户可能用旧名（"机甲"已改"海妖"、"集卡册"已改"海域藏品"、"连锁礼包"已改"海妖提升礼包"）。命中旧名时主动告知"现在叫 XX，配置表英文字段名仍是 YY"，让用户认知同步。

---

## 1. 场景识别

| 用户意图 | 典型表述 | 场景 |
|---|---|---|
| 查看表结构/字段 | "XX 表有哪些字段"、"看看 Reward 表"、"这个字段什么意思" | **查表** |
| 查询数据/验证 ID | "帮我查一下 ID 240001 是什么"、"读一下 Hero 表" | **查表** |
| 理解引用关系 | "这个字段引用的是哪张表"、"活动模块有哪些表" | **查表** |
| 修改配置 | "改一下 ActvLogin 第 5 天奖励"、"加一个新礼包"、"调数值" | **改表** |
| 同步/更新 | "同步 Hero 属性"、"更新 Pack 表" | **改表** |
| 修复/结构损坏 | "只改了 tsv"、"xlsx 不一致"、"mismatch"、"列丢了"、"修复配置提交" | **修复**（→ §10） |

---

## 2. 任务权重 + 加载协议

| 权重 | 触发信号 | 必读子文件 | 流程 |
|---|---|---|---|
| **轻量查** | "查一下"/"看看"/"什么值" + 单字段或单 ID | `config_mapping.md`（找表所属模块） | 直接 `head`/`grep`/`query_table.py` 输出结果 |
| **轻量改** | "改一下"/"修一下"/"调成" + 明确表+ID+字段+新值，≤3 行改动 | `config_mapping.md` + `config_primer.md`（核心铁律） | 6 步流程但跳过"批量改动 pending"部分 |
| **标准改** | "新增 1~5 条"/"加一个 XX"/单表新增 | `config_mapping.md` + `config_primer.md` + 涉及奖励时 + `reward_and_item.md` | 完整 6 步流程 |
| **批量改** | "批量 N 个"/"调序"/"跨多表联动"/"版本兼容" | 全部子文件 + `batch_change_workflow.md` | 6 步流程 + pending |
| **结构修复** | "mismatch"/"只改了 tsv"/"列丢了"/"xlsx 不一致"/"修复提交" | `config_mapping.md` + `config_primer.md` | §10 结构修复流程 |

**铁律**：陌生表（用户/AI 此次会话第一次接触的表）触发时，**必须额外读 `config_primer.md`** 的"初次读表协议"，无论权重。

---

## 3. 阻 xlsx 话术（强警告 + 询问）

用户说"改 xlsx"、"打开 data/X.xlsx 改 Y"、"在 Excel 里加一行"等明确要求动 xlsx 的情况：

**输出标准话术**（按实际情况填空）：

```
⚠️ xlsx 工作流已废弃，改 xlsx **不会生效**。

现状：
  • data/**/*.xlsx 已加入 .gitignore，xlsx 改动不会进 git、不会进导表二进制
  • xlsx 是只读视图，需要刷新时手动跑 `python scripts/sync_xlsx_tsv.py --from-tsv --all`（自动重建已下线）
  • 实际权威数据源：tsv/<TableName>__<SheetName>.tsv（每个 sheet 一个文件）

推荐改 tsv：
  • 你要改的表：tsv/<TableName>__<SheetName>.tsv
  • 直接编辑文本，diff 清晰，AI 校验更准
  • commit 不再自动重建 xlsx，需要看 xlsx 视图时手动跑 sync_xlsx_tsv.py --from-tsv

是否改对应 tsv？（推荐 ✅）
```

**等待用户回答**：
- 同意改 tsv → 走标准流程
- 坚持改 xlsx → 二次确认"xlsx 改动不会进 git 也不会进导表二进制，下次手动跑 sync_xlsx_tsv.py --from-tsv 时会用 tsv 重建覆盖你的 xlsx 改动，你确认还要改 xlsx 吗？"；再坚持才动手，且改完后必须立刻跑 `python scripts/sync_xlsx_tsv.py --from-xlsx --files data/<file>.xlsx` 把改动应急回写到 tsv（否则改动会丢）

---

## 4. ⛔ 通用铁律（NEVER）

| 禁止行为 | 原因 |
|---|---|
| 直接编辑 `data/*.xlsx` | xlsx 工作流**已废弃** —— xlsx 已 .gitignore，改动不进 git 也不进导表二进制；改 tsv 才有效 |
| 不读 `config_mapping.md` 就开始改 | 改前必须知道有哪些跨表引用，否则会漏改外键/联动表 |
| 改完不做基本校验就 commit | 至少跑 tsv 列数一致性检查（详见 §3.2）；改了外键还要跑 `xref_scan_full.py`；不阻断但会发钉钉 |
| 用 tsv 行号 / Excel 行号定位数据 | **必须按 ID 定位**——tsv 行号易变（增删行会漂移），ID 才稳定。详见 `config_primer.md` "行定位铁律" |
| 修改既有 ID（不只是值，而是 ID 本身） | 所有引用该 ID 的表 / 存档 / 服务端数据会失效，**不可回滚**；除非用户明确要求并二次确认，否则一律拒绝 |
| 误把 `#` 开头的 sheet（如 `#工人备注`、`#Sheet1`、`#废弃`）当数据表改 | `#` 开头按约定不导出 / 是注释 sheet |
| 没确认就一次性大批量改多张表 | 改前先列变更清单等用户确认（"流程第 4 步：总结"） |
| 凭手感/猜测填字段值（尤其枚举类字段） | 必须从该表已有数据中归纳合法值；不确定时留空询问用户 |
| 改了带 **TXT_** 前缀的列（行 5 列名以 `TXT_` 开头）但没同步 Text 表 | 这种列存的是 Text 表 key（即便行 2 ref 列为空），客户端按 key 取多语言；改完必须在 Text 表加/改/删对应 `TXT_{表名}_{字段名}_{行ID}` 条目，否则其他语言客户端缺翻译 |
| 改 Text 表只填用户给的那一种语言 / 留空其他语种 | Text 表 16 个语种列（cn/en/sp/fr/id/de/kr/zh/ru/ua/jp/it/pl/po/tr/th）**必须全部填齐**。用户不论给一种还是几种，AI 都自行翻译补齐其余 15 个语种，不留空也不反问用户。详见 §3.7"全语种翻译铁律" |
| **`ConstConfig__ConstCfg.tsv` 在中间插入新行** | 客户端热更按行序索引，中间插入会让下游 key 全部错位、热更报错。**新增 key 一律追加到文件末尾**，删/改现有行不受影响 |

---

## 5. 标准 6 步流程

### 第 1 步：读表了解情况

**A. 查 mapping 定位**：Read `config_mapping.md`，找：
1. 目标表在哪个功能模块
2. 主键列
3. 与哪些表互相引用（外键）

**B. 看实际表头 + 数据**（陌生表必走"初次读表 5 步"，详见 `config_primer.md`）：

```bash
# 看 tsv 表头（前 6 行 = domains/types/refs/desc_cn/name_cn/name_en）
head -n 6 tsv/<Table>__<Sheet>.tsv

# 看某 ID 附近的数据
grep -n "^<ID>" tsv/<Table>__<Sheet>.tsv

# 表头里跨行字符串很常见——必要时用 csv 模块解析
python -c "import csv; rows = list(csv.reader(open('tsv/X__Y.tsv', encoding='utf-8'), delimiter='\t'))"
```

或用 query_table.py（读 tsv，结构化输出）：

```bash
python Tools/query_table.py schema <TableName>            # 看表 schema
python Tools/query_table.py query <TableName> ID=<n>      # 查某行
python Tools/query_table.py search <关键词>               # 全表内容搜索
```

**C. 看跨表引用**（基于行 2 = `TargetSheet` 或 `TargetSheet.Column`）：

```bash
sed -n '3p' tsv/<Table>__<Sheet>.tsv | tr '\t' '\n' | cat -n | grep -v "^.*$\t$"
```

### 第 2 步：改 tsv（不是 xlsx）

确定目标 tsv 路径 `tsv/<Table>__<Sheet>.tsv`。

**操作要点**：
- 字段分隔符是 **TAB（`\t`）**，备注行（行 3-4）可能含跨行字符串（CSV 引号转义）
- Python `csv.writer` 写回 TSV 时使用 `lineterminator='\n'` 确保 LF 行尾：
  ```python
  with open(path, 'w', encoding='utf-8', newline='') as f:
      writer = csv.writer(f, delimiter='\t', quoting=csv.QUOTE_MINIMAL, lineterminator='\n')
  ```
- 数据从**第 7 行开始**（前 6 行是表头）
- **追加行**：注意 ID 连续性（部分表要求组内连续，详见 `config_primer.md` "ID 编排规则"）；Reward 表新增子项还要给一个组内唯一的 `DisplayOrder`
- **改值**：定位行后改对应列即可
- **删行**：直接删整行
- **自定义类型字段**（行 1 类型形如 `CXxx`）：单元格存 JSON 字符串，schema 在 `data/custom_types.json`，详见 `reward_and_item.md`
- **数组字段**（`int[]` / `string[]`）：用 `|` 分隔，少量场景用 `,`
- **奖励字段**：Reward 表逻辑参见 `reward_and_item.md`（A 列 ID ≠ RewardID）

**行定位铁律**：所有编辑必须先按 ID grep 到行号，再改；**不要凭记忆缓存行号**——一旦增删行，缓存行号会错位，写错行。

### 第 3 步：自我校验

改完 tsv 后逐项跑：

> **改前预判**：扫一遍本次改动涉及的列，行 5 列名以 `TXT_` 开头的（如 `TXT_定制任务描述`/`TXT_任务名`）= Text 表 key。即便行 2 ref 列空着也算。改完必须做 3.7 Text 表同步，否则其他语言客户端会缺翻译——这是高频漏点。

**3.1 一致性（xlsx 自动重建已下线；无需任何 xlsx vs tsv 校验）**

改 tsv 后 commit 不再触发任何自动重建——xlsx 已 .gitignore，commit 本身不需要它。
**需要刷新 xlsx 工作树视图时手动跑**：`python scripts/sync_xlsx_tsv.py --from-tsv --all`（全量约 2 分钟，或 `--files tsv/<f>__<s>.tsv` 单表）。

> xlsx 工作流已下线 —— `--check` / `--soft-check` 已 deprecated，导表/pre-push/CI
> 均不再做任何 xlsx vs tsv 一致性校验。tsv 是唯一权威源头。

**3.2 tsv 完整性（必跑）**

改 tsv 最容易踩的坑：**误删/误加一个 TAB 整行串列**——所有列向左/右偏移，跨表引用全乱、字段类型错配，但 git diff 看上去只是"几行变了"，肉眼极难发现。下面 3 项必跑。

**3.2.1 列数一致性**（每行 TAB 数必须等于表头）：

```bash
python -c "
import csv, sys
path = 'tsv/<File>__<Sheet>.tsv'
rows = list(csv.reader(open(path, encoding='utf-8'), delimiter='\t', quotechar='\"'))
expected = len(rows[0])
bad = [(i+1, len(r)) for i, r in enumerate(rows) if len(r) != expected]
if bad:
    print(f'❌ 列数不一致（期望 {expected}）：{bad[:10]}'); sys.exit(1)
print(f'✅ 列数 OK: {len(rows)} 行 × {expected} 列')
"
```

> 用 csv 模块解析（处理 `\"...\"` 跨行引号），不要用 `awk -F'\\t'` 简单算 NF——会把跨行备注行误判。

**3.2.2 行数核对**（改后总行数符合预期）：

```bash
wc -l tsv/<File>__<Sheet>.tsv
# AI 心里记账：原 X 行 + 新增 N - 删除 M = 期望 X+N-M 行
# 实际行数 ≠ 期望 → 漏改 / 多改 / 误删 / 误加
git diff --stat tsv/ data/   # 直观看增删数
```

**3.2.3 文件大小变化合理**（无异常暴增/暴减）：

```bash
ls -l tsv/<File>__<Sheet>.tsv
# 改单值：变化 < 百字节
# 增删行：变化与改动规模成正比（每行约 100-500 字节）
# 异常暴增/暴减（×2、腰斩）→ 文件可能被 corrupted / 编码错乱 / 误覆盖
```

**3.2.4 列结构未动**（schema 变更检测）：

```bash
python scripts/pre_push_check.py --dry-run
```
列增删告警时停下来确认（除非用户明确要求改 schema）。

**3.3 跨表引用（按是否改了外键列）**
```bash
python scripts/xref_scan_full.py
# 看 xref_errors_report.tsv，只关心本次改动涉及的表
```

**3.4 字段类型自校验**
- `int` 列填整数、`int[]` 用 `|` 分隔、`CXxx` 是合法 JSON 且符合 `data/custom_types.json`
- 文本字段（`TXT_xxx`）不在本技能范围，走 `x3-translation-automatic`

**3.5 ID 连续性 + Reward DisplayOrder 唯一性**
```bash
awk -F'\t' 'NR>6 {print $1}' tsv/<Table>__<Sheet>.tsv | head -50
# 看是否升序连续；Reward 表同 RewardID 内 A 列必须连续（内部兜底约束），跳号报 "rewardID:X ID不连续"
# Reward 表额外校验：同 RewardID 内 DisplayOrder 唯一，撞车报 "rewardID:X DisplayOrder 重复"
# 注：Reward 表组内显示顺序由 DisplayOrder（末列）决定，不再看 A 列
```

**3.6 关联表是否需要同步改**

按 mapping 里"互相引用"，确认是否要联动改其他表。**列出疑问跟用户确认**，不擅自牵动。

**3.7 Text 表同步（改了 `TXT_*` 前缀列时必跑）**

- **判定**：行 5 列名以 `TXT_` 开头（如 `TXT_定制任务描述`、`TXT_任务名`）= 该列存的是 Text 表 key
- **隐式 key 规则**：单元格里填的不一定是显式 `TXT_xxx` 字符串，**也可能是裸文本**（如 `疯狂夺宝总动员中积分达到{0}`）——客户端按约定生成 `TXT_{表名}_{字段名}_{行ID}` 这个 key 去 Text 表查翻译。所以**裸文本也要在 Text 表建对应 key**，否则只有中文客户端能看到

- 🔴 **全语种翻译铁律（最高优先级，违反 = 上线后非中文区玩家看到乱码/英文兜底）**：
  - **Text 表有 16 列翻译**：`cn / en / sp / fr / id / de / kr / zh / ru / ua / jp / it / pl / po / tr / th`
  - 用户即使只给一种语言文案（最常见：只给中文 / 只给英文），AI 也必须**自行翻译并填齐 16 个语种**，不允许留空、不允许只填用户给的那一种
  - 用户原文是哪种语言不重要——重要的是 16 列都要有合理翻译；AI 直接产出，不要反问用户
  - 翻译要求：尊重游戏术语统一（先 grep 同活动名 / 同 TaskType 模板的已有翻译参考用词），保留占位符 `{0}` `{1}` 不动，保留富文本标签（如 `<color=...>` `\n` 等）原样
  - **唯一例外**：用户**显式**说"我只想改这一种语言，其他保持原值"——这时才允许部分语种改动，且要在总结里告知用户其他语种保持原值

- **操作**：
  - **加行 / 改值**：在 `tsv/i18n/Text__Text.tsv` 追加或更新对应 key 行，**16 个语言列全部填齐**。多个行共用同一文案时用 `|` 合并 key（如 `TXT_ActvTask_CustomTaskText_621201|TXT_ActvTask_CustomTaskText_621202`）
  - **删行**：删 Text 表对应 key 行
  - **参考已有翻译**：grep 同活动名（如"疯狂夺宝总动员"）或同 TaskType 模板（如 `TXT_TaskType_EventTxt_1412`），保持术语统一
- **校验**：xlsx vs tsv 一致性校验已下线，无需手动跑；xlsx 视图刷新也已改为手动入口（需要时跑 `python scripts/sync_xlsx_tsv.py --from-tsv --files tsv/i18n/Text__Text.tsv`）

**3.8 i18n key 格式 + 跨表引用校验（改了 Text 表 或 任何 TXT_ 列时必跑）**

```bash
python scripts/i18n_check.py all              # 三类问题全列：keys 格式 / explicit refs / implicit refs
python scripts/i18n_check.py all --no-implicit  # 跳过裸文本隐式 key 噪音（与 pre-push 一致的口径）
```

校验内容：
- **校验 1（keys）**：`tsv/i18n/Text__Text.tsv` 的 A 列 key 必须匹配 `^TXT_[A-Za-z0-9_]+$` 或 `^Text_[A-Za-z0-9_]+$`。LC_/lc_/无前缀都算不合法。`|` 合并多 key 独立校验。
- **校验 2（refs）**：tsv 行 4 中文字段名以 `TXT_` 开头的列里，单元格期望对应 Text 表 key：
  - **显式 key**（`TXT_/Text_/LC_/lc_` 开头）：直接查 Text 表是否存在 → 找不到 = 真 bug
  - **隐式 key**（裸文本）：查 `TXT_<sheet>_<en_field>_<row_id>` → X3 i18n 工具对同文本做 dedup（如 Research 表 8 个等级共享 1 个 ResearchName key），多数找不到不算 bug，仅作 INFO

`# 开头的注释/草稿 sheet` 自动跳过。

**Baseline allowlist**：`scripts/.i18n_key_allowlist.txt` 是 git 跟踪的"已知不合法 key 清单"，跑校验时默认跳过这些；只报新增。如果策划修了 Text 表删/改了某个 baseline 内的 key，重新生成：

```bash
python scripts/i18n_check.py keys --emit-allowlist > scripts/.i18n_key_allowlist.txt
```

不阻塞、不自动修改。pre-push hook 也会跑同样校验（带 allowlist + `--no-implicit`），有问题发钉钉。

### 第 4 步：给用户总结改动

```
📝 改动总结

涉及表：
  • tsv/<File1>.tsv（<Module>）：<操作摘要>
  • tsv/<File2>.tsv（<Module>）：<操作摘要>

详细 diff：
  [关键改动]

校验结果：
  ✅ tsv 列数一致性：N 行 × M 列均匀（无 TAB 串列）
  ✅ tsv 行数核对：原 X → 现 Y（增 a 减 b，符合预期）
  ✅ 文件大小变化：±P 字节（合理范围）
  ✅ pre_push_check.py --dry-run：列结构无变化
  ✅ xref（若跑了）：无新增错误
  ✅ ID 连续性：OK
  ✅ i18n_check.py all --no-implicit：keys 格式 + 显式 refs OK
  ℹ️ xlsx 视图：自动重建已下线（xlsx 已 .gitignore 不进 git）；需要刷新时手动跑 `python scripts/sync_xlsx_tsv.py --from-tsv --all`
  ⚠️ <如有发现的问题或需要用户确认的点>

跨表影响（来自 mapping）：
  • <列出可能受影响的相关表，如果有>

确认无误后我将 commit 并 push。
```

**等待用户确认** —— 涉及 ID 顺移、多表联动改动，必须显式 OK 才 commit。

### 第 5 步：提交并推送

```bash
cat > /tmp/cm.txt <<'EOF'
<简短中文标题，<50 字>

<描述：做了什么 + 为什么；多表时列出主要 ID / 表名>
EOF

git add tsv/<files>                  # 只 add tsv；xlsx 已 .gitignore 不进 git
git commit -F /tmp/cm.txt            # commit 不再触发 xlsx 自动重建；如需刷新视图手动跑 sync_xlsx_tsv.py
git push
```

> Windows 中文 commit **必须用 `-F`**（避免 GBK 乱码）。

**push 后自动触发**：
- `pre-push` hook → `pre_push_check.py`：列结构变更检测，钉钉
- 异步触发 `xref_check_push.py`：跨表引用，钉钉
- 不阻塞 push，有告警发钉钉

### 第 6 步：提醒导表（改动生效的必经步骤）

tsv 是数据源，**改动必须经导表（tsv → ProtoGen 二进制）并同步产物，才会对客户端/服务端生效**；commit/push 本身不会让任何环境生效。推荐本地导表（流程、客户端工程路径解析、独立仓库时的分支一致性校验见 `scripts/x3_skill_download.md`）：

```
✅ 已 push 到 dev。

⚠️ 配置改动需要导表才会生效。是否现在本地导表？
  • 本地生效（推荐）：local_reload.bat —— 导表 + 生成 C# + 拷贝客户端（设 QA_DATA 时同步本地服务端）
  • 仅自检产物：Tools/table_exporter/export_table.bat —— 验证 tsv → ProtoGen 能正常生成

如果导表由流水线/他人统一执行，本地可只跑 export_table.bat 自检
（改了列结构 / custom_types.json 时强烈建议自检）。
```

> 用户选本地生效路径时，先按 `scripts/x3_skill_download.md`「三、客户端工程路径与分支一致性校验」
> 判定部署形态：submodule 形态相对路径固定 `../client`；独立仓库形态需用户指定路径，
> 且**必须校验 gdconfig 与客户端工程分支名一致，不一致先提醒用户**。

---

## 6. 共建流程（模块没有专属手册时）

X3 当前还没有按模块拆分的"专属手册"（如 X2 有 hero-flow / task-manual 等）。当用户的改动属于**反复出现的高频模块**（如 KvK 赛季配置、Pack 礼包新增、活动调度新增）时，可以走共建流程沉淀手册。

### 4 问澄清

```
当前【<模块名>】没有专属手册。要不要把这次改动作为模板沉淀成手册？
（4 个信息点确认后会生成手册草案）：

1. 本次要改的核心功能是什么？
2. 涉及哪几张表 / 哪几个 sheet？（请列出文件名 + sheet 名）
3. 是"修改现有配置"还是"新增配置"？
4. 是否涉及版本兼容（老版本玩家也要看到）？
```

### 共建产出

拿到答案后产出：
1. **模块手册草案**：`.claude/skills/x3-config-edit/<module>_flow.md`，结构参考 `reward_and_item.md`
2. **关键 ID/字段速查**（10-20 条）
3. **避坑项**（至少 1 条）
4. **本 SKILL.md 子文件列表加一行**指向新手册

**沉淀完成标志**：用户回复"草案确认"，后续同类需求直接读该手册。

---

## 7. 校验项速查表

| 工具 | 命令 | 用途 | 何时跑 |
|---|---|---|---|
| 合并冲突一键解决 | `python scripts/auto_resolve_xlsx_deletion.py` | 自动 git rm xlsx modify/delete 冲突 | 合并 dev 时遇到 xlsx 冲突 |
| **列数一致** | csv 模块逐行算 NF（见 3.2.1） | 每行 TAB 数 = 表头数（防串列） | **每次改完必跑** |
| **行数核对** | `wc -l` + `git diff --stat` | 增删行符合预期 | 每次改完 |
| **文件大小** | `ls -l` | 大小变化合理（无暴增暴减） | 每次改完 |
| 列结构 | `python scripts/pre_push_check.py --dry-run` | 检测 tsv 列增删 schema 变化 | 每次改完 |
| 跨表引用 | `python scripts/xref_scan_full.py` | 全量外键扫描（读 tsv） | 改了外键列时 |
| 字段查表 | `python Tools/query_table.py schema/query/search` | 查 schema / 行 / 搜索（读 tsv） | 读表阶段 |
| **TXT_\* 同步** | grep `tsv/i18n/Text__Text.tsv` + 追加/更新合并 key 行 | 改了行 5 列名带 `TXT_` 前缀的列时同步 Text 表 | **每次改完必跑（高频漏点）** |
| 应急 xlsx→tsv 回写 | `python scripts/sync_xlsx_tsv.py --from-xlsx --files data/X.xlsx` | 把误改的 xlsx 一次性回写 tsv | 仅救场（xlsx 工作流已废弃） |
| 导表 | `Tools/table_exporter/export_table.bat` | tsv → ProtoGen 二进制（**改动生效必经**） | 第 6 步 |

---

## 8. 常见坑（来自既往 incident）

| 现象 | 原因 | 修复 |
|---|---|---|
| 合并 dev 遇 xlsx modify/delete 冲突 | 基于老 dev 的分支首次 merge dev 的过渡期事件 | 跑 `python scripts/auto_resolve_xlsx_deletion.py` 一键 git rm 接受 deletion → `git commit` 完成 merge |
| 导表报 `rewardID:X ID不连续` | 同 RewardID 内 A 列 ID 不连续（内部兜底约束） | 把该组 A 列改成连续段；可整段搬到表尾空闲号（外部按 RewardID 引用，A 列变了不影响） |
| 导表报 `rewardID:X DisplayOrder 重复` | 同 RewardID 组内 DisplayOrder 撞车 | 改任一冲突行的 DisplayOrder 到组内未用过的值 |
| `KeyError: '<某表>'` 在 ExportTable | 强行只导单表 | 导表设计为全量；跑完整 `export_table.bat` |
| 改 xlsx 之后改动没生效 | xlsx 已 .gitignore + 工作流废弃 | 改 tsv 而非 xlsx；应急：`sync_xlsx_tsv.py --from-xlsx --files data/X.xlsx` 一次性回写 tsv |
| `git commit -m "中文"` 乱码 | Windows GBK 编码 | 用 `git commit -F file` 或 git bash |
| 改完 Reward 后引用方还显示旧奖励 | 引用方填的是 RewardID（包 ID），不是 A 列 ID | 看 `reward_and_item.md` 区分 ID vs RewardID |
| **列丢失 / 整文件重写** | 历史 xlsx 工作流时代的事故；现 tsv 是唯一源头不再发生此问题 | 仅当你跑了 `--from-xlsx` 应急回写时才可能踩；详见 §10 |

---

## 9. 与其他 SKILL 的关系

- **本技能聚焦"日常查表 + 编辑"**。当用户的请求涉及：
  - 合并 / merge / 分支 / 冲突 → 切到 `scripts/x3_sync_skill.md` 主路由
  - 导表 / 出表 → 切到 `scripts/x3_skill_download.md`（或本技能第 6 步内引导）
  - 多语言 / Text.xlsx / 翻译 / `TXT_*` → 切到 `.claude/skills/x3-translation-automatic/SKILL.md`
  - 配置表深度静态分析 / 校验代码生成 → 切到 `.claude/skills/config-analyzer/SKILL.md`
- **新表 / 加表 / 改 schema / 改 custom_types.json** = 结构性变更，不在本技能一气呵成；先告知用户："这是 schema 变更，要改列结构、补 custom_types、跑导表验证、可能改客户端代码——拆成结构变更专项处理"，等用户确认。

---

---

## 10. 应急回写救场（`--from-xlsx` 把 xlsx 改动一次性灌回 tsv）

> 新流程下 xlsx 已废弃 + 不进 git，**正常工作不会进入本节**。
> 仅当用户/同事**已经**在 xlsx 上做了改动（旧习惯 / Excel 里临时改了什么）并希望把这些改动
> 救回 tsv 时才走这节。

### 10.1 何时走 §10

| 场景 | 是否走 §10 |
|---|---|
| 改 tsv 后 commit，xlsx 工作树视图看着有点旧 | ❌ 不用管。xlsx 已 .gitignore；需要刷新视图时手动跑 `python scripts/sync_xlsx_tsv.py --from-tsv --all` |
| 同事抱怨"我改了 xlsx 怎么没生效" | ✅ 把他的 xlsx 改动一次性回写 tsv（本节流程） |
| pre-push 钉钉提示 xlsx/tsv 漂移 | ⚠️ 看漂移内容：若 xlsx 有未进 tsv 的改动 → 走本节回写；若仅是工作树副本陈旧 → 不用管 |
| 跑了 `--from-xlsx` 后 tsv 列数突变、git diff 显示整文件重写 | ✅ 走 10.3 排查 |

### 10.2 应急回写步骤

**前置确认**（避免覆盖别人改动）：

```bash
git pull --ff-only                          # 确保 tsv 在最新 HEAD
git status -- data/<TableName>.xlsx         # 工作树 xlsx 是用户期望保留的版本
```

**回写 + 立即校验**：

```bash
# 1. 把 xlsx 一次性反向生成 tsv
python scripts/sync_xlsx_tsv.py --from-xlsx --files data/<TableName>.xlsx

# 2. 校验 tsv 列数 + 行数没暴变（防止公式列回写清空）
python -c "
import csv
for p in ['tsv/<TableName>__<Sheet>.tsv']:
    rows = list(csv.reader(open(p,encoding='utf-8'),delimiter='\t'))
    print(f'{p}: {len(rows)} 行 × {len(rows[0])} 列')
"

# 3. git diff 看改动范围合理（不应整文件重写）
git diff --stat tsv/<TableName>__*.tsv
```

**异常处理**：

| 现象 | 原因 | 救场 |
|---|---|---|
| tsv 列数突然变少 | xlsx 公式列保存时被 openpyxl 清空 | `git restore tsv/<TableName>__*.tsv` 撤销；改在 tsv 直接编辑 |
| tsv 行数暴增 | xlsx 末尾有 Excel 残留的空行被读入 | `git restore` 撤销；Excel 里清掉空行后重试，或直接改 tsv |
| 整文件 diff 显示几乎所有行都变了 | openpyxl 重写 xlsx 后单元格格式微变（数字精度 / 引号），并非真的所有数据都变 | 检查 `git diff` 实际语义变化；若仅是格式差异，可考虑 `git restore` 后改 tsv |

### 10.3 §10 铁律

| 规则 | 原因 |
|---|---|
| `--from-xlsx` 前**必须** `git pull` 确保 tsv 最新 | 不然会用旧 xlsx 覆盖别人新合入的 tsv 改动 |
| 跑完**立即** csv 模块校验列数+行数+大小 | 公式列 / 空行问题导致的损坏要 1 分钟内发现，越早 `git restore` 越好 |
| 损坏时**直接** `git restore tsv/<file>` 撤销 | 不要在已损坏 tsv 上继续修，源头脏只会越改越乱 |
| 重复进入 §10 ≥2 次 = 信号 | 说明用户在 xlsx 上做的改动有公式 / 复杂格式，已经超出 `--from-xlsx` 能力。让用户直接改 tsv |
| commit message 写清"应急回写"原因 + 涉及表 | 方便审计时区分"正常 tsv 改动"和"xlsx 救场" |

---

*相关：`config_primer.md` 认知模型 / `config_mapping.md` 模块映射 / `reward_and_item.md` 奖励 / `batch_change_workflow.md` 批量改*
