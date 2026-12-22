---
name: x3-config-review
description: >-
  X3 配置审查唯一入口（严格 SOP，主会话不许自己写「重点查什么」）。从清单原文（换皮开工清单 must-check、节日 BUG 库+历史单索引、
  节日总检清单、质量闸门清单）拼出逐条台账，派子代理逐条填「结论+证据」，脚本验收台账完整才算审完。
  触发词：审查、审查一下、审核配置、检查配置、复查、再查一遍、过一遍、还有啥BUG、还有什么问题、有没有BUG、配置有没有问题、
  节日配置审查、上线前审查、review 配置、帮我看看这批配置、查一下XX活动配得对不对。
  边界：只审不改；修走 x3-config-export / x3-config-mr；封包前总检的提单核对/真机仍在 x3-festival-precheck（它的机检本 skill 会自动跑）。
---

# X3 配置审查 SOP

**为什么有这个 skill**：2026-10-26 万圣集市勋章回收按钥匙价多补约 1.41 亿钻。规则早就写在 must-check.md 和 BUG 库里，
但每次审查都是主会话临时写提示词、自己列「重点查」，列的全是关联性（引用/断链/文案），清单没人读，事故复发。
⇒ 本 skill 的核心约束：**审查查什么由清单决定，不由主会话决定。**

## 铁律
1. **不许自己写审查重点**，不许删减、改写、概括 `prompt_partN.md`。派子代理时 prompt 参数 = 该文件全文原样。
2. **台账不过 `verify_ledger.py` = 审查没完成**，不许向用户报「审完了」「没问题」。
3. 新教训只写进清单文件（`build_review.py` 的 `SOURCES` 里那几份），**不许只写在 memory 或会话里**——写在别处的规则审查读不到。
4. 主会话不自己审自己的改动；子代理结论有疑问时，拿证据复核，不许凭印象推翻。

## 步骤（每步都要做，不跳）

**1. 定范围**（问不清就问用户，不猜）：节日用 `--group`（ActvGroup 号，多个逗号分隔），零散活动用 `--ao`；`--ref` 默认 `origin/dev_festival`，审别的分支照实传。
（2026-10-27 起 build_review 会按 ActvGroupSchedule 把「随宿主开、没 GroupId」的子活动闭包带进范围——10-26 万圣审查就是这样漏了扭蛋庆功积分 101044；打印的活动数会比只按组圈的多。）

**2. 拼台账**：
```
python C:\Users\linkang\.claude\skills\x3-config-review\scripts\build_review.py --group <组> [--ao <AO>] --ref <ref>
```
产出目录默认 `C:\ADHD_agent\KB\_自动流水\配置审查\<时间>\`：`ledger_part1~4.csv` + `prompt_part1~4.md` + `precheck.md`（机检，已预填 PC-* 行）+ `meta.json`。
把脚本打印的「范围 N 个活动 / 条目 M」原样告诉用户。

**3. 派子代理**：一条消息里并行派 4 个 `general-purpose` 子代理，第 N 个的 prompt **只写一句**：
`先用 Read 读取 <产出目录>\prompt_partN.md 全文，然后严格照它执行，不要做文件以外的任何事。`
不加任何自己的话、不转述内容（转述就是在改写清单）。

**4. 验收**：
```
python C:\Users\linkang\.claude\skills\x3-config-review\scripts\verify_ledger.py <产出目录>
```
- ❌ → 把缺的条目 ID 原样发回对应子代理（SendMessage 续跑），补完再验，直到 ✅。
- ✅ → 进第 5 步。

**5. 复核「不通过」**：每条拿证据里的表/行/commit 自己 `git show` 看一眼确认属实（子代理可能误报）；属实的保留，误报的在台账里改「通过」并写复核证据，再跑一次 verify。

**6. 报告**（中文、先结论）：**先按问题去重再报**——台账行≠问题（10-26 实测 97 行不通过 ≈ 35～40 个问题：同一坑会在 5 份清单各占一行，勋章回收一项就 18 行）。报告分三块：①真问题清单（合并后，每条列关联条目ID）②「未核」条数（需真机/日志/线上服列表，交 QA）③「历史单无修复提交」条数（交研发确认）。再附产出目录路径。修不修由用户定。

**7. 回写**：本轮新发现、清单里没有的坑 → 写进对应清单文件（配置类 → must-check.md；玩法类 → bug_library_by_type.md §2 复查项；能机检的 → precheck.py 加一项），下次审查自动带上。

## 清单来源（改位置只改 build_review.py 的 SOURCES）
| 来源 | 文件 | 抽法 |
|---|---|---|
| must-check | `C:\ADHD_agent\.cursor\x3-config-library\must-check.md` | 每个条目行 |
| precheck-list | `x3-festival-precheck\references\checklist.md` | 每个 `- [ ]` |
| bug-lib | `x3-festival-precheck\references\bug_library_by_type.md` | §1 通用 G-xx + 本范围 ActvType 的 §2 复查项 |
| bug-index | `x3-festival-precheck\references\_bug_index.md` | 本范围 ActvType + 非 ActvType 维度的 A/B 级历史单。**build_review 拼台账前自动查新鲜度，缓存超 7 天就先重拉 Jira，重拉失败直接退出**（12-14 发现索引停在 10-26 没人发现）。新玩法上线前先在 `bug_library.py` 的 FAMILIES 加 ActvType + 关键词，否则这个玩法一条历史单都匹配不到 |
| gate-config / gate-festival | `C:\ADHD_agent\.claude\quality-gate\config-checklist.md` / `festival-review-checklist.md` | 每条规则（含「价值对账」） |
| 机检 | `x3-festival-precheck\scripts\precheck.py` | 自动跑，BLOCK/OK 预填 |
