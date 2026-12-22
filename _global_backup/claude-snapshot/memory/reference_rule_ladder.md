---
name: reference-rule-ladder
description: 铁律升级台账——高代价规则从「写在memory靠记得读」逐级升到清单/工具/hook拦截;新增铁律先来这登记级别
metadata:
  node_type: memory
  type: reference
  originSessionId: 3a3a82c4-bc94-4e47-8fbb-5ec5c636373a
  modified: 2026-10-26T09:08:24.352Z
---

# 铁律升级台账（L0 → L3）

> 2026-10-26 建。思路：规则越写越多但执行靠「窗口读到+想起来」；把**事故代价高**且**能机判**的规则往上升，让 CLAUDE.md/memory 越写越薄。
> - **L0 文档**：只在 memory/CLAUDE.md · **L1 清单**：进 skill 检查清单（x3-config-review 的 SOURCES 等），审查子代理逐条过 · **L2 工具**：有脚本直接判对错/默认就做对 · **L3 拦截**：hook 违反即拦
> - L3 统一入口 = `C:\Users\linkang\.claude\scripts\rule_gate.py`（PreToolUse Bash|PowerShell；加规则=RULES 加一项+本表登记；绕过=命令带 `RULE_GATE_ALLOW=<id>`，仅用户同意时）。另有 `x3_config_isolation_gate.py`（主仓配置撞车）、`hooks/block_grfal.py`。
> - 新踩的高代价坑：先在这登记一行（哪怕 L0），再决定升不升。

| 规则 | 事故/代价 | 现级 | 落点（已核） | 下一步 |
|---|---|---|---|---|
| 手动导表必带 `config_source=new` | 读废弃老仓，导出旧数据 | **L3**+L2 | rule_gate `jolt-old-repo`（拦 `python …jolt_export.py` 与不带 config_source 的 jolt excel）；`jolt_verify.py` 默认附加 | — |
| x3-project worktree 必须稀疏（`--no-checkout`） | 全量一次写 10~18G，11-02 两次写爆 C 盘 | **L3** | rule_gate `x3-full-worktree`（只管 Claude；Codex 靠 LESSONS 条） | — |
| 别用独立 Unity 开 `x3p-wt-*` | 铺满 client + Library 5~6G | **L3** | rule_gate `x3-unity-on-worktree` | — |
| 已迁 tsv 的表禁跑 `xlsx_to_tsv.py` | tsv 改动被 xlsx 旧值覆盖 | **L3** | rule_gate `xlsx2tsv`（仓自带 git hook 内部调用不受管，那是仓机制） | — |
| 老仓 `C:\x3\gdconfig` 禁用 | 读到旧配置 | 物理消除 | 10-26 实查目录已不存在 | — |
| 主仓配置多窗口撞车 | 改动互相冲掉 | **L3** | `x3_config_isolation_gate.py` | — |
| 配置审查必须做数值审查（单价→给多少→总敞口） | 万圣勋章多补 1.41 亿钻 | L1 | must-check / config-checklist / festival-review-checklist 均含（10-26 核） | ⏭ L2 候选：敞口计算脚本（行级 单价×数量×可领人数，超阈值标红） |
| DebtRecycle 扣回按当前余额封顶 | 扣成欠账 | L1(+部分L2) | 同上三份清单含；ClaudeX3MedalDebtLoop 已封顶（据 memory，未复核代码） | ⏭ L2 候选：回收导入表生成器内置 min(应扣,余额) |
| 建号前查 dev+df+qa 三分支 / Reward id 别 max+1 | 撞号、奖励静默吞 | L0 | F:id_collision_yield_to_earlier | ⏭ L2 候选：三分支取号工具 |
| X2 SheetID 必须 `resolve` 现解 | 静默返回 P2 数据 | L0 | CLAUDE.md | ⏭ L3 候选：hook 拦 X2 场景下手写 SheetID（判据难，待设计） |
| 宽表按英文字段名定列 | 改错列 | L2 | `x3_tsv_cols.py` | — |
| 发布影响拆服务端/客户端两项 | 笼统说「要整包」 | L2 | `x3_mr_effect_check.py` | — |
| 外发 HTML 图片内嵌 | 别人打不开图 | L2 | `html_inline_assets.py` | — |
| Unity Play 中别写 .cs | 重编卡死 | L0 | F:no_cs_edit_during_play | 判 Play 状态难，暂留 |
| 严禁「演」工具调用 / 回复中文 | 假数据 / 体验 | L0 | 不可机检 | 留 L0 |

## 变更记录
- 2026-10-26：建表；新增 rule_gate.py 两条 L3（jolt-old-repo / xlsx2tsv），测试 11 例全过 + 线上实拦验证。
- 2026-11-02：新增 L3 两条（x3-full-worktree / x3-unity-on-worktree），6 例全过 + 线上实拦（测试命令本身被拦）。起因：同日 C 盘两次写爆（regatta 全量 worktree 18G、bf-week3-mech 独立 Unity 13G）。
