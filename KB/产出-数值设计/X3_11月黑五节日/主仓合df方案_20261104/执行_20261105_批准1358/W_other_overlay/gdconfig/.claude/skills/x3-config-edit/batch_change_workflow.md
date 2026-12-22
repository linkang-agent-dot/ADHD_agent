# 批量改动工作流（pending + changelog）

> 由 `.claude/skills/x3-config-edit/SKILL.md` 主技能引用。
> **触发条件**：
> - ≥5 行改动 / 跨多张表的联动 / 调序操作 / 版本兼容（老版本+新版本并存）
> - 或 用户明确说"批量"/"刷一波"/"调一组"
>
> 轻量改（≤3 行明确改动）不走本流程，直接进 SKILL.md 6 步即可。

---

## 一、为什么要走 pending 流程

直接动手改的问题：
- **20 行散落改动**容易漏改 / 改错行 / 顺序乱
- **用户审查难**：diff 一展开几百行，看不出哪些是"按计划"哪些是"误操作"
- **失败回退难**：改了一半发现方向错，git checkout 撤销容易丢真正想保留的部分

pending 流程的好处：
- **先列计划，再执行**：把每一条改动写成机读 + 人读双能的 markdown 表格
- **用户审查友好**：表格列出 file/id/col/new_val，一目了然
- **可中断**：用户中途说"这条不要了"，删 pending 一行就行
- **回写幂等**：同一 pending 文件重跑结果一致，失败时可修复后重跑

---

## 二、何时启用

| 改动规模 | 用 pending？ |
|---|---|
| 1 行改动 | 不用，直接改 |
| 2-4 行明确改动 | 不用，直接改 + 总结即可 |
| 5-20 行同表改动 | **强烈建议**走 pending |
| 跨表联动改动（如 Reward + ActvLogin + Mail） | **必须**走 pending |
| 调序操作（如重排 30 个任务的 DisplayOrder） | **必须**走 pending |
| 版本兼容（同时改老/新两条配置） | **必须**走 pending |
| 改 schema / 改 custom_types | **不**走本流程，属于结构变更专项 |

---

## 三、pending 文件格式

放置位置：`scripts/.pending_config_<module>_<YYYYMMDD>.md`

固定结构（每个 section 可选，没有该类操作则省略）：

```markdown
# Pending: <模块名> <一句话目标>

> 日期: YYYY-MM-DD
> 编辑人: <git user>
> 涉及表: tsv/<File1>.tsv, tsv/<File2>.tsv

## MODIFY
<!-- 按 ID 定位行修改指定列 -->
| file | id_col | id | col | new_val |
|---|---|---|---|---|
| tsv/Reward__Reward.tsv | RewardID | 240014 | MinNum | 200 |
| tsv/Reward__Reward.tsv | RewardID | 240014 | MaxNum | 500 |

## INSERT
<!-- 新增行；插入位置由 after_id 指定 -->
| file | after_id | <列1> | <列2> | <列3> | ... |
|---|---|---|---|---|---|
| tsv/Reward__Reward.tsv | (after A=12345) | <A> | <B> | <C> | ... |

## DELETE
<!-- 按 ID 删除行 -->
| file | id_col | id |
|---|---|---|
| tsv/Reward__Reward.tsv | ID | 99999 |

## RENUMBER
<!-- ID 顺移（Reward 表追加后续 ID 全部 +N） -->
| file | after_id | shift_n |
|---|---|---|
| tsv/Reward__Reward.tsv | 12345 | +3 |
```

**Section 执行顺序**：先 MODIFY → INSERT → DELETE（从大 ID 到小 ID 删，避免行号偏移）→ RENUMBER（最后做 ID 顺移）

---

## 四、6 阶段批量改动流程

### Phase A：初始化 baseline

1. **询问用户关键参数**：
   ```
   本次批量改动需要确认：
   1. 涉及哪些表（文件名 + sheet）？
   2. 总改动规模（大致几条）？
   3. 是否涉及版本兼容（老版本玩家也要看到老配置）？
   4. 是否需要导表验证（push 后跑 local_reload.bat）？
   ```
2. **读 `config_mapping.md`** 找涉及表的模块定位 + 互相引用
3. **抽样读 tsv 前 6 行 + 几条样本数据**（陌生表必走 `config_primer.md` 初次读表协议）
4. **建立 pending 文件**：`scripts/.pending_config_<module>_<日期>.md`，先写好 frontmatter（日期、目标、涉及表）

