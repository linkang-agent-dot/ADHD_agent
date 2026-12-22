# 文档格式规范

## .simple-harness/ 目录结构

```
.simple-harness/
├── mission.json                # 主状态文件（含 session_id 等任务字段，由 state_manager.py 管理）
├── requirements/
│   ├── requirement.md          # Phase 1: 确认后的需求文档
│   └── user-input.md           # 原始用户输入
├── acceptance/
│   ├── criteria.md             # Phase 2: 验收标准
│   ├── iron-rules.md           # Phase 2: 铁律
│   ├── objectives.md           # Phase 2: 调用方工作目标（可选）
│   ├── custom-criteria.md      # Phase 2: 调用方自定义验收标准（可选）
│   ├── discovered-findings.jsonl # Phase 5: checker 新发现 blocking 标准的 append-only 事件流
│   ├── discovered-criteria.md  # Phase 5: 当前 pending 的 promoted discovered 标准
│   └── discovered-criteria-archive.md # Phase 5: FIFO 截断后归档的旧条目（永久保留）
├── tasks/
│   ├── shared-context.md       # Phase 3: 公共上下文
│   └── task-NNN/
│       ├── context.md          # 单 agent 完整上下文（冻结，不被审计反馈污染）
│       ├── result.md           # Phase 4: 执行结果
│       ├── transcript.ndjson   # Phase 4: 完整 NDJSON 事件流（每行一个 JSON）
│       ├── heartbeat.json      # Phase 4: 实时心跳文件（原子写入）
│       ├── audit.md            # Phase 5: 审计结果（人类可读）
│       ├── audit_verdict.json  # Phase 5: 结构化审计判定（VERDICT/score/issues/criteria_results）
│       ├── current_feedback.md # Phase 5: 上一轮审计反馈（每次 redo overwrite）
│       ├── change_report.json  # Phase 5: worker 产出文件指纹变更报告（any_change 等）
│       ├── incomplete_hint.md  # Phase 5: INCOMPLETE 路径下的"还缺什么"提示
│       ├── audit_output_hint.md# Phase 5: 审计 agent 多轮未产出文件时的格式提醒
│       ├── task_acceptance_criteria.md # Phase 5: task 级专属验收标准物化
│       ├── attempts_index.md   # Phase 5: 历史尝试索引（最近 N 次）
│       └── attempts/           # Phase 5: 每次审计 FAIL 后归档的产物
├── summary/
│   └── summary.md              # Phase 6: 归纳总结
└── audit.jsonl                 # 追加式审计事件日志
```

---

## Phase 1: requirement.md

```markdown
# 需求文档

## 任务名称
{一句话描述}

## 背景
{为什么要做这个任务}

## 目标
{具体要达成什么}

## 范围
- 包含: {要做的}
- 不包含: {不做的}

## 约束
{技术约束、时间约束等}

## 确认记录
- 确认时间: {ISO8601}
- Confirmation method: verbal confirmation / host-supported question mechanism
```

## Phase 2: criteria.md

```markdown
# 验收标准

## 功能验收
1. {标准1}: {描述} — 验证方式: {如何验证}
2. {标准2}: {描述} — 验证方式: {如何验证}

## 质量验收
1. {标准}: {描述}

## 确认记录
- 确认时间: {ISO8601}
- 用户补充: {用户额外要求}
```

## Phase 2: iron-rules.md

```markdown
# 铁律

以下规则必须严格遵守，任何违反都将导致审计 FAIL。

1. {铁律1}
2. {铁律2}

## 来源
- 用户明确要求: {哪些是用户提出的}
- 项目规范要求: {哪些来自 CLAUDE.md 等}
```

## Phase 2: objectives.md（可选）

```markdown
# 调用方工作目标

## 核心目标
{调用方最看重的工作目标，对话收集或直接提供}

## 审计重点维度
{调用方特别关注的审计维度，如性能、兼容性、代码风格等}

## 来源
- 收集方式: 对话询问 / 调用方直接提供
- 确认时间: {ISO8601}
```

## Phase 2: custom-criteria.md（可选）

```markdown
# 调用方自定义验收标准

以下标准由调用方直接提供，与 criteria.md 具有同等效力。

1. {自定义标准1}: {描述} — 验证方式: {如何验证}
2. {自定义标准2}: {描述} — 验证方式: {如何验证}

## 来源
- 提供方式: 调用方直接给出 / 从外部文档复制
- 原始文档路径: {如适用}
```

## Phase 3: shared-context.md

```markdown
# 公共上下文

本文档包含所有任务 agent 共享的背景信息。

## 项目背景
{项目简介、技术栈、关键约定}

## 相关文件
{需要了解的关键文件路径和作用}

## 注意事项
{所有 agent 都需要注意的事项}
```

## Phase 3: task-NNN/context.md

