# dispatch-protocol：x3-media 异步任务协议（主/子 agent 单一事实来源）

> 主 agent 与 `media-worker` 子 agent 都按本文档协作。schema 改动必须同步更新本文件。

---

## 1. 状态机

```
       派发                   开始执行
pending ────► (worker 接管) ────► running
                                     │
                ┌────────────────────┼────────────────────┐
                ▼                    ▼                    ▼
            success              failed              needs_auth
         （成功落盘）          （重试 1 次仍失败）   （Cookie 过期，专用终态）
```

- 主 agent 仅写入 `pending`
- worker 在 Step 2 改 `running`，在 Step 5 改终态（success/failed/needs_auth）
- `pending → success` 跳过 `running` 视为协议违反（worker 必须先标 running）

---

## 2. task json schema

文件路径：`state/tasks/<task_id>.json`

`<task_id>` 格式：`yyyyMMdd-HHmmss-<4字符随机十六进制>`，例：`20260509-143022-a7f3`

完整 schema：

```json
{
  "schema_version": 1,
  "task_id": "20260509-143022-a7f3",
  "status": "pending | running | success | failed | needs_auth",
  "type": "skill_icon | card_gallery | march_emoji | dynamic_march_emoji | achievement_badge | game_video | ui_extract | activity_icon | effect_texture | general",
  "user_prompt": "用户原话或主 agent 整理后的语义化描述",
  "goal": "一句话：这个产物为了什么、什么算好（worker 写终态前必须对照，见 §9.5）",
  "params": {
    "model": "gpt | gemini | nano-banana | flux | vidu | ...",
    "reference_images": ["<本地路径或 URL>"],
    "output_dir": "<绝对路径，必填>",
    "output_filename": "<可选，工作流自定>",
    "postprocess": "<type 专属后处理标识，如 skill_icon_256_edge | ui_extract_individual | none>",

    "<其他 type 专属字段>": "..."
  },
  "started_at": null,
  "finished_at": null,
  "result": {
    "saved_to": [],
    "candidates": [],
    "history_lines_appended": 0,
    "backend": null
  },
  "error": null,
  "retry_count": 0,
  "created_by": "main-agent"
}
```

### 字段说明

| 字段 | 写入方 | 必填 | 说明 |
|---|---|---|---|
| `schema_version` | main | ✅ | 当前固定 `1`，未来兼容性保留 |
| `task_id` | main | ✅ | 派发时生成，全局唯一 |
| `status` | main + worker | ✅ | 主只写 pending；worker 写其他 |
| `type` | main | ✅ | Type Router 中的 type key |
| `user_prompt` | main | ✅ | 用户原话或精炼后描述（中英文皆可） |
| `goal` | main | ✅ | 一句话目标：产物为了什么、什么算好。**验收条款服务于它，不许倒过来**（§9.5） |
| `params` | main | ✅ | 完整执行参数；worker 仅按这里的字段执行 |
| `params.output_dir` | main | ✅ | 必须是绝对路径，默认 `%USERPROFILE%\Downloads` |
| `params.reference_images` | main | 视情况 | 涉及 X3 角色时**必填**（已在 Skill 通用工作流强制） |
| `started_at` | worker | — | ISO8601 含时区，worker Step 2 写 |
| `finished_at` | worker | — | ISO8601 含时区，worker Step 5 写 |
| `result.saved_to` | worker | 成功必填 | 完整本地路径列表 |
| `result.candidates` | worker | 有返图必填 | 每张返图一条 `{url, local_path, width, height}`；**failed 也必填**，见 §9.1 |
| `result.history_lines_appended` | worker | 成功必填 | 写入 history.jsonl 的行数 |
| `result.backend` | worker | 成功必填 | `grfal` 或 `art-skills` |
| `error.message` | worker | 失败必填 | 简短错误说明 |
| `error.step` | worker | 失败必填 | `auth` / `generate` / `download` / `postprocess` / `history` |
| `retry_count` | worker | — | API 调用累计重试次数（0 或 1） |
| `created_by` | main | — | 固定 `"main-agent"`；将来支持 `--resume <id>` 时改 `"resume"` |