### Phase B：逐条修改 pending（不直接改 tsv）

用户每给出一条改动指令，**只追加 pending 行**，不动 tsv。这样：
- 用户可以中途调整方向（删 pending 一行就撤回）
- AI 的每一步都可回溯
- 最后一次性批量执行，避免半途状态

**铁律**：Phase B 期间，**tsv 不被修改，pending 是唯一的"真相"**。

```
用户：把 RewardID=240014 的奖励数量改成 200~500
AI：追加 pending
   | tsv/Reward__Reward.tsv | RewardID | 240014 | MinNum | 200 |
   | tsv/Reward__Reward.tsv | RewardID | 240014 | MaxNum | 500 |

用户：再加个新奖励包 RewardID=240015，钻石 100 个
AI：先 grep Reward 表确认 240015 没占用 + 找应插入位置 → 追加 pending INSERT 行
```

每追加 5-10 行 pending，向用户回显一次"已记录 N 条，继续？"。

### Phase C：用户确认 pending

把完整 pending 文件 + 关键改动摘要交给用户审阅：

```
📋 pending 已准备好（共 N 条改动）

涉及表：
  • tsv/Reward__Reward.tsv (5 条 MODIFY + 2 条 INSERT)
  • tsv/ActvLogin__ActvLogin.tsv (1 条 MODIFY)
  • tsv/Mail__MailTemplate.tsv (1 条 INSERT)

跨表影响（ via config_mapping）：
  • ActvLogin.Reward 引用 Reward.RewardID → 已确认引用方一致
  • Mail 模板新增 → 活动结算邮件需要

pending 文件：scripts/.pending_config_<module>_<日期>.md

请审阅后回复 "确认" 进入执行阶段，或指出要修改的条目。
```

**铁律**：用户没明确说"确认" / "OK" / "执行"，**不进 Phase D**。

### Phase D：批量执行 pending

按 pending section 顺序执行：

1. **MODIFY**：逐条 `grep -n "^<ID>\t"` 定位 → `Edit` 工具改对应列
2. **INSERT**：定位 after_id 行 → 插入新行 → 后续 RENUMBER 顺移 A 列 ID
3. **DELETE**：从大 ID 到小 ID 删（防止行号偏移）
4. **RENUMBER**：A 列 ID 整体 +N

**Phase D 强制规则**：
- **INSERT 前先扫表查重**：目标 ID 已存在 → 转为 MODIFY，不得 append 第二行
- **每个 MODIFY 改完立刻回读一次**：确认改对了行 + 值
- **任一步失败立即停止**：不带着部分改动继续；修复后从失败点重跑（pending 幂等）
- **Phase D 中途**：tsv 处于"部分改动"状态，但 pending 是完整计划，可随时重跑收敛

### Phase E：自我校验

跑 SKILL.md 的标准校验项（必须全过）：

```bash
python scripts/pre_push_check.py --dry-run   # tsv 列结构 schema + Reward ID 连续性
python scripts/xref_scan_full.py             # tsv 跨表引用（若改了外键）
python scripts/i18n_check.py all --no-implicit  # Text 表 key 格式 + 本地化字段显式引用（改了 Text 或 TXT_ 列时必跑）
```

> 注：xlsx 工作流已废弃 + .gitignore；**所有 xlsx vs tsv 一致性校验已下线**。
> **xlsx 自动重建也已下线**——commit/merge/checkout 不再触发；需要刷新视图时手动跑 `python scripts/sync_xlsx_tsv.py --from-tsv --all`。

**tsv 完整性 3 项（防 TAB 串列；批量改尤其重要——20 个改动里有 1 个 TAB 错就难发现）**：