```markdown
# 任务 {NNN}: {任务名称}

## 目标
{这个子任务要达成什么}

## 输入文件（tempdir 隔离用）
- {文件或目录的相对路径，如 Assets/Scripts/UI/SomePanel.cs}
- {支持目录级别声明，如 Assets/Config/}

## 输出文件（tempdir 隔离用）
- {agent 会修改或创建的文件相对路径}
- {完成后会从临时目录回写到项目目录}

## 输入
{需要读取/分析的文件或信息}

## 预期产出
{需要产出什么文件或修改}

## 步骤建议
1. {步骤1}
2. {步骤2}

## 依赖
- 依赖任务: {无 / task-NNN}
- 前置条件: {需要什么条件才能开始}

## 上次审计反馈（仅重试时存在）
{上次审计发现的问题和修复建议}
```

## Phase 4: task-NNN/result.md

```markdown
# 任务 {NNN} 执行结果

## 执行摘要
{一段话总结做了什么}

## 详细步骤
### 步骤 1: {描述}
- 工具: {使用了什么工具}
- 分析: {分析了什么}
- 产出: {产出了什么}

## 产出物清单
- {文件路径}: {修改/新建} — {说明}

## 遇到的问题
- {问题}: {解决方案}

## 执行元信息
- 开始时间: {ISO8601}
- 结束时间: {ISO8601}
- 耗时: {秒}
- 工具调用次数: {N}
```

## Phase 5: task-NNN/audit.md

```markdown
# 任务 {NNN} 审计结果

## VERDICT: PASS / FAIL

## 逐条检查
- [x] 标准1: 通过 — {说明}
- [ ] 标准2: 未通过 — {说明}

## 铁律检查
- [x] 铁律1: 通过
- [ ] 铁律2: 未通过 — {说明}

## 问题清单（仅 FAIL 时）
1. {问题} — 严重程度: {高/中/低} — 建议: {修复方向}

## 总结
{审计结论}

## 审计元信息
- 审计时间: {ISO8601}
- 审计 agent session: {session_id}
```

## Phase 5: task-NNN/audit_verdict.json

```json
{
  "verdict": "PASS",
  "passed": true,
  "score": 0.95,
  "issues": [
    "审计 agent 原始软问题或业务问题"
  ],
  "criteria_results": [
    {
      "criterion": "验收标准描述",
      "passed": true,
      "evidence": "具体文件/输出/行为证据"
    }
  ],
  "harness_diagnostics": [
    {
      "type": "schema_correction",
      "severity": "blocking",
      "message": "verdict 为 PASS 但 criteria_results 中有 passed=false，已降级为 FAIL",
      "source": "schema_validator"
    }
  ],
  "new_quality_findings": [
    {
      "criterion": "原验收标准遗漏的新 blocking 标准",
      "blocking": true,
      "evidence": "具体文件/输出/行为证据",
      "why_existing_criteria_insufficient": "为什么现有 criteria 不足",
      "suggested_check": "下一轮 checker 如何复审"
    }
  ]
}
```

- `issues[]` 保留兼容字段，只承载业务问题或审计软备注。
- `harness_diagnostics[]` 承载 schema/parser/fallback/gate 等框架诊断；`type` 为必填稳定分类字段，`source` 仅为可选调试来源。
- `criteria_results[].passed=false` 和 `new_quality_findings[].blocking=true` 且带 evidence 时，才会进入 discovered findings/criteria；普通 `issues[]` 不自动提升。

## Phase 5: acceptance/discovered-findings.jsonl

每行一个 append-only 事件；同一 `hash` 的最后一条事件决定当前状态。

```json
{"task_id":"t1","timestamp":"2026-05-09T12:00:00+08:00","source":"audit","criterion":"配置导出必须覆盖新增字段","severity":"blocking","evidence":"ConfigExporter.cs 缺少 X 字段","suggested_check":"复审导出字段清单","status":"pending","hash":"sha256-normalized-criterion-and-evidence"}
{"task_id":"t1","timestamp":"2026-05-09T12:30:00+08:00","source":"audit","criterion":"配置导出必须覆盖新增字段","severity":"blocking","evidence":"checker 复审通过","status":"resolved","hash":"sha256-normalized-criterion-and-evidence"}
```

- `status` 支持 `pending` / `resolved` / `superseded`。
- `hash` 使用 SHA-256 归一化，不新增 SHA-1 去重规则。
- `discovered-criteria.md` 是当前 pending promoted criteria 的渲染视图；读取兼容旧格式 `- [task_id @ timestamp] issue text` 和新格式 `- [task_id] criterion` + 缩进元数据。

## audit.jsonl 事件格式

每行一个 JSON 对象:
```json
{"timestamp": "ISO8601", "event": "mission_created", "mission_id": "uuid"}
{"timestamp": "ISO8601", "event": "phase_advanced", "from": "PLANNING", "to": "EXECUTING"}
{"timestamp": "ISO8601", "event": "task_started", "task_id": "task-001", "attempt": 1}
{"timestamp": "ISO8601", "event": "task_completed", "task_id": "task-001", "duration_sec": 120}
{"timestamp": "ISO8601", "event": "task_timeout", "task_id": "task-002", "session_id": "uuid"}
{"timestamp": "ISO8601", "event": "audit_pass", "task_id": "task-001"}
{"timestamp": "ISO8601", "event": "audit_fail", "task_id": "task-002", "feedback": "..."}
{"timestamp": "ISO8601", "event": "task_retry", "task_id": "task-002", "attempt": 2}
{"timestamp": "ISO8601", "event": "mission_completed", "summary": "5/5 tasks passed"}
```

