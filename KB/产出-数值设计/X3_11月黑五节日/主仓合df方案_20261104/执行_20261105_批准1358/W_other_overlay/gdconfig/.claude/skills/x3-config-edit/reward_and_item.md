# X3 奖励 + 道具 配置参考

> 由 `.claude/skills/x3-config-edit/SKILL.md` 主技能引用。
> 涉及"奖励"、"Reward"、"Item"、"礼包"、"邮件奖励"等改动时按需读取。

---

## 一、Reward 表的核心概念（最容易踩坑）

**`tsv/Reward__Reward.tsv`** 是 X3 所有奖励的总表。理解**三个关键字段**是改对奖励的前提：

| 列 | 字段 | 含义 |
|---|---|---|
| A | `ID` | **行唯一标识**，仅保证不重复，无业务含义。同 RewardID 内仍要求**连续**（内部兜底约束）——但**不再决定显示顺序** |
| B | `RewardID` | **奖励包 ID**（**外部引用键**），多行同 RewardID 组成一个"奖励包"，整包一起发给玩家 |
| O | `DisplayOrder` | **组内显示顺序**（2026-07 新增），同 RewardID 内**必须唯一**；游戏内展示按此列升序 |

> ⚠️ **铁律**：其他表（活动 / Mail / Pack）"奖励"字段填的是 **RewardID**（B 列），**不是 A 列 ID**。
> 改 RewardID = 改这个奖励包的所有内容；改 A 列 ID 只是改行标识；**改组内显示顺序改 DisplayOrder，不要动 A 列**。

### RewardID 业务段位（来自表头备注）

| RewardID 段 | 用途 |
|---|---|
| 8000~ | 付费使用 |
| 9000~ | 每日特惠礼包占用 |
| 10000~ | 治疗礼包占用 |
| 13000~20000 | 链式礼包 |
| 其他 | 普通奖励包（活动/邮件/任务奖励等） |

新增奖励包时**先 grep 一下目标段位是否有冲突**：
```bash
awk -F'\t' 'NR>6 {print $2}' tsv/Reward__Reward.tsv | sort -u | head -100
```

### Reward 表字段（行 5 英文 header）

| 列 | 字段 | 类型 | 含义 |
|---|---|---|---|
| A | `ID` | int | 行 ID（唯一即可） |
| B | `RewardID` | int | **包 ID**（核心引用键） |
| C | `ItemType` | int | 子项类型：`1=道具` `2=食谱/蓝图` `3=嵌套子包` |
| D | `ItemID` | int | 道具 / 蓝图 / 嵌套包 ID（根据 ItemType 解释） |
| E | （空列） | — | 备注列 |
| F | `MinNum` | int | 最小数量 |
| G | `MaxNum` | int | 最大数量。空 = 固定掉 MinNum；填了 = `[MinNum, MaxNum]` 区间随机 |
| H | `DropType` | int | 掉落类型：`1=单独计算概率` `2=同组抽取（权重）` |
| I | `DropPara` | string | DropType=1 → 概率（万分比 1-10000）；DropType=2 → 权重 |
| J | `PreviewItem` | int | 预览图（仅客户端用，空则用 ItemID 自动） |
| K | `GoodsQuality` | int | 仅道具类型=10 时生效，`1/2/3/4` = 绿/蓝/紫/橙 |
| L | （空列） | — | 备注列 2 |
| M | `ExtParams1` | int[] | 扩展参数 1（按 ItemType 解释） |
| N | `ExtParams2` | int[] | 扩展参数 2 |
| O | `DisplayOrder` | int | **组内显示顺序**（同 RewardID 内唯一），越小越靠前 |

### 编辑 Reward 表的标准操作

#### 新增一个奖励包

1. **选 RewardID**：参考"段位"，与同类奖励放一起；grep 确认不冲突
2. **安排 A 列 ID**：同一 RewardID 组内 A 列必须连续（内部约束）。最简单做法：紧跟该组现有最大 ID 之后；如果组不在表尾且组内需要插值扩容，把该组整段 ID 迁移到表尾连续空闲号，再改引用（A 列变了不影响外部，外部按 RewardID 引用）
3. **安排 DisplayOrder**：组内唯一，控制显示顺序。追加到组末尾 = 用比组内现有最大值更大的数；插到中间 = 用两个相邻值之间的数。**新组第一行直接填任意 int 即可**
4. **同一 RewardID 多行**：每行一个子项（一个道具或一个嵌套子包），DropType + DropPara 一致
5. **DropType=1（必得）**：每行 DropPara 填 10000（万分比 100%）
6. **DropType=2（随机抽）**：每行 DropPara 填权重值（如 100、200），同组权重之和决定抽中概率分布

#### 改既有奖励包的某个子项

直接定位行改 ItemID / MinNum / MaxNum 即可，不需要改 RewardID / A 列 ID / DisplayOrder。

#### 调整组内显示顺序

**改 DisplayOrder 值即可，不要动 A 列 ID**。组内 DisplayOrder 唯一即可，不要求连续、不要求从 1 开始。

