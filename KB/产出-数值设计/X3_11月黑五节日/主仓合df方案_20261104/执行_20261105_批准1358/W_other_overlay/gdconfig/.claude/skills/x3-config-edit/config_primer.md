# X3 配置表认知模型

> 由 `.claude/skills/x3-config-edit/SKILL.md` 主技能引用。
> **陌生表**（用户/AI 此次会话第一次接触的表）触发时必读。
> 已经熟悉的表可跳过，直接看 `config_mapping.md` 找模块定位。

---

## 一、配置表心智模型

X3 的游戏配置 **tsv 是唯一权威源头**，xlsx 已废弃且**不进 git**（仅作策划本地视图）：

```
tsv/<Table>__<Sheet>.tsv ← 唯一权威数据源（每 sheet 一个文件，git 跟踪）
       ↓ ExportTable.py 读 tsv → temp_dev/ProtoGen/*.bytes（客户端/服务端实际用）
       ↓
data/<Table>.xlsx        ← 只读人类视图（**已在 .gitignore，不进版本**；
                            需要时由 scripts/sync_xlsx_tsv.py 手动从 tsv 单向重建）
```

**关键事实**：
- **xlsx 工作流已废弃**：xlsx 不在 git，改 xlsx 不会被任何流程拾起，也不会进入导表二进制
- 一个 xlsx 文件名对应多个 tsv（`Hero.xlsx` 概念上有多个 sheet → `tsv/Hero__*.tsv` 多文件）
- `#` 开头的 sheet（如 `#工人备注`、`#Sheet1`、`#废弃`）**不导出**也不生成 tsv，是注释/备份/草稿
- **xlsx 自动重建已下线**（曾经 commit/merge/checkout 自动跑一次约 2 分钟，干扰后续流程）；策划想用 Excel 查表时手动跑 `python scripts/sync_xlsx_tsv.py --from-tsv --all`，但**改 tsv 才会真正生效**

**基本结构**：
- **行** = 一个实体实例（一个道具、一个建筑等级、一个任务、一个奖励项）
- **列** = 该实体的一个属性
- **前 6 行** = 表头元信息（schema + 引用声明 + 中文/英文字段名）
- **第 7 行起** = 实际数据

**主表-分表引用链**：复杂功能由多张表协作。
- 示例：活动模块 → `ActvOnline.ActvOnline`（调度）→ `ActvScore.ActvScore`（积分主表）→ `ActvScoreTask.ActvScoreTask`（任务）→ 其他活动子表
- 理解一个功能模块，先读 `config_mapping.md` 找入口表，再顺引用链读分表

---

## 二、表头 6 行结构详解

每个 tsv（每个 sheet）的前 6 行固定如下（0-indexed）：

| 行 | 含义 | 示例 | 编辑规则 |
|---|---|---|---|
| 0 | **域标记**：`cs` / `c` / `s` / 空 | `cs` = 两端都读，`c` = 仅客户端，`s` = 仅服务端，空 = 不导出 | 域标记空 = 该列不参与导出，但仍要保持列对齐 |
| 1 | **字段类型**：`int` / `long` / `float` / `double` / `string` / `bool` / `time` / 数组 `int[]` `string[]` / 自定义 `CXxx` / 映射 `{int:CXxx}` | `int`、`string`、`CExpression[]` | 改值时类型必须匹配；自定义类型见 `reward_and_item.md` |
| 2 | **跨表引用声明**：`TargetSheet` 或 `TargetSheet.Column`，空 = 该列无外键 | `Item`（引用 Item sheet 主键列）`Reward.RewardID`（引用 Reward sheet RewardID 列）| 改外键列前先 grep 目标存在性 |
| 3 | 中文描述 / 字段含义说明 | 可能含跨行字符串 `"line1\nline2"` | 仅供人类阅读，不影响逻辑 |
| 4 | 中文字段名 | "ID" / "数量" | 可能为空 |
| 5 | **英文字段名**（程序读取的 header） | `ID` / `RewardID` / `ItemType` | **这是程序识别字段的依据，不能拼写错** |
| 6+ | 数据行 | | |

> **铁律**：行 2（引用声明）的目标用 **sheet 名**（不是文件名）。sheet 名在所有 tsv 文件中全局唯一查找。
> 例：`Reward.Reward` 指 `tsv/Reward__Reward.tsv` 主键列；`Hero` 指 `tsv/Hero__Hero.tsv` 主键。

> **域标记和 fwcli_group**：X3 的域标记在行 0（`cs/c/s/空`）。改 `cs → c/s` 需确认对端是否需要同步删，因为对端不再读这列；改回 `空 → cs` 需确认 schema 一致。