## Phase 4: task-NNN/transcript.ndjson

完整的 NDJSON 事件流，每行一个 JSON 对象，由 agent_runner 在流式读取时实时追加。
保留 agent 的全部工具调用、分析思考过程和输出文本，用于事后审计和问题排查。

```jsonc
// assistant 事件 — agent 的一个 turn
{"type": "assistant", "message": {"content": [{"type": "text", "text": "分析代码..."}, {"type": "tool_use", "name": "Read", "input": {"file_path": "..."}}]}}
// tool_result 事件 — 工具执行结果
{"type": "tool_result", "content": [{"type": "text", "text": "文件内容..."}]}
// result 事件 — 最终结果
{"type": "result", "subtype": "success", "session_id": "uuid", "result": "任务完成", "num_turns": 8, "total_cost_usd": 0.12}
```

## Phase 4: task-NNN/heartbeat.json

实时心跳文件，由 agent_runner 在每次工具调用后原子写入（tmp + rename），供外部监控。

```json
{
  "task_id": "task-001",
  "pid": 12345,
  "status": "running",
  "turn": 5,
  "tool_count": 12,
  "last_tool": "Read({\"file_path\": \"src/main.cs\"})",
  "last_tool_at": "2026-04-08T10:30:00+08:00",
  "elapsed_sec": 120.5
}
```

---

## 上下文分配示例

根据 SKILL.md Phase 3 的"上下文分配判断树"，以下是正反例对比。

### 正例（应该放的位置）

| 信息内容 | 正确位置 | 理由 |
|---------|---------|------|
| 项目技术栈、命名约定、公共 API 规范 | `shared-context.md` | 所有任务 agent 都需要了解 |
| 某个特定配置文件的字段说明（仅 task-003 用） | `tasks/task-003/context.md` | 仅一个任务引用，放 shared 会增加无关任务的干扰 |
| "所有产出文件必须通过 check_tsv_format.py 校验" | `acceptance/criteria.md` | 审计 agent 的验收依据 |
| "禁止使用 --ours/--theirs 覆盖 TSV 文件" | `acceptance/iron-rules.md` | 禁止性约束，硬性规则 |

### 反例（不应该这样做）

| 错误做法 | 错误原因 | 正确做法 |
|---------|---------|---------|
| 把每个任务的专属算法细节写入 `shared-context.md` | 无关任务 agent 读到噪音，上下文膨胀 | 写入对应 `task-NNN/context.md` |
| 把全局验收标准写入每个 `task-NNN/context.md` | 更新维护困难，容易不一致 | 写入 `acceptance/criteria.md`，审计 agent 自动读取 |
| 把"不能用 Python 糊弄"这类铁律写入 `shared-context.md` | worker agent 容易忽视，审计 agent 也不一定会读 | 写入 `acceptance/iron-rules.md`，审计 prompt 强制注入 |
| 在 `task-NNN/context.md` 中复制粘贴 shared-context.md 全文 | 内容重复，任何修改要改 N 处 | 只在 task context 中引用"详见 shared-context.md"，或放公共部分到 shared |

---

## task 级 acceptance_criteria 字段

### 字段说明

`add_tasks` 的每个 task dict 可携带可选字段 `acceptance_criteria`（字符串），用于表达该子任务专属的验收要求。

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `acceptance_criteria` | `str` | `""` | 任务级验收标准，审计时注入 audit prompt，与全局 `acceptance/criteria.md` 取 AND 关系 |

### 合并语义（AND）

审计 agent 同时读取以下两个来源，两者均须满足才能判定 PASS：

1. **全局标准**：`acceptance/criteria.md`（Phase 2 生成，覆盖所有任务）
2. **任务级标准**：`task["acceptance_criteria"]`（仅对本任务生效）

若任务级标准与全局标准有重叠，以**更严格**的约束为准；若有冲突，以任务级标准为准（任务知道自己的细节）。

### 示例

```python
mission.add_tasks([
    {
        "id": "task-001",
        "name": "生成校验脚本",
        "acceptance_criteria": (
            "生成的 Python 脚本必须通过 `python -m py_compile` 无报错；\n"
            "脚本必须包含对 npc_id 外键的 referential integrity 校验。"
        ),
    },
    {
        "id": "task-002",
        "name": "运行校验并输出报告",
        # 不携带 acceptance_criteria → 仅适用全局标准
    },
])
```

### 注意事项

- 空字符串（默认值）表示无任务级附加标准，审计仅依据全局 `criteria.md`。
- 该字段存储在 `mission.json` 的 task 条目中，可通过 `MissionState.get_task(task_id)["acceptance_criteria"]` 读取。
- 不要把铁律写入 `acceptance_criteria`；铁律应放 `acceptance/iron-rules.md`，由 orchestrator 强制注入所有 audit prompt。