#### ⚠️ 两类导表报错

| 报错 | 触发条件 | 修复 |
|---|---|---|
| `rewardID:X ID不连续` | 同 RewardID 下的 A 列 ID 不连续（内部兜底约束） | 把该组行的 A 列 ID 改成连续段 |
| `rewardID:X DisplayOrder 重复: N (ID=A 与 ID=B)` | 同 RewardID 组内 DisplayOrder 撞车 | 改其中一行的 DisplayOrder（避开组内已有值即可） |

**合并冲突场景**：merge 后 A 列 ID 顺序被打乱不用手工修（反正 A 列不再决定显示顺序）；只要 DisplayOrder 组内没撞车，导表就能过。如果撞了，改任一冲突行的 DisplayOrder 即可。

详见 memory `reward-id-contiguity.md`。

---

## 二、自定义 JSON 类型（`data/custom_types.json`）

行 1 字段类型形如 `CXxx` / `CXxx[]` / `{int:CXxx}` 的列，单元格存 **JSON 字符串**。schema 在 `data/custom_types.json`。

X3 常见的自定义类型：

### CExpression（通用表达式 / 条件）

用于配置条件、效果脚本、运行时表达式。**递归引用自身**（`Args: CExpression[]`）支持嵌套子表达式。

```json
{
  "Op": "and",
  "Args": [
    {"Op": "ge", "Typ": "player_level", "Val": 10},
    {"Op": "eq", "Typ": "actvstart", "ID": 211200001, "Val": 1}
  ]
}
```

| 字段 | 用途 |
|---|---|
| `Op` | 操作符：`and` / `or` / `ge` / `gt` / `le` / `lt` / `eq` / `ne` |
| `Typ` | 表达式类型枚举（`player_level` / `actvstart` / `building` / `quest_state` / `hero_get` 等） |
| `ID` | 引用 ID（看 Typ 决定指向哪张表） |
| `Val` | 数值 |
| `Arg1` | 浮点参数（如百分比） |
| `Arg2` | 字符串参数 |
| `Arg3` | 长整型参数 |
| `Args` | 嵌套子表达式（递归） |

**填法**：先在本表/同模块表搜已有的 `CExpression` 列值，复制结构模式，按需改 Typ/ID/Val。**不要凭手感造 Op/Typ 枚举**。

### CDrop（随机掉落）

用于配置嵌套式的随机掉落（与 Reward 表的 DropType 不同维度——CDrop 是更细的字段级掉落配置）。

```json
{
  "Key": "main",
  "Typ": "weight",
  "ID": 0,
  "Num": 1,
  "Args": [
    {"ID": 11001, "Num": 10, "Wgt": 100},
    {"ID": 11002, "Num": 5,  "Wgt": 50}
  ]
}
```

| 字段 | 用途 |
|---|---|
| `Key` | 掉落池键 |
| `Typ` | 随机方式（如 `weight`） |
| `ID` | 奖励 ID |
| `Num` | 数量 |
| `Args` | 子掉落列表（递归） |
| `Wgt` | 权重 |
| `Drop` | 嵌套掉落节点 |

### CTypIDVal（类型 + ID + 数值）

通用三元组，常用于奖励 / 消耗 / 加成等。

```json
{"Typ": 1, "ID": 1002, "Val": 500}
```

| 字段 | 用途 |
|---|---|
| `Typ` | 类型枚举（每个引用表自定义，常见 `1=道具` 等） |
| `ID` | 目标 ID |
| `Val` | 数值（long） |

### CEffect（效果单元）

用于配置技能 / Buff / 状态效果。

```json
{"Typ": "damage", "ID": 0, "Val": 500, "Arg1": 1.5, "Arg2": [1001, 1002]}
```

字段类似 CExpression，但用 string 类型的 Typ 表示效果种类。

### 填 JSON 的规则

- **字段名首字母大写**（schema 强制）
- **整段是一个单元格**（不要换行，TSV 不允许 cell 内换行除非引号包裹）
- **JSON 内引号用双引号**
- **空值用 `null` 或省略字段**，不要写 `""` 或 `0` 占位（除非默认值就是这个）
- **不要乱造 Typ 枚举值**：先搜本表已有数据归纳合法值

---

## 三、Item 表（道具主表）

**`tsv/Item__Item.tsv`** 共 ~1773 条道具，是 Reward / Pack / Shop / Mail 等表的引用目标。

### 字段（行 5 英文 header）

| 列 | 字段 | 类型 | 含义 |
|---|---|---|---|
| A | `ID` | int | 道具 ID |
| B | `Name` | string (TXT_) | 名称多语言 key |
| C | （空列） | — | shoptitans 原名（仅备注） |
| D | `Desc` | string (TXT_) | 描述多语言 key |
| E | `Type` | int | 道具类型（见下表） |
| F | `SubType` | int | 子类型 |
| G | `UseType` | int | 使用方式 |
| H | `UseEffect` | int | 使用效果 |
| I | `UseParameter` | int[] | 使用参数 |
| J | `IsCount` | bool | 是否计数显示 |

