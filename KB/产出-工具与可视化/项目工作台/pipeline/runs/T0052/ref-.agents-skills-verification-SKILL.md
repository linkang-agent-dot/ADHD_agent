---
name: verification
description: 在提交代码或创建PR前，若需声明工作已完成、问题已修复或测试通过，请先运行验证命令并确认输出结果——任何成功声明均须以实际证据为前提，始终做到“证据在前，断言在后”。
---

# Verification Before Completion

## Overview

Claiming work is complete without verification is dishonesty, not efficiency.

**Core principle:** Evidence before claims, always.

**Violating the letter of this rule is violating the spirit of this rule.**

## The Iron Law

```
NO COMPLETION CLAIMS WITHOUT FRESH VERIFICATION EVIDENCE
```

If you haven't run the verification command in this message, you cannot claim it passes.

## The Gate Function

```
BEFORE claiming any status or expressing satisfaction:

1. IDENTIFY: What command proves this claim?
2. RUN: Execute the FULL command (fresh, complete)
3. READ: Full output, check exit code, count failures
4. VERIFY: Does output confirm the claim?
   - If NO: State actual status with evidence
   - If YES: State claim WITH evidence
5. ONLY THEN: Make the claim

Skip any step = lying, not verifying
```

## Common Failures

| Claim | Requires | Not Sufficient |
|-------|----------|----------------|
| Tests pass | Test command output: 0 failures | Previous run, "should pass" |
| Linter clean | Linter output: 0 errors | Partial check, extrapolation |
| Build succeeds | Build command: exit 0 | Linter passing, logs look good |
| Bug fixed | Test original symptom: passes | Code changed, assumed fixed |
| Regression test works | Red-green cycle verified | Test passes once |
| Agent completed | VCS diff shows changes | Agent reports "success" |
| Requirements met | Line-by-line checklist | Tests passing |
| Self-written checker is clean | An assertion that the artifact **actually ran / rendered** | Checker output "no problems found" |

## Red Flags - STOP

- Using "should", "probably", "seems to"
- Expressing satisfaction before verification ("Great!", "Perfect!", "Done!", etc.)
- About to commit/push/PR without verification
- Trusting agent success reports
- Relying on partial verification
- Thinking "just this once"
- Tired and wanting work over
- **ANY wording implying success without having run verification**

## Rationalization Prevention

| Excuse | Reality |
|--------|---------|
| "Should work now" | RUN the verification |
| "I'm confident" | Confidence ≠ evidence |
| "Just this once" | No exceptions |
| "Linter passed" | Linter ≠ compiler |
| "Agent said success" | Verify independently |
| "I'm tired" | Exhaustion ≠ excuse |
| "Partial check is enough" | Partial proves nothing |
| "Different words so rule doesn't apply" | Spirit over letter |
| "My own check script reports clean" | It only tests the dimensions you thought of. It cannot report a dimension it never looks at |

## Key Patterns

**Tests:**
```
✅ [Run test command] [See: 34/34 pass] "All tests pass"
❌ "Should pass now" / "Looks correct"
```

**Regression tests (TDD Red-Green):**
```
✅ Write → Run (pass) → Revert fix → Run (MUST FAIL) → Restore → Run (pass)
❌ "I've written a regression test" (without red-green verification)
```

**Build:**
```
✅ [Run build] [See: exit 0] "Build passes"
❌ "Linter passed" (linter doesn't check compilation)
```

**Requirements:**
```
✅ Re-read plan → Create checklist → Verify each → Report gaps or completion
❌ "Tests pass, phase complete"
```

**Agent delegation:**
```
✅ Agent reports success → Check VCS diff → Verify changes → Report actual state
❌ Trust agent report
```

## X3 项目补充 · 验证器自身的盲区（Verifier blind spots）

上面各节管**要不要验证**；本节管**验证手段本身在骗你**。以下四类的共同特征：命令跑了、输出看着是绿的、结论却是错的 —— 因为盲区不会喊疼。

### 1. 存在性检查禁用 `grep | head -N` 截断

判定「某常量 / 字段 / 方法是否已存在」时 **`head` 会截断掉排在后面的真实命中**，于是得出"不存在"、重复追加一遍 → C# 报 `CS0102` 重复定义。

```bash
grep -c 'ITEM_TYPE_MECHA_DUNGEON' path/to/StorageConst.cs   # ✅ 计数，不截断
grep -n 'ITEM_TYPE_MECHA_DUNGEON' path/to/StorageConst.cs   # ✅ 全量带行号
grep -n 'ITEM_TYPE_MECHA_DUNGEON' path/to/*.cs | head -5    # ⛔ 可能截掉真命中
```

**"不存在"是最容易假阴性的一类结论** —— 它同时要求「搜对了范围」和「没被截断」。来源：本仓历史踩坑（撞 `CS0102`），本会话未复现。

### 2. 自建检测器要先抽样验精度，再信它的数字

自己临时写的扫描脚本（正则 / AST / 自查器）报出的**数字**，在信它之前先做两件事：

1. **抽样读原文** —— 随机取 3-5 条命中，回到源文件确认确实是那回事（不是正则多吃了一行、不是匹配到注释里）
2. **检查有没有命中自己注入的文本** —— 若脚本的判据字符串同时出现在它自己生成的报告 / 日志 / 说明里，会自我命中，凭空造出计数