```bash
# E.1 列数一致性：每行 TAB 数 = 表头数（必跑）
python -c "
import csv, sys
files = ['tsv/<File1>.tsv', 'tsv/<File2>.tsv']  # 本次改动的所有 tsv
for path in files:
    rows = list(csv.reader(open(path, encoding='utf-8'), delimiter='\t', quotechar='\"'))
    expected = len(rows[0])
    bad = [(i+1, len(r)) for i, r in enumerate(rows) if len(r) != expected]
    if bad:
        print(f'❌ {path}: 列数不一致（期望 {expected}）{bad[:10]}'); sys.exit(1)
    print(f'✅ {path}: {len(rows)} 行 × {expected} 列')
"

# E.2 行数核对：对照 pending 里的 INSERT/DELETE 行数，确认实际增删一致
git diff --stat tsv/
# 输出形如：tsv/Reward__Reward.tsv | 8 +++++++- → 7 增 1 删，对照 pending 看是否一致

# E.3 文件大小变化合理：暴增/暴减必排查
ls -l tsv/ | head -20
# 改单值：变化 < 百字节
# 增删行：变化与改动规模成正比（每行约 100-500 字节）
# 异常暴增/暴减 → 文件可能被 corrupted / 编码错乱 / 误覆盖
```

**额外强制检查（批量改动专属）**：

1. **重复 ID 检查**：
   ```bash
   awk -F'\t' 'NR>6 {print $1}' tsv/<File>.tsv | sort | uniq -d
   # 输出应为空
   ```
2. **ID 连续性检查**（Reward 类表）—— 同 RewardID 内 A 列必须连续（内部兜底约束）：
   ```bash
   python -c "
   import csv
   from collections import defaultdict
   with open('tsv/Reward__Reward.tsv', encoding='utf-8', newline='') as f:
       rows = list(csv.reader(f, delimiter='\t'))
   groups = defaultdict(list)
   for r in rows[6:]:
       if len(r) >= 2 and r[0] and r[1]:
           groups[r[1]].append(int(r[0]))
   for rw, ids in groups.items():
       ids = sorted(ids)
       if ids[-1] != ids[0] + len(ids) - 1:
           print(f'RewardID={rw} A 列不连续: {ids}')
   "
   # 同时导表会校验同组 DisplayOrder 唯一，无需手工再跑
   ```
3. **引用方与被引用方对账**：所有新增 RewardID 都有对应 Reward 行；所有 Reward 表删除的 RewardID 没有被活动表引用

### Phase F：用户最终确认 + commit

```
📝 批量改动完成

总变更：
  • <File1>.tsv: M N 条 / I X 条 / D Y 条 / RENUMBER Z 行
  • <File2>.tsv: ...

校验结果：
  ✅ tsv 列数一致性（每行 TAB 数 = 表头数，无串列）
  ✅ tsv 行数核对（增 N 删 M，与 pending 一致）
  ✅ 文件大小变化合理（无暴增暴减）
  ✅ pre_push_check.py --dry-run（tsv schema + Reward ID）
  ✅ xref_scan_full.py（tsv 跨表引用）
  ✅ i18n_check.py all --no-implicit（Text 表 key 格式 + 显式引用）
  ✅ ID 唯一性
  ✅ ID 连续性
  ✅ 引用对账
  ℹ️ xlsx 视图：自动重建已下线（xlsx 已 .gitignore）；需要刷新时手动跑 `python scripts/sync_xlsx_tsv.py --from-tsv --all`

pending 文件：scripts/.pending_config_<module>_<日期>.md
（commit 后归档到 scripts/changelogs/）

确认 commit + push？
```

**用户确认后**：

```bash
# 1. 归档 pending 为 changelog（永久保留）
mkdir -p scripts/changelogs
cp scripts/.pending_config_<module>_<日期>.md \
   scripts/changelogs/<YYYYMMDD>_<module>_<git_user>.md

# 2. commit + push（Windows 中文必须 -F）
cat > /tmp/cm.txt <<'EOF'
<本次目标，一句话>

<变更摘要：表名 + 总条数 + 关键 ID 列出>
EOF
git add tsv/ data/ scripts/changelogs/
git commit -F /tmp/cm.txt
git push

# 3. 删除 pending（避免下次混淆）
rm scripts/.pending_config_<module>_<日期>.md
```

---

## 五、changelog 归档规范

`scripts/changelogs/<YYYYMMDD>_<module>_<git_user>.md` 是**永久归档**，作为：
- 出问题时的快速排障入口
- 未来同类改动的模板参考
- 团队知识沉淀

**命名规范**：
- 日期格式 `YYYYMMDD`
- module 用 `config_mapping.md` 里的模块名（如 `kvk` / `reward` / `pack` / `actv_login`）
- git_user 取自 `git config user.name`

**内容规范**：
- 直接复制 pending 文件
- 顶部加 commit hash（执行 commit 后回填）
- 文件入 git，跟着 commit 一起 push

---

## 六、失败处理