---

## 三、跨表引用识别 + 验证

### 怎么识别一个数字字段是外键

1. **看行 2 引用声明**：最直接。`TargetSheet` 或 `TargetSheet.Column` 就是声明的外键。
2. **看行 1 类型**：`int` + 数字值在 4-9 位 → 可能是 ID。组合验证：
   - 该列其他行是否同样规律
   - 用 `grep "<ID值>" tsv/` 找哪张表的主键列含该 ID
3. **看类型名**：`CTypIDVal` / `CDrop` 等自定义类型内部的 `ID` 字段也是引用，但目标由 `Typ` 字段决定（动态引用）

### 引用目标可能不是主键

部分表同时有"主键 ID"和"组 ID"两列，引用方引用的是**组 ID**而非主键 ID。

- **典型例子**（X3 Reward 表）：
  - `Reward.A 列 = ID`（行唯一标识，仅保证不重复）
  - `Reward.B 列 = RewardID`（奖励**包** ID，多行同 RewardID 组成一个奖励包）
  - **活动表引用的"奖励 ID"指的是 RewardID（B 列），不是 A 列**
  - 详见 `reward_and_item.md`

- **通用判断**：遇到位数较短/不像主键的引用值时，优先去目标表搜索 **非主键列**

### 跨表引用扫描脚本

```bash
# 全量扫描（产物 xref_errors_report.tsv）
python scripts/xref_scan_full.py

# 看自己表的所有外键列（基于行 2）
sed -n '3p' tsv/<Table>__<Sheet>.tsv | tr '\t' '\n' | cat -n | grep -v ":\s*$"

# 看某个表/sheet 名被哪些表引用
Grep "<SheetName>" tsv/
```

---

## 四、ID 编排规则

**X3 没有 X2 那种"4 位表号 + 4 位尾号"的强约定**。每张表的 ID 段由该表自己安排，没有全局规律。但仍有几条**通用铁律**：

### ID 唯一性（铁律）
- 表内 ID 列**不允许任何重复**
- 新增前必须扫主键列查重：
  ```bash
  awk -F'\t' 'NR>6 {print $1}' tsv/<Table>__<Sheet>.tsv | sort | uniq -d
  ```
- 重复 ID 一定会让导表 / 跨表引用解析出错

### 修改已有 ID（最高优先级警告）
> ⚠️ **修改已有 ID 不可逆**：所有引用该 ID 的表 / 玩家存档 / 服务端运行时数据都会失效。
> 除非用户**明确要求**修改并接受后果，否则一律拒绝。即使要改，也必须先 grep 所有引用方做影响面分析。

### ID 连续性（部分表强约束）
某些表的 ID 必须**严格升序连续**，否则导表会 fail-fast：

- **`Reward.Reward`**：同一 RewardID 下的 A 列 ID 必须连续（内部兜底约束）。**A 列不再决定组内显示顺序**——组内显示顺序看新增的 `DisplayOrder` 列（同 RewardID 内唯一即可）。详见 `reward_and_item.md` 和 memory `reward-id-contiguity`
- **其他类似表**：插入时观察一下，发现规律性的连号就遵守

不连续的具体报错：`rewardID:X ID不连续`。Reward 表额外报错：`rewardID:X DisplayOrder 重复`。

### ConstConfig 追加规则（`ConstConfig__ConstCfg.tsv` 强约束）

- **新增 key 只能追加到文件末尾**，禁止在中间插入（原因：客户端热更按行序索引，中间插入会让下游 key 全部错位、热更报错）
- 删除现有行 / 修改现有行的值不受影响
- pre-push hook 会硬拦截"中间插入"的 push

### 新 ID 怎么分配
1. **先找规律**：观察同模块/同 RewardID 下已有 ID 的段位和间距
2. **不取无脑最大值 + 1**：插到"应在的位置"
3. **不超 INT32**：除非字段类型明确 `long`，否则 ID ≤ 2,147,483,647

---

## 五、行定位铁律

**所有编辑操作必须按 ID 实时定位行，严禁缓存行号。**

**正确做法**：

```bash
# 1. 改前定位
grep -n "^<ID>\t" tsv/<Table>__<Sheet>.tsv
# → 输出: 1234:<ID>\t<其他列>...
# 然后 Read 1234 行附近内容，用 Edit 工具精确改

# 2. 多步改动：每步重新定位
# 不要在脑子里记"上次 240001 在第 1234 行，这次往下 5 行就是 240006"
# 增删行后所有行号都漂移，缓存行号必错
```