### Type 枚举（备注列归纳）

| Type | 含义 |
|---|---|
| 1 | 虚拟资产 |
| 2 | 公会虚拟资产 |
| 3 | 原材料 |
| 4 | 稀有材料 |
| 5 | 加速道具 |
| 6 | 商店折扣券 |
| 9 | 普通道具 |
| 10 | 商品（食谱/装备等可交易物） |
| 19 | （从样本看是英雄/特殊道具，使用前 grep 确认） |

### 核心固定 ID（高频引用）

| ID | 名称 | Type |
|---|---|---|
| `1001` | 金币（主货币） | 1 |
| `1002` | 钻石（高价值货币） | 1 |
| `1003` | 电池（折扣/打折币） | 1 |

> 其他 Item ID 不在此固化（共 1773 条，固化易失效）。**用法**：

### 查 Item ID 的命令

```bash
# 查某个 ID 是什么道具
python Tools/query_table.py query Item ID=<n>

# 按名称关键词搜（如搜 "钻石"，"加速"）
python Tools/query_table.py search <关键词>

# 看某 Type 段的范围
python -c "
import csv
with open('tsv/Item__Item.tsv', encoding='utf-8') as f:
    rows = list(csv.reader(f, delimiter='\t', quotechar='\"'))
for r in rows[6:]:
    if r and len(r)>4 and r[4]=='<目标Type>':
        print(r[0])
" | head -20
```

### ID 段位规律（样本归纳，仅参考）

| ID 段 | 主要 Type | 用途估计 |
|---|---|---|
| 1001 - 1010 | 1 (虚拟资产) | 核心货币 |
| 1011 - 1100 | 1 / 9 | 资源/基础道具 |
| 4000 - 9999 | 4 (稀有材料) | 高级材料 |
| 10000 - 39999 | 10 (商品) | 食谱/装备类 |
| 40000 - 99999 | 10 (商品) | 同上 |
| 100000+ | 9 / 19 | 普通/特殊道具 |

> 这些段位是从样本归纳的、**不是强约定**。新增道具时先扫该段位的实际使用情况，找空位。

---

## 四、引用方典型用法

### 在活动表里引用 Reward

活动表（如 `ActvLogin.ActvLogin`）通常有一列形如 `Reward` 或 `RewardID`，行 2 引用声明 `Reward.RewardID`：

```
配 ActvLogin 第 5 天奖励 → 在 ActvLogin 表对应行的 Reward 列填 <RewardID>
→ 该 RewardID 在 Reward 表必须存在（grep 验证）
→ Reward 表里 RewardID=X 的所有行就是这个奖励包的内容
```

### 在 Mail 表里引用 Reward

`Mail.MailTemplate` 通常有 `Reward` 列 → 同上引用 RewardID。

### 配 Pack 礼包

`Pack.Pack`（或 PackPrice / DailyPack 等子 sheet）的奖励列：
- 大多通过 RewardID 引用 Reward 表
- 部分会直接通过 `CTypIDVal[]` 自定义类型表达"卖出哪些 Item + 数量"
- 改前先看行 1 类型（`int` → 引用 RewardID；`CTypIDVal[]` → 直填 JSON）

---

## 五、避坑清单（Reward / Item 高频问题）

1. **A 列 ID vs RewardID vs DisplayOrder**：三者别搞混。外部引用填 RewardID；A 列只是行标识+内部连续约束；组内显示顺序看 DisplayOrder
2. **A 列 ID 组内不连续**：导表 fail-fast 报 `rewardID:X ID不连续`（同 RewardID 内的 A 列必须连续）。修法：把该组 A 列改成连续段（可以整段搬到表尾空闲号）
3. **DisplayOrder 组内撞车**：导表 fail-fast 报 `rewardID:X DisplayOrder 重复`。修法：改任一冲突行的 DisplayOrder
4. **DropPara 值含义按 DropType 解释**：DropType=1 万分比、DropType=2 权重；填错玩家会拿不到/拿太多
4. **ItemType=3 嵌套子包**：D 列 `ItemID` 实际填的是另一个 RewardID（嵌套引用），不是 Item.ID
5. **同包多子项 DropType 不一致**：同一 RewardID 的所有行应该统一 DropType（要么全 1 要么全 2），混用语义不清
6. **自定义 JSON 类型 Typ 枚举乱造**：CExpression 的 `Typ: "xxxx"`、CEffect 的 `Typ: "xxxx"` 必须是已有枚举值；先 grep 同列已有数据
7. **JSON 单元格 cell 内换行**：TSV 单元格不允许真换行；JSON 写在一行即可
8. **改 Item ID = 高风险**：所有引用方（Reward / Pack / Shop / Mail / 活动 ...）都会失效；除非明确要求否则不动
9. **配奖励前先确认要不要补 Mail 模板**：活动结算的发放需要 `Mail.MailTemplate` 配套，看 `config_mapping.md`

---

*相关：`SKILL.md` 主入口 / `config_primer.md` 认知模型 / `config_mapping.md` 模块映射 / `batch_change_workflow.md` 批量改*
