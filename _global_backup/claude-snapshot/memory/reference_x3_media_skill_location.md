---
name: reference-x3-media-skill-location
description: x3-media 活 skill 位置 + 版本控制现状（活目录无 git，但 ClaudeWeeklyBackup 每周一自动镜像进 ADHD_agent 仓快照）
metadata: 
  node_type: memory
  type: reference
  originSessionId: 3f4fffaf-4635-47a9-8c65-604b98a228ff
---

# x3-media skill 位置与版本控制现状

**活的 skill（实际生效、要改就改这里）**：`C:\Users\linkang\.claude\skills\x3-media\`
- 结构：`SKILL.md`（Type Router 表 = 注册 type 的地方）+ `references/type-*.md`（每个 type 一份工作流）+ `scripts/` + `config.json`（grfal_cookie）。
- 加 type 的范式 = 写 `references/type-<key>.md` + 在 SKILL.md「Type Router」表加一行 + 在 description 触发词补词（可选放复用脚本到 scripts/）。

**版本控制现状（2026-07-13 更新）**：
- 活目录本身不在任何 git 仓（home 目录 `.git` 已删，见 [[reference-disk-migration-20260713]]）。
- 但 git 里有**自动周镜像**：计划任务 **ClaudeWeeklyBackup**（每周一 12:00，`C:\ADHD_agent\scripts\weekly_global_backup.ps1`）把整个 `.claude`（memory/agents/hooks/settings.json/skills 文本类文件≤512KB）robocopy /MIR 到 `C:\ADHD_agent\_global_backup\claude-snapshot\`，当晚 18:00 PushADHD commit+push。2026-07-13 核实快照与活 skill 一致（早前"停在 2026-06-03 需手动同步"的说法已过时）。

**How to apply（改完 skill 收尾）**：改 `.claude\skills\` 下任何 skill 后，活目录是唯一真身；周一自动镜像会兜底，但**周一 12:00 之后的改动要等下周一才进快照**——重大改动当周想保命，可手动跑一次 `weekly_global_backup.ps1` 再 push ADHD_agent 仓。

**已固化的相关改动**：2026-06-25 给 x3-media 加了 `ui_reskin` type（改造现有界面出效果图：真组件拼装→AI reskin 五步法+横竖转换variant），见 `references/type-ui-reskin.md` + 脚本 `scripts/gen_ui_reskin_template.py`。
**项目仓内也有一份方法快照（给 x3-project 同事）**：`C:\x3-project\docs\UI_Reskin_Workflow\`（五步法01+实操附录02+Morphix prompt库03+方法论源04；commit `2213babbad0 X3NEW- docs: add UI reskin workflow`）。**已 push 到 `origin/dev_festival`，但只在该节日 feature 分支，未合入主线 `dev`**（2026-06-25 核实：`git branch -r --contains 2213babbad0` 只返回 origin/dev_festival）。要进 dev 需走 dev_festival 的 MR 合并。2026-07-11 补核：本地 `circus-homeland-port` 分支上该目录可见（实存 4 个文件，无 README/scripts）；⚠️ x3-project 仓内 `.claude\skills\x3-media\references\` 副本**没有** `type-ui-reskin.md`（旧版本），查 ui_reskin 一律以活 skill `C:\Users\linkang\.claude\skills\x3-media\references\type-ui-reskin.md` 为准。出图方法论本体见 `KB\方法论\Morphix换皮工具逆向_prompt库.html` 及 `KB\方法论\X3_AI出图工作流…`。教学包自包含范式见 [[feedback_teaching_pack_self_contained]]。

## ⚠️ x3-media 的 media-worker **只提交不轮询**，父 agent 必须自己收尾（2026-08-24 周年庆两次实证）

派 media-worker 生图时，即使 prompt 里明确写了「轮询到完成再交回」，worker 也会
**提交给 GRFal 后按自己的 Step 4.5 协议直接交回**，并声明该协议**覆盖**派发指令里的 loop-poll 要求。
表现 = 父 agent 收到 `TASK_DONE ... reroll_pending_poll` 之类的返回，**产出目录里没有成品**。

**实证两次**：
- W4 海盗那批 7 个 worker 全是这样，最后是父 agent 自己用 `poll_grfal.py` 轮询到完成、
  再自己 finalize task json 和 `history.jsonl`。
- 头衔框那个 agent 也一样：`duration 419s`、返回「Polling started in the background」，
  产出目录只剩 `_raw\` 和 `参考图\`，没有成品。

**做法**：
1. 派发 prompt 里**别指望 worker 会 loop-poll**，把「轮询 + 后处理 + 落地 + 自查」明确写成**父 agent 自己的活**。
2. 父 agent 收到 worker 交回后，用 skill 里的 `poll_grfal.py` 从自己这边轮询到出图。
3. **验收判据 = 产出目录里有没有合规成品文件**（PIL 量尺寸/mode/alpha），
   **不是** worker 返回里那句 `TASK_DONE`／`success`。这跟
   [[feedback_verification_end_to_end]] 里「别信通知的 exit code、要读真实产物」是同一类。
4. 主会话侧：agent 报完成但目录空 = 正常，`SendMessage` 让它续跑收尾即可（名字/ID 都能续）。

## `generate_image` 已改成**异步**：`call_grfal.py` 只回 task_id，必须自己轮询（2026-08-24 实证）

调用返回的是 `{"status":"pending","task_id":...}`，**不是图**。要拿到图必须：
```
python <x3-media>/scripts/poll_grfal.py <task_id> <outdir> <fname> <tries>
```
带 sleep 循环轮询到 `completed` 再下载（bearer token 在 `~/.config/grfal-api/token_store.json`）。
这条和上面那条「media-worker 只提交不轮询」是**同一个根因的两个层面**：
底层 API 异步化了，worker 的协议又是「提交完就交回」，所以**轮询的责任落在派发方**。
⇒ 派 worker 生图时，prompt 里就把「轮询 + 下载 + 后处理 + 落地 + 自查」写成派发方自己的活。


## ☠不透明活动底图（bg/banner）派 x3-media 要**显式关掉透明化硬规则**（2026-09-18 通行证 banner 实证）

SKILL.md 的「★透明化硬规则」默认对 icon/uiframe/march_emoji 等一律
「绿幕出图 → `remove_background` → `verify_transparency` 必过」。
但**活动界面主视觉（`ActvOnline[22]ActvImg` 那类 bg）在项目里是 RGB 不透明**
（现役 `img_Activity_anniv_fund_bg.png` = 540×500 RGB），
照默认规则跑会把整张底图抠成透明、还卡在 verify 闸门上反复重出。

**做法**：派 task 时在 `params.postprocess` 和 `params.notes` 里**双处显式写**
「keep OPAQUE, do NOT run remove_background, do NOT run verify_transparency」，
并给出现役同位资产的尺寸/mode 作为判据。type 用 `general`（没有 bg 专属 type）。

## ☠gpt 图生图恒返 **2048×2048 正方形**，目标非方形时「裁 or 压」要看画面贴不贴边（2026-09-18）

同一批四张返图全是 2048×2048，而目标 540×500（27:25）。
- **画面四边贴边**（拱框/装饰边框直接压在画布边沿）⇒ **不能 center-crop**，会切掉顶部拱顶饰件；
  直接 `resize((540,500))` 纵向压 7.4%，肉眼不可辨，是正解。
- 只有主体居中、四周有留白的图才允许先裁再缩。
⇒ 落盘前必须 PIL 量一次尺寸 + 看一眼贴边情况再决定裁法，别无脑套 center-crop。
（旧记录「请求1080×1920返941×1672」说的是**不足目标**要先 `upscale_image`；这次是**超出**目标，两种都要判。）