同一个会话里连续错报四次的实证记录在案（来源：本仓历史，本会话未复现）。这条与上面 `Self-written checker is clean` 是**两回事**：那条讲"没覆盖到的维度"，这条讲"覆盖到了但数错了"。

### 3. 编译验证要核 dll 时间戳，`0 error` 不等于编译发生了

`0 error CS` 有可能是 **`CoreCompile` 整个 target 被跳过**（增量判定认为无需重编），此时你的改动**根本没参与编译**。

```bash
ls -l --time-style=full-iso <output>/GameMainLogic.dll <改动的源文件>.cs
```

**判据：dll 的 mtime 必须晚于所有改动源文件的 mtime。** 只看 `0 error` 的行数、不核时间戳，等于没验。来源：本仓历史踩坑，本会话未复现。

### 4. 「我没做过」不等于「没做成」

断言「某环节未完成」（proto 没生成 / DK 没注册 / dll 没推 / 表没导）之前，**先 grep 产物**，别凭"我这个会话没操作过"推断：

| 断言 | 该查的产物 |
|---|---|
| proto 没生成 | `Auto_*.cs` / `CSSharedHotfix/Common/Protos/*.cs` 存在性与 mtime |
| 配置表没导 | `Res/Config/**/*.bytes` mtime |
| DK 没注册 | `Display_*.asset` / `DisplayKeyConfig.cs` 的常量 |
| dll 没更新 | dll mtime（见上条） |

共享仓库里**别人可能早就做了**。来源：本仓历史踩坑，本会话未复现。

## 客户端纯规则（`client/Assets/Scripts/Rules/`）

- 这里的代码只能用 BCL，开服时间、当前时间等由调用方传入。`qa/ClientRules.Tests` 单独编译该目录：引用 UI/Unity/`G`/配置表直接编译失败，`BannedSymbols.txt` 禁用环境时钟与无种子随机数。
- 验证：`python scripts/check_client_rules.py`（pre-commit 对暂存快照自动跑）。它只证明规则计算正确；调用方接线仍要编译，界面结果仍要实机看。
- pre-commit 只在 Rules 目录、`qa/ClientRules.Tests` 或脚本变化时跑；调用方（适配层）改动不触发，接线要自己补 Unity 编译。启用 hook、依赖与手工命令见 [Git hooks 安装说明](../../../docs/git-hooks-setup.md#客户端纯规则快检)。
- 迁入一条规则：把它读的全局状态改成参数（配置传值或委托，不传配置对象），命名空间 `Logic.Rules`，原处只留取数并调用的适配层；先写一个与提取前算法逐一比对的用例（照搬旧实现），再补边界。用例用 NUnit，与 EditMode 同写法。

## 客户端 Meta 收发流程（`client/Assets/Tests/EditMode/MetaFlow/`）

- 适用：改动或 bug 落在「Meta 发请求 → 收 Ntf/Ack → 改数据 / 发事件 / 再发包」上，含请求中状态、超时、断线重连。不必起服、不必进 Play Mode。
- 写法：EditMode 用例里用 `MetaFlowHarness`（`Create` / `AddMeta` / `Receive` / `SentLast` / `Watch` / `UseClock`+`Advance` / `DestroyPlayer` / `Reconnect`），用法见该目录 [README](../../../client/Assets/Tests/EditMode/MetaFlow/README.md)，`Regression/` 和 `TroopCompleteNtfTests` 共 10 个历史 bug 的写法可抄。它截获真实的 `SendGameMsg` 发包、按真实 `[MsgHandler]` 注册表投递回包；漏挂 `[MsgHandler]` 会直接报错，而线上只记日志后丢掉。
- 断言看真实发出的包和对外状态，不读修复时才加的私有字段（那种断言在修复前因字段不存在而失败，证明不了现象）；改了逻辑要能说出「修复前哪条断言失败」。
- 跑：`x3dev.ps1 test -Session <会话> -Platform EditMode -Filter <用例类>`，或本机 Editor 的 Test Runner。它只证明 Meta 层收发与状态；界面结果仍要实机看。
- 测不了：WndMgr 弹窗（Push/Show 在 EditMode 打 Error 日志）、TGS 聊天发送（不走 NetManager）、`ClientBoot` 登录流程。这些落到 Play Mode / 实机。

## Why This Matters

From 24 failure memories:
- your human partner said "I don't believe you" - trust broken
- Undefined functions shipped - would crash
- Missing requirements shipped - incomplete features
- Time wasted on false completion → redirect → rework
- Violates: "Honesty is a core value. If you lie, you'll be replaced."

## When To Apply

**ALWAYS before:**
- ANY variation of success/completion claims
- ANY expression of satisfaction
- ANY positive statement about work state
- Committing, PR creation, task completion
- Moving to next task
- Delegating to agents

**Rule applies to:**
- Exact phrases
- Paraphrases and synonyms
- Implications of success
- ANY communication suggesting completion/correctness

## The Bottom Line

**No shortcuts for verification.**

Run the command. Read the output. THEN claim the result.

This is non-negotiable.