---
name: reference-session-transcript-archaeology
description: 「我记得之前聊过X」怎么从 session jsonl 里考古挖回来（2026-09-09 挖回上周丢掉的抢购方案实证）
metadata: 
  node_type: memory
  type: reference
  originSessionId: 5790abd8-04b9-4633-bff8-b71ee5960b77
  modified: 2026-09-09T07:06:03.178Z
---

# 从 session transcript 考古：「我记得之前聊过 X」

**2026-09-09 实战**：用户说「上周讨论过限时抢购钻石档改版，改了几版」——KB 文档里只有旁证、
配置里是旧值。最后从 session jsonl 里把整份 11 档方案原文挖回来了。

## 存在哪

    ~/.claude/projects/<项目目录名>/*.jsonl        ← 每个 session 一个文件
    ~/.claude/projects/<项目目录名>/<sid>/subagents/*.jsonl   ← 子agent 单独存

本机项目目录 = `C:\Users\linkang\.claude\projects\C--Users-linkang\`（当时 64 个 jsonl，最大 29MB）。

## 三步定位法

**① 用命中数扫出候选 session**（别一上来就读，文件几十 MB）
```bash
for f in *.jsonl; do n=$(grep -c '关键词' "$f"); [ "${n:-0}" -gt 0 ] && \
  printf "  %-40s %s 次  %s\n" "$(basename $f .jsonl)" "$n" "$(stat -c '%y' "$f" | cut -c1-16)"; done
```
命中次数最高的那个基本就是主战场。本案「钻石档」在目标 session 命中 19 次、其它多为 1-2 次。

**② 组合关键词收窄**——单个词命中太多时，用「A.{0,200}B」把两个概念绑在一起：
```bash
grep -c '钻石档.\{0,200\}加速\|加速.\{0,200\}钻石档' "$f"
```
本案这一步直接从 29 个候选缩到 2 个。

**③ 用 `grep -o` 提取上下文，别用 python 解析 JSON**
```bash
grep -o '.\{0,80\}钻石档.\{0,160\}' "$f" | head -8      # 先看有没有
grep -o '最终货架.\{0,2200\}' "$f" | head -1 | sed 's/\\n/\n/g'   # 再整段拉出来
```
☠ **`\n` 在 jsonl 里是转义的两字符**，提取后要 `sed 's/\\n/\n/g'` 才好读。

## ☠ 踩过的坑

- **别写 python 逐行 `json.loads` 提取**：内容分散在 `message.content[].text`、`tool_use.input`、
  `tool_result.content[]` 好几处，漏一处就"命中 19 次却只提取到 2 条"。**grep -o 无脑但可靠**。
- **`stat -c '%y'` 的修改时间 ≈ session 最后活动时间**，可以用来对齐"上周三左右"这种模糊描述；
  但一个 session 可能横跨几天，别当成开始时间。
- **☠ 命中数「假热点」：每个 session 开头都注入了 skill 描述 + CLAUDE.md + MEMORY.md**，
  关键词只要是这些注入块的**子串**，就会在几乎所有 session 命中、且次数接近 → 看着像热点其实是噪声。
  2026-09-14 实证：搜「造界面」，10 个 session 各命中 3-8 次，**全部来自 x3-media skill 描述里的「改**造界面**出效果图」**，
  真实讨论一条没有。**判据 = 各 session 命中数接近且分布均匀（而非一个 19 次、其余 1-2 次）= 注入噪声**。
  破法：① 定候选后**先 `grep -o` 看一眼命中长什么样**再决定要不要读（30 秒识破）；
  ② 换更长的独有词组 / 加前后字做边界；③ 命中全落在 skill 描述段就直接判「没聊过」，别继续挖。
- 大 session（29MB）grep 一次要几秒，`for` 循环扫 64 个约 30-60 秒，可接受。

## 🔴 但真正的教训是：不该需要考古

那份方案讨论完，最后一句是「**记进决策记录？**」——**没人答，方案就丢了**：
既没进 `_块A_ID台账与决策记录.md`，也没落配置，一周后线上还是旧数值。

⇒ **方案一旦拍板（哪怕只是口头「就这样」/「行」），当场写进决策记录，不要问、不要等确认**
（CLAUDE.md 的「归纳是默认动作别问」就是说这个，见 [[feedback_new_tool_announce]]）。
判据：**如果这个会话现在断掉，明天有人能不能只看 KB 就把配置落对？** 不能就是没记够。

## Codex 窗口的产物/拍板记录（2026-09-23 补）
Claude 会话里搜不到的，多半是在 Codex 窗口做的：`~\.codex\sessions\YYYY\MM\DD\rollout-*.jsonl`。
- 先 `grep -rl <task_id或文件名>` 定位；`session_meta.payload.thread_source="subagent"` 的是 media-worker 子线程，**拍板在主线程**（`parent_thread_id` 指向的那个文件）。
- 取用户原话：`type=="response_item"` 且 `payload.type=="message" && role=="user"`（或 `event_msg/user_message`）。
- ☠ Git Bash 下 python 打中文会乱码 ⇒ `PYTHONIOENCODING=utf-8` 输出到文件再 Read；☠ heredoc 里写正则会被吃反斜杠 ⇒ 脚本用 Write 落文件再跑。
- Codex 的媒体产物只在 `C:\ADHD_agent\GRFal返图台账\<日期>\<task_id>\`；已拍板但没下载的，用 `x3-media\scripts\poll_grfal.py <grfal_task_id> <outdir> <fname>` 补拉（服务端结果至少保留 5 天，09-18 的 09-23 仍能拉）。
