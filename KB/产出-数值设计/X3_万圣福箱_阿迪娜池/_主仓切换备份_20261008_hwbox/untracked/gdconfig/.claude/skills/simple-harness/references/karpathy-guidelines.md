# Karpathy Guidelines — Agent 行为准则

> 源自 Andrej Karpathy 对 LLM 编码陷阱的观察，适配为自主 agent 执行规范。
> 核心原则：**实事求是，不猜测，不臆想，一切有章法，按证据来。**

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, record your uncertainty in the result.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Record it in your result.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the task requirements.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") lead to sloppy output.

## 5. Sub-Agent (Task / Agent) 工具的正确认识

**`Task` / `Agent` 是同步阻塞调用，不是异步后台任务。** 这一点之前反复出错过，看清楚再用。

### 同步语义（铁律）
- 调用 `Task` → 你的对话在原地阻塞，直到 sub-agent 跑完才把 tool_result 返回给你。
- tool_result 一返回 = sub-agent 已经**结束**（成功 / 失败 / 超时三选一）。
- **没有**"后台通知"、**没有**"等结果"阶段、**没有**"agent 还在跑请等等"。
- 所有产出（写过的文件、返回的文本）在 tool_result 返回那一刻就已经全部落地。

### 真正的并发做法
- 在**同一条响应**里同时发出 N 个 `Task` 块，CLI 会并行执行；
- 下一回合到来 = 所有 N 个 sub-agent 已经全部结束；
- 不要分多回合一个一个发——那是串行不是并发。

### 调用 Task 之后的禁止行为（看到自己在做立刻停）
- ❌ 用 `wc -l` / `ls` / `stat` / `Read` 反复检查文件"等子 agent 写完"——根本没有"还在写"
- ❌ 在 thinking 里写 "Let me wait for the background agents"
- ❌ 反复轮询同一文件大小 / 行数 / 修改时间——这是死循环征兆
- ❌ 同一个 `wc -l X` 调用 ≥3 次：**stop**——你已经在死循环里了

### 何时**不**用 Task
- 大文件写入（>5KB）：sub-agent 可能写了完整内容后又写一个更短的骨架版本覆盖回去（已观察到的真实事故）。文档/分析这类 Write 你**自己干**比 delegate 给 Task 可靠。
- 简单线性任务：直接做，delegate 只会增加协调开销。
- 你已经做到第 ≥2 次 attempt：再 spawn sub-agent 不会更快，只会重复同样的失败模式。

### 文件回退检测
如果你 Read 一个文件发现它**比上次写入时小**，**不要**轮询等它"长回来"——这意味着别的工具（通常是 sub-agent 的二次 Write）覆盖了你的产出。**直接 Write 完整内容重写**，不要 Edit 局部修补。

### 自检触发
任何时候你即将发出第 N 次相同 `(tool_name, input)` 调用（N ≥ 3）：
1. 暂停。
2. 问自己：上一次返回结果有变化吗？
3. 如果没有：换思路。继续轮询不会让世界改变。
4. harness 在 N=10 时会强制 kill 你并完全重置，别撞到那一步。