### Phase D 中途失败

`pending_writer` 报错 / Edit 失败 / 校验不通过：

1. **不要清空 pending**，pending 是修复的依据
2. **不要 git commit**，提交后撤销复杂
3. **保留 tsv 当前状态**（partial）
4. 分析错误：是 pending 写错（如目标 ID 不存在）？还是 tsv 状态被外部干扰（如另一个分支改了）？
5. 修复 pending 或 tsv 后**从失败点重跑剩余 section**（pending 幂等：MODIFY 重跑不会重复改、INSERT 重跑会查重转 MODIFY）

### Phase E 校验不通过

校验报错 → 看 pending 是否漏了某条 / 改错了某条：

- Reward A 列组内不连续 → 该组 A 列 ID 需改成连续段（组内 A 列是内部兜底约束，与显示顺序无关；显示顺序看 DisplayOrder）
- Reward DisplayOrder 组内撞车 → 改任一冲突行的 DisplayOrder
- 引用对账失败 → 是否漏改引用方
- 跨表引用错误 → 是否引用方还指着已删 ID

**回滚不归档**：校验未过前**不要**把 pending 移到 changelogs/，也不要 commit。

### 用户中途想撤销

用户在 Phase B 说"算了不改了"：直接删 pending 文件即可（tsv 还没动）。

用户在 Phase D 中途说"撤销"：
1. `git diff` 看哪些 tsv 已改
2. `git checkout tsv/` 还原所有 tsv 改动
3. 删 pending
4. tsv 回到 Phase D 开始前状态

用户在 Phase F 已 commit 后说"撤销"：
1. 询问"已 push 了吗？" —— 这是不可逆操作
2. 没 push → `git reset HEAD~1` 撤销 commit，再 `git checkout tsv/`
3. 已 push → 提示这是不可逆，建议反向改动；强行回退要走 revert 流程（高风险，详见 `scripts/x3_skill_merge.md` 回退章节）

---

## 七、典型场景模板

### 场景 1：单表新增 N 条 + 顺移 ID（Reward 表追加新包）

```markdown
## INSERT
| file | after_id | A | B | C | D | E | F | G | H | I | J | K | L | M | N |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tsv/Reward__Reward.tsv | 12345 | (auto) | 260005 | 1 | 1002 | 钻石 | 100 | | 1 | 10000 | | | | | |
| tsv/Reward__Reward.tsv | 12345 | (auto) | 260005 | 1 | 1003 | 电池 | 50 | | 1 | 10000 | | | | | |

## RENUMBER
| file | after_id | shift_n |
|---|---|---|
| tsv/Reward__Reward.tsv | 12345 | +2 |
```

### 场景 2：跨表联动（新增礼包 + 关联活动 + 邮件模板）

```markdown
## INSERT
| file | ... |
| tsv/Reward__Reward.tsv | 新增 RewardID=260010 (3 子项) |
| tsv/Mail__MailTemplate.tsv | 新增 MailID=8000010 引用 RewardID=260010 |
| tsv/ActvLogin__ActvLogin.tsv | Day10 的 Reward 列填 260010 |

## RENUMBER
| file | after_id | shift_n |
| tsv/Reward__Reward.tsv | <插入点 ID> | +3 |
```

### 场景 3：批量调序（重排 N 个任务的 DisplayOrder）

```markdown
## MODIFY
| file | id_col | id | col | new_val |
| tsv/XxxTask__Task.tsv | ID | 14131001 | DisplayOrder | 100 |
| tsv/XxxTask__Task.tsv | ID | 14131002 | DisplayOrder | 200 |
| tsv/XxxTask__Task.tsv | ID | 14131003 | DisplayOrder | 300 |
（整体重新编号，禁止 ±1 插入）
```

---

## 八、铁律汇总

1. **pending 是计划，tsv 是执行**：Phase B 期间只动 pending
2. **用户没确认不进 Phase D**
3. **Phase D 失败不归档不提交**
4. **校验未过不归档**
5. **INSERT 前必查重**
6. **MODIFY 改完立刻回读**
7. **DELETE 从高到低**
8. **RENUMBER 是最后一步**
9. **changelog 必入 git**
10. **执行成功才删 pending**

---

*相关：`SKILL.md` 主入口 / `config_primer.md` 认知模型 / `config_mapping.md` 模块映射 / `reward_and_item.md` Reward + Item*