---

## 3. 主 agent 派发模板（伪代码）

```python
import json, datetime, secrets, pathlib

def dispatch_task(type_key: str, user_prompt: str, params: dict) -> str:
    ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    rand4 = secrets.token_hex(2)
    task_id = f"{ts}-{rand4}"

    task = {
        "schema_version": 1,
        "task_id": task_id,
        "status": "pending",
        "type": type_key,
        "user_prompt": user_prompt,
        "params": params,
        "started_at": None,
        "finished_at": None,
        "result": {"saved_to": [], "history_lines_appended": 0, "backend": None},
        "error": None,
        "retry_count": 0,
        "created_by": "main-agent",
    }

    # state/tasks 是 skill 内的相对路径，主 agent 按 skill 根目录拼出实际位置
    path = pathlib.Path(SKILL_ROOT) / "state" / "tasks" / f"{task_id}.json"
    path.write_text(json.dumps(task, ensure_ascii=False, indent=2), encoding="utf-8")

    # 主 agent 调用 Agent 工具：
    # Agent(
    #     subagent_type="media-worker",                # 通用 worker，由 SKILL_ROOT 区分 skill
    #     run_in_background=True,
    #     prompt=f"TASK_ID={task_id}\nSKILL_ROOT=C:\\Users\\caoxinying\\.claude\\skills\\x3-media",
    #     description=f"x3-media {type_key} {task_id}",
    # )

    return task_id
```

主 agent 必须在派发后立即在对话里告知用户：

```
已派发 N 个任务：
- a7f3  skill_icon  铁匠/火焰锤击
- b1c2  skill_icon  铁匠/旋风斩
完成后通知。继续提需求？
```

---

## 4. worker 接收输入

主 agent 调用 Agent 工具时，prompt 必须传**两行**：

```
TASK_ID=<task_id>
SKILL_ROOT=<absolute skill root path>
```

例：

```
TASK_ID=20260509-143022-a7f3
SKILL_ROOT=C:\Users\caoxinying\.claude\skills\x3-media
```

- `TASK_ID` 用于在 `<SKILL_ROOT>/state/tasks/<TASK_ID>.json` 定位本次任务
- `SKILL_ROOT` 让通用 `media-worker` 知道当前任务隶属哪个 skill（x2-media / x3-media / …），所有 SKILL.md、references、scripts、state、history 路径都从这里拼出

worker 的所有上下文都从 task json + skill 文件读取，主 agent **不要**在 prompt 里塞其他参数副本（信息冗余且容易不一致）。

---

## 5. task-notification 触达后主 agent 必做项

> 🔴 **完成通知 = 交付链的起点，不是回合终点**（2026-08-12 事故固化：三张图 success 送达后主对话原地收尾，通知躺了 5 分钟等用户来问）。

1. 读 `state/tasks/<task_id>.json`
2. 按 `status` 行动：
   - `success`：**立即接管交付链，不等用户催**——① view_image 逐张验收（内容/构图/与 `goal` 对照）；② 同批多张做横向一致性对比；③ 合格 → 继续原任务的下一环（集成进 Demo/归档/派后续任务），不合格 → 按 §9 返修；④ 全链走完才向用户交付：`✅ 任务 <id> 完成，已验收：<结论>，已保存：<saved_to>`。只播报"已保存"就停 = 协议违反。
   - `failed`：`❌ 任务 <id> 失败（<error.step>）：<error.message>。重试 / 改参数 / 跳过？` **若 `result.candidates` 非空，必须同时列出候选图清单（台账路径+实测尺寸），failed ≠ 图作废，见 §9**
   - `needs_auth`：`⚠️ 任务 <id> Cookie 过期。请运行 scripts/get_grfal_cookie.py 刷新；完成后告诉我"Cookie 已刷新"，我会自动重派该任务。`
3. **不要**重新读 SKILL.md 或 type-*.md 来"二次校验"——worker 已写好结果
4. **不要**回头主动调 call_grfal 修复 failed 任务的生成本身——按上面的选项让用户决定
5. **回合收尾前查在途**：还有 pending/running 任务时，主对话不得静默结束回合——要么 `wait_agent` 等到完成接交付链，要么明确告诉用户"N 个任务在跑，完成后我自动接管验收"再收尾。完成通知到达时如果没有活跃回合，下个回合开头第一件事就是补交付链。