**错误做法（禁止）**：
- 用 Excel 行号（看 xlsx 视图时的 1-indexed 显示行号）定位 tsv（前 6 行 + 0-indexed 转换易错）
- 多步改动里复用上一步的行号
- "凭印象"判断某 ID 在表的什么位置
- **改 xlsx 而不是 tsv**：xlsx 已废弃且不进 git，改了不会生效

历史教训：缓存行号导致一批改动写入错误位置，整批数据损坏。

---

## 六、初次读表协议（陌生表必做）

每次面对**未曾操作过的表**，必须按以下顺序探索，再动笔：

```
① 读 tsv 前 6 行 (head -n 6)
    → 理解列布局：行 1 类型 + 行 2 引用 + 行 5 英文名
② 用 csv 模块解析（行 3-4 备注可能跨行）
    → 看中文字段名 / 备注，理解每列业务含义
③ 抽样 3-5 行真实数据
    → 看每列的实际取值范围，归纳枚举类字段的合法值
④ 顺引用链
    → 行 2 声明的外键，去目标表看被引用 ID 的语义
⑤ 在 config_mapping.md 找该表所属模块
    → 看模块描述 + 互相引用关系，理解上下文
```

### 解析含跨行字符串的 tsv

X3 tsv 的备注行（行 3）含中文换行字符串时，会用 `"..."` 包裹。**简单 split('\t') 解析不行**，必须用 csv 模块：

```python
import csv
with open('tsv/<Table>__<Sheet>.tsv', encoding='utf-8') as f:
    reader = csv.reader(f, delimiter='\t', quotechar='"')
    for i, row in enumerate(reader):
        if i >= 8: break
        print(f'row{i} ({len(row)} cols):')
        for j, c in enumerate(row[:15]):
            col = chr(65+j) if j<26 else 'A'+chr(65+j-26)
            print(f'  {col}: {repr(c[:60])}')
```

**铁律**：禁止在未读表头和已有数据的情况下直接猜写字段值。尤其是枚举类型，必须从表内已有数据归纳合法值。

---

## 七、自定义复合类型（`data/custom_types.json`）

行 1 字段类型形如 `CXxx` / `CXxx[]` / `{int:CXxx}` 的列，单元格存 **JSON 字符串**。

- schema 在 `data/custom_types.json` 声明
- 改 schema 属于 **结构变更**，不在本技能范围（让用户走结构变更专项）
- 写 JSON 值时遵守 schema：字段名首字母大写、`domain` = `A`/`C`/`S`、`Typ` 等枚举值从已有数据归纳

详见 `reward_and_item.md` 的"自定义 JSON 类型"小节，里面列了 X3 常见的 `CExpression` / `CDrop` / `CTypIDVal` / `CEffect` 用法。

---

## 八、共享铁律汇总（所有编辑场景）

1. **ID 唯一性**：所有表 ID 列不允许重复
2. **修改已有 ID = 高风险**：默认拒绝，用户明确确认且二次确认才执行
3. **行定位按 ID，不按缓存行号**：每步重新 grep
4. **不确定时留空询问用户**：不猜测字段值（尤其枚举字段、自定义 JSON 类型字段）
5. **改完必跑校验**：tsv 列数一致（csv 模块校验，不要 awk）+ 改了外键时 `xref_scan_full.py`（tsv 数据源）+ `pre_push_check.py --dry-run`（tsv 列结构 + RewardID 连续性）。**xlsx vs tsv 一致性已下线，不再校验。**
6. **enum 字段必从已有数据归纳合法值**：不凭"我觉得"
7. **批量改动走 pending**：≥5 行 / 多表联动 / 版本兼容场景，详见 `batch_change_workflow.md`
8. **commit 前必显式确认**：用户没说 OK 不 commit

---

## 九、与 query_table.py 互补

`Tools/query_table.py` 是 CLI 查表工具（**读 tsv**），适合：

```bash
python Tools/query_table.py list                       # 列出所有表名
python Tools/query_table.py schema <Table>             # 看字段 schema
python Tools/query_table.py query <Table> ID=<n>       # 按字段查行
python Tools/query_table.py search <关键词>            # 全表内容搜索
```

**何时用 query_table.py vs 直接读 tsv**：
- 看结构 / 跨表搜索 → query_table.py 更快
- 看实际编辑视图（行号、TAB 边界）→ 读 tsv
- 写入时 → 一律改 tsv（query_table 只读）

---

*相关：`SKILL.md` 主入口 / `config_mapping.md` 表→模块映射 / `reward_and_item.md` Reward + Item / `batch_change_workflow.md` 批量改*