---

## 5.5 ★worker「假交还」：报了 TASK_DONE 但没写终态、产物也没落盘（2026-09-04 实踩）

**现象**：worker 的收尾话术是「我先停手，等后台 poller 通知完成后再下载并写终态」——
然后它就结束了。task json 停在 `status=running`，输出目录里**一个文件都没有**，
那个所谓的后台 poller 也不会回来接活。

**判据（主 agent 收到 task-notification 后必查两样，别信 worker 的自述）**：
1. `state/tasks/<id>.json` 的 `status` 是不是终态（success / failed / needs_auth）
2. `params.output_dir` 里**有没有真的出现产物文件**

`pending_poll` 是**协议允许**的中间交还（提交完 GRFal、轮询三次仍 running），
它和「假交还」的区别只有一个：pending_poll 会明确给出 `_grfal_task_id` 重连锚点且 task 仍待续派；
而假交还是**声称自己在等别的东西**。两种都要主 agent 续派，但假交还必须**同时纠正它的做法**。

**修法**：`SendMessage` 给同一个 agentId（保留上下文，不新建 task_id），明确要求：
- 「**在你自己这一轮里**用 `--check-task` 轮询到 completed，每轮 sleep 30-60s，最多 20 分钟」
- 「**不要再起后台 poller 让别人等你**」
- 「20 分钟仍未完成，就把最后一次 check 的**原始响应**贴进 `error.message` 再交还，别只写结论」
- 「别动输出目录里已有的其它版本文件」


### 5.5b 惯犯记录：光在协议里写不管用，派发 prompt 里必须点名封堵（2026-09-07）

同一天 **4 个不同 worker 犯了 5 次**同一个毛病，其中 3 次是在派发 prompt 里
**已经写了「⚠️轮询纪律：不要起后台 poller 然后结束回合」之后**照犯。
它每次换一个说法给自己找台阶：
- 「等后台 poller `br1gvv8d5` 通知完成后再下载」
- 「等 300s 定时器跑完再继续，暂停在此」
- 「我先停手，等后台 job `bklsgcl06` 的实际完成通知」

⇒ **通用禁令拦不住它，它只把「poller」这个词当禁忌，换个名词就绕过去了。**

**派发 prompt 里要这样写（把出口逐个堵死）**：
> 在你自己这一轮里用 `--check-task` 轮询到 completed，每轮 sleep 30-60s，最多 N 分钟。
> **不要起后台 poller、不要起后台 job、不要设定时器、不要说"等通知"然后结束回合**——
> 你起的后台任务的通知不会回到你手里，只会让任务永远卡在 running。
> 真到 N 分钟还没好，才按 pending_poll 协议交还，并把最后一次 check 的**原始响应**贴进 `error.message`。

**主 agent 侧的心理预期**：长视频任务**默认按"要打回一次"排时间**，别当成一次就能拿到结果。
收到 task-notification 先查两样客观物（终态 + 产物落盘），别读它的自述。

**worker 侧规矩**：worker 不得把「等待」外包给自己起的后台任务后就结束回合。
要么在本回合内轮询到终态，要么按 pending_poll 协议交还（写 `_grfal_task_id` + 保持 running）。

## 6. 重派（resume）协议

用户刷新 Cookie 后说"Cookie 已刷新，重派 a7f3"：

1. 主 agent 读 `state/tasks/a7f3.json`，确认 `status == needs_auth`
2. 主 agent 改写：
   - `status = "pending"`
   - `started_at = null`
   - `finished_at = null`
   - `error = null`
   - `retry_count = 0`
   - `created_by = "resume"`
3. 主 agent 派一个新 worker（同一个 task_id）：
   ```
   Agent(subagent_type="media-worker", run_in_background=True, prompt="TASK_ID=a7f3\nSKILL_ROOT=C:\\Users\\caoxinying\\.claude\\skills\\x3-media")
   ```

不要新生成 task_id——这样能在历史里看到"原任务 + 重派"的连续性。

---

## 7. 历史归档

- 完成（success/failed/needs_auth）的 task json 在 `state/tasks/` 保留 7 天
- 超过 7 天的归档到 `state/archive/<yyyy-MM>/<task_id>.json`（P1，可手动）
- `state/history.jsonl` 永久保留，由各 worker 在成功后追加

---

## 8. 主 agent 进度查询响应模板

用户问"现在有几个任务在跑？" / "活跃任务" / "list tasks"：

```
glob state/tasks/*.json
filter status in (pending, running)
sort by started_at asc
```

输出示例：

```
进行中 2 个：
| task_id              | type        | 描述              | 状态     | 已耗时   |
|----------------------|-------------|-------------------|----------|----------|
| 20260509-143022-a7f3 | skill_icon  | 铁匠/火焰锤击     | running  | 2分15秒  |
| 20260509-143108-b1c2 | game_video  | 战斗演示          | running  | 8分02秒  |
```

近期完成（24 小时内）可加一段 `tail`：

```
近期完成 3 个：
- a1b2 ✅ skill_icon 已保存到 ...
- c3d4 ✅ activity_icon 已保存到 ...
- e5f6 ❌ ui_extract 失败：Cookie 过期
```

---

## 9. 返图验收协议（🔴 2026-08-11 柳柳卡面事故固化，主/worker 都必须遵守）

事故复盘：GRFal 实际返图成功且含成品级好图，但 worker 因任务 params 里写了「原生尺寸 ≠ 1360×2048 即 mark failed、禁一切后处理」把整单判死，图只留 TEMP 不落盘；主 agent 只读 task json 的 `failed` 就告诉用户"不能用"，全程零 view_image，还把用户报的结果 ID 映射错到另一张图上坚称"比例不对"。用户被迫自己去 GRFal 翻好图。以下四条防复发：

### 9.1 返图全量落盘（铁律）

- worker 拿到 GRFal 结果后，**无论验收是否通过**，第一步把每张返图下载到台账目录：
  `C:\ADHD_agent\GRFal返图台账\<yyyyMMdd>\<task_id>\<GRFal结果时间戳>_<index>_<实测宽x高>.png`
- 同时在 task json 的 `result.candidates` 逐张登记 `{url, local_path, width, height}`——**failed 也必填**。
- `failed` 的语义只是「未自动定稿」，**绝不等于图作废**；返图只要落了台账就永远可被用户捞回。台账目录按日期自然归档，定稿后由主 agent 把选中图复制进正式产出目录（原样复制，不再经 AI）。

### 9.2 尺寸不符 = 留候选待决，不是判死

- **已知现象**：GRFal gpt 后端请求 `2:3` 时，原生可能返 **720×1280**，也可能返 **1360×2048**（2026-08-11 同晚两种都出现过）——原生尺寸不完全受控是常态。
- 原生尺寸不达标 **≠ 任务失败**：图先落台账并标注实测尺寸，然后由主对话按**该案交付标准**决定走向——若案子允许后处理则走 grfal 官方工具（resize / upscale / outpaint）并注明"经官方后处理，源图见台账"；若案子要求原生直出（如纪念卡大卡面硬规则），则重 roll 生成，但已出的候选图仍保留在台账不清理。
- 「禁裁」的正确解读 = **禁止主/子 agent 本地私自裁图**；不得扩大成禁 grfal 官方后处理。
- **禁止**把「原生尺寸必须精确等于目标尺寸否则 mark failed 且不落盘」这类自杀式验收写进任务 params——验收可以严，落盘和候选保留不许省。

### 9.3 视觉验收必做（数字门槛不能替代眼睛）

- worker 写终态前，必须 **view_image 逐张看过候选图**（内容对不对、构图完不完整），视觉结论写进 checkpoint/error.message，不许只报尺寸数字。
- 主 agent 对任何图发表「尺寸 / 比例 / 能不能用」结论前，必须 view_image 该文件本人，或核对台账里**该文件**的实测宽高记录；禁止凭 task json 状态、worker 转述或记忆断言。
- 用户报 GRFal 结果 ID（如 `1786453857.5647192-2`）时，先在台账/URL 里精确对号再回答；对不上就直说"对不上号"，**不许猜映射**。

### 9.4 定稿权在用户

- 有候选图时，主 agent 的播报格式 = 候选清单（台账路径 + 实测尺寸 + 一句视觉描述），让用户挑；主 agent 不得以数字门槛替用户枪毙视觉成品。
- 内容安全拦截：允许**一次**软化重试（改措辞不改需求）；两次都被拦时把疑似触发的 prompt 段落原文报给用户裁决，不许自行判"这个方向产不出来"。
- **🔑 被拦 ≠ 无图（2026-08-12 实证）**：GRFal 生成管线**先出图并上传 GCS 桶 fluxlora（png+meta.json），之后才在结果交付层做安全裁决**——被拦任务 `/api/async/result` 返回 `success:false, result:null`，但 `/api/async/status` 多为 `completed`，图完好在桶里（网页历史看到的就是它们）。所以收到安全拦截时必做：①查 `/api/async/status/<grfal_task_id>`；②status=completed 则跑 `python <SKILL_ROOT>\scripts\grfal_rescue.py <grfal_task_id>` 按 created→updated 时间窗从桶捞图落台账；③把捞回的候选连同 meta.json 的 prompt 一起报给用户裁决。status 未 completed 或窗口真没文件，才是"生成前被拦、无图"。

### 9.5 目标下传与最小禁令（治"完美官僚"病，2026-08-11 补）

事故根因之一：worker 只拿到机械验收条款、不知道任务为了什么，于是"合法地失败"（严格按条款判死好图）成了它的最优解。三条对治：

- **目标必须下传**：主 agent 派发时 task json 必填 `goal`（一句话：产物为了什么、什么算好）。worker 写终态前必须对照 goal 自问一句"这个结果对目标意味着什么"——产物达标但数字门槛不过 = 落台账 + error.message 里写明"产物可用，仅 X 不符，建议选项 A/B"，**不许写成裸 failed**。
- **必挂条款先顶回**：worker 开工读 params 时，若发现验收条款与后端已知行为冲突（按条款必挂，如"原生尺寸必须精确等于 X"撞上 §9.2 已知现象），**不空跑到死**——立即 checkpoint 报回主对话说明冲突和建议，再按能推进的最合理方式执行或标 failed(step=params)。
- **用户纠正 = 最小范围禁令**：用户批评某个手段（如"别自己裁"）时，主 agent 写进 params 的禁令只覆盖被点名的手段本身，**必须带适用范围，禁止扩大成全类避让**（"别裁"≠"禁一切后处理"）。拿不准范围就问用户，不许按最保守解释静默执行。

## 5.6 ★worker 因 API 错误暴死时，**先查 GRFal 提交没有，别重新生成**（2026-09-07 实操）

同一批两个 worker 连续暴死，都不是 worker 逻辑问题：
- `403 Request not allowed (authentication_failed, model: claude-sonnet-5)`
- `429 You've hit your session limit · resets 7pm (model: claude-opus-5)`（换 opus 重派后照样撞）

**关键**：worker 死前**已经把任务提交到 GRFal 并把 `_grfal_task_id` 写进 task json 了**
（协议要求「提交后立刻记锚点」，这时候就是它救命的地方）。

**处理顺序（别跳）**：
1. 查 task json：`status` 和 **`params._grfal_task_id`**
2. `_grfal_task_id` 非空 ⇒ 生成任务**在后端还在跑/已完成**，重派时**明确写「不要重新提交生成」+ 给出锚点**
   —— 省掉一次生成（gpt 出图一轮 5-6 分钟 + 额度）
3. `_grfal_task_id` 为空且 `status=pending` ⇒ 确实没提交过，从头做
4. 输出目录有没有产物是最终判据（同 §5.5）

**模型选择**：子 agent 的可用模型会变（sonnet-5 报 403、opus-5 撞额度都遇到过）。
额度类错误（429）等重置后原模型即可；权限类（403）换一个模型重派。
**别把这两类错误当成 worker 写错了去改 prompt。**
