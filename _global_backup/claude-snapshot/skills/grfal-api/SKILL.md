---
name: grfal-api
description: |
  GRFal AI media tools via direct HTTP API — image/video/3D/audio generation & processing + creative pipelines. Use for ANY AI media request:
  画图/生成图片/P图/修图/文生图, 视频生成/文生视频/视频编辑/视频延长/视频下载, 抠图/超分/扩图/换背景/擦除/蒙版编辑,
  3D模型/PBR材质/绑骨/mixamo动画, TTS/配音/语音合成/音色克隆/配音剧场, 音乐/音效/BGM/人声分离/音频分析,
  语音转文字/转录/字幕/语音识别/ASR,
  lipsync/face swap/virtual try-on/LoRA训练, sprite sheet/精灵图/分镜拓展/storyboard, 全景图/panorama,
  一键出片/全自动成片/游戏广告视频, seedance/即梦/豆包视频/happyhorse/grok video.
  Triggers: "grfal", "generate image", "generate video", "upscale", "remove background", "3D model", "AI art".
  Also handles GRFal bug reports, skill feedback, and maintainer requests to triage or fix GRFal feedback issues.
  (Full trigger vocabulary: §Trigger vocabulary at the end of this SKILL.md — description 只保留高频词，防 system-prompt 截断。)
---

# GRFal API - Direct HTTP Tool Calling

Call ~60 GRFal AI tools via HTTP POST（图像 / 视频 / 3D / 音频生成与处理 + 创意管线）。完整 schema（80+ 工具，含 admin 管线与内部积木）见 `GET /api/tools`。

## Quick Start

Replace `<skill_path>` with the base directory provided by the system (shown as "Base directory for this skill: ...").

### 1. 首次使用：登录认证

遇到「未认证，请提供有效的 Bearer token 或登录 session」错误时运行：

```bash
python "<skill_path>/scripts/call_grfal.py" --auth-bootstrap
```

自动打开浏览器 → 在浏览器中登录 GRFal → 脚本自动获取 token 并缓存到 `~/.config/grfal-api/token_store.json`（30 天自动续期）。超过 30 天没用，重跑一次即可。

### 2. 调用工具

```bash
python "<skill_path>/scripts/call_grfal.py" --tool generate_image --params "{\"prompt\": \"a cute cat\", \"model\": \"gpt\", \"num_images\": 1}"
```

> **必须用绝对路径调脚本。** 禁止 `cd <dir> && python call_grfal.py` 模式（会被 exec preflight 拦截），始终写全 `python "<skill_path>/scripts/call_grfal.py"`。

无缓存 token 时脚本会自动触发浏览器授权（等同 `--auth-bootstrap`），输出：

```
{"info": "No token available. Starting automatic device flow authorization..."}
{"info": "Browser opened for authorization."}
```

此时告知用户 **「请在浏览器中完成授权」** 并等待（建议 timeout 设 120s+），授权后脚本自动继续。

## Critical Rules

1. **Schema is authoritative — 先查 live schema 再传参。** 别凭记忆写参数名：`--tool-schema <name>` 直接打印该工具的 `description` / `params`（type / `required` / `enum` / `default`）/ `examples`。`examples` 是 canonical 输入形状——copy-and-mutate 优于试错。`references/tool_catalog.md` 只是便捷快照，可能落后于部署，以 live schema 为准。
2. **Never invent tool names.** 用 `--list-tools` 枚举（读 live `/api/tools`，服务器不可达才落静态兜底）。工具集随部署变化。
3. **失败先读 `validation_errors`。** enum 错值 / 缺 required 字段会以结构化 `{"field", "code", "allowed", "got"}` 条目返回——按 `allowed` 修正后直接重试，不要转头问用户。
4. **文件输入优先级：URL > 本地文件 > base64。** 公网 URL 省掉整个 base64 往返；只有真本地文件才用 `--file key=path`。
5. **长任务天然异步。** 视频 / 3D / 训练等服务端标记 `long_running`，调用立即返回 `task_id` 而不阻塞——**保存它**，用 `--check-task <task_id>` 轮询（详见 [Long tasks](#long-tasks--background-polling)）。
6. **stderr 出现 `skill_update` 就处理。** 脚本落后于服务端推荐版本时，退出前往 stderr 打一行 `{"skill_update": {level, current, latest, message, command}}`，stdout 结果不受影响：
   - `level: "recommended"`：本次结果照常交付，回复末尾提醒用户有新版，并附上 `command`（`git -C "<skill 目录>" pull --ff-only`）。
   - `level: "required"`：当前版本低于服务端最低兼容版本。先运行 `command` 更新，再重试刚才的调用。更新失败（本地有冲突或改动）就如实告诉用户，不要 reset 或 stash。

## GRFal 反馈

用户要求反馈，或调用中发现可复现的工具缺陷、文档与实况不符、缺失能力时，按 [反馈提交与处理](references/feedback.md) 整理最小复现、实际与预期表现、建议修复。用户明确要求提交或同意后，用 `--report-feedback` 送往维护队列并返回 Issue 编号。处理已有反馈也从同一说明进入，维护者确认后再修复和提 PR。

## Endpoints & Reachability

默认 API 地址：`https://grfal.tap4fun.com`（公司内网 DNS）。可用 `--url` 或环境变量 `GRFAL_API_URL` 覆盖。**选 URL 前先确认可达性：**

| Channel | URL | When it works |
|---------|-----|---------------|
| Intranet domain (default) | `https://grfal.tap4fun.com` | On the company intranet (internal DNS resolves it). |
| Intranet direct | `http://172.20.90.45:6018` | Only when your machine has intranet routing to `172.20.90.45`. ⚠️ External dev machines typically reach **only SSH (22)** — port 6018 is **not** exposed publicly (`curl` hangs / returns `000`); don't default to this off-intranet. |
| Cloudflare Tunnel (public) | `https://<random>.trycloudflare.com` | From the public internet. It is a **quick tunnel via `grfal-tunnel.service`, so the URL is temporary/random and changes on every service restart.** Fetch the current one live: `ssh root@172.20.90.45 "cat /tmp/tunnel_url.txt"`. |
| SSH fallback | `http://127.0.0.1:6018` (from the prod host) | For diagnostics: `ssh root@172.20.90.45`, then `curl 127.0.0.1:6018/...` (localhost is always reachable), or enter the venv and call `backends`/`features` directly. Also the channel for logs / restart. |

> Deploy: `172.20.90.45` (root), systemd `grfal` (:6018) + `grfal-tunnel` (public tunnel).

<details>
<summary>Advanced: auth internals & overrides</summary>

**Auth 优先级**（高→低）：CLI `--bearer-token` → env `GRFAL_BEARER_TOKEN` → 本地缓存 → 自动 refresh → 浏览器 device flow。

Token 缓存：`~/.config/grfal-api/token_store.json`（access token 12h，refresh token 30d 自动续期）。

Headless/CI 环境：`--auth-bootstrap`（从活跃 web 登录 session 引导）或 `--set-refresh-token <token>`（手动落一个 refresh token）。

其他开关：`--public-url`（重写结果 URL 前缀；`--public-url none` 关闭重写）、`--insecure`（跳过 SSL 校验，自签证书用）、`--no-auth-interactive`（禁用浏览器弹窗授权）。
</details>

## Calling Conventions

### Result envelope

```json
{"success": true, "result": ["https://...url1.png"], "backend": "fal"}
{"success": false, "error": "descriptive error message"}
{"success": false, "error": "参数校验失败: ...", "validation_errors": [
  {"field": "model", "code": "enum", "allowed": ["gpt", "gemini", "flux"], "got": "dalle"},
  {"field": "prompt", "code": "required"}
]}
```

`result` 里的 URL 可直接下载。出现 `validation_errors` 时按条目修字段（enum 用 `allowed`、required 补值）后重试——这类错误不需要升级给用户。

### File inputs

| Method | Usage | When |
|--------|-------|------|
| **URL (recommended)** | `--params "{\"image_paths\": [\"https://...\"]}"` | File already has a public URL |
| **Local file** | `--file image_paths=C:\path\image.png` | Local file, auto-converts to base64 |
| **Base64 inline** | `--params "{\"image_paths\": [\"data:image/png;base64,...\"]}"` | Already have base64 |

同一 key 传多个文件：`--file image_paths=file1.png --file image_paths=file2.png`

### Long tasks & background polling

一切经由单一端点 `POST /api/tasks {tool, params, wait}`，永远返回单信封 `{success, task_id, status, result?, long_running?}`（2026-06 single-envelope API）：

| What happens | Envelope | Script behavior |
|--------------|----------|-----------------|
| Short tool finishes within the wait window (60s) | `status: completed/failed` + `result` inline | Prints the result — one round trip |
| Tool is `long_running` (server forces `wait=0`, echoes `long_running: true`) | `status: pending` | **Background mode**: prints `task_id`, you poll with `--check-task` |
| Short tool exceeds the window | `status: running` | Polls `GET /api/tasks/{id}` to completion transparently |

**路由完全由服务端决定**（按各工具的 `long_running` flag）——脚本不持任何工具名单，与 v2 SPA / PS 插件同一规则。任务执行 DBOS 持久化，服务器重启不丢。信封轮询发生在连接兜底**之后**，轮询期的网络抖动绝不会重提交任务。

**`--timeout` 是轮询预算**（多久后放弃轮询、带 resume 提示返回 task_id），不是 submit socket 超时——submit 请求固定在 `wait+30s`（约 90s）超时，因为服务端最多挂住连接 `wait` 秒。Submit 重试只对「可证明未受理」的失败生效（connection refused / DNS / SSL 握手）；请求中途 reset 或超时会标记 `submitted_maybe`、**绝不经 fallback 重发**——服务端每个 POST 铸新 task_id，盲重发等于把同一长任务跑（并计费）两次。

**Background mode**（对任何 `long_running` 工具自动生效）：
- 调用立即返回 `task_id`，用 `--check-task` 轮询——不占 30 分钟长连接
- `--sync`：原地阻塞轮询到完成（仅对短工具覆盖有意义）
- `--submit-only`：强制后台（`wait=0`），对短工具也生效

```bash
# 任何 long_running 工具 → 后台提交（立即返回 task_id）
python "<skill_path>/scripts/call_grfal.py" --tool video_avatar --params "..."
# → {"task_id": "video_avatar_xxx", "note": "... long_running ... 用 --check-task 轮询"}

# 查状态 / 取结果
python "<skill_path>/scripts/call_grfal.py" --check-task video_avatar_xxx
# → {"status": "running"} OR {"success": true, "result": "..."}

# task_id 丢了？列最近任务（GET /api/tasks；可选 status 过滤，--list-limit 控制条数）
python "<skill_path>/scripts/call_grfal.py" --list-tasks            # all recent
python "<skill_path>/scripts/call_grfal.py" --list-tasks running    # running / pending / completed / failed
# → {"success": true, "count": N, "tasks": [{"task_id", "tool_name", "status", "model", "prompt", ...}]}
```

**Agent 处理长任务的标准流程**：提交拿到 `task_id` → **保存它** → 告知用户「任务已提交 (task_id: xxx)，几分钟后回来看」→ 2-5 分钟后 `--check-task` 轮询 → 未完成则约定下次检查，完成则交付结果。

### Discovering tools & schemas

```bash
# 枚举 live registry（工具名）
python "<skill_path>/scripts/call_grfal.py" --list-tools

# 打印单个工具的完整 live schema（params + examples）——传参前先跑这个
python "<skill_path>/scripts/call_grfal.py" --tool-schema generate_video

# 列服务器 Mixamo 动画包（generate_3d / rig_model 的 animation="mixamo:<id>"）
python "<skill_path>/scripts/call_grfal.py" --list-animations
```

`--tool-schema` 读 `GET /api/tools`，永远反映当前部署的注册表（比 `references/tool_catalog.md` 新）；名字打错会给出近似建议。

**3D 动作 ID 按提供商分开发现**：
- **Meshy 人形动作**（传 `meshy:N`）：离线索引 [references/meshy_animation_index.md](references/meshy_animation_index.md) 仅作候选，可能落后于服务器目录；当前项目配置 678 项，ID 不连续，不按区间猜号。`generate_3d` 选 Meshy 并启用 rig，或 `rig_model(model="meshy")`。
- **Mixamo 动画包**（Tripo 模型，传 `mixamo:<id>`）：随美术补货变，跑 `--list-animations` 运行时查，别写死。
- **Hyper3D 动作**：调用 `list_hyper3d_animations`，把返回 ID 传给 `rig_model(model="hyper3d", animation_presets=[...])`；单次最多 10 个。不能混用 Meshy/Tripo/Mixamo 的 ID。

## Tool Selection Guide

按任务选工具。详细参数读 [references/tool_catalog.md](references/tool_catalog.md)，拿不准就 `--tool-schema <name>` 查 live schema。

### 图像生成与编辑

| Task | Tool | Key Params |
|------|------|------------|
| Text/image → image | `generate_image` | prompt, model (default: **gpt** = gpt-image-2.5 flare; `edit_profile=multi_round` 多轮改稿走 sunburst), reference_images, background(auto 按 prompt 判透明底) |
| NSFW realistic photo | `generate_image` | prompt, model=**zimage** (t2i + i2i 单图，built-in LoRA, no safety checker) |
| NSFW gen/edit with multi-ref | `generate_image` | prompt, model=**klein** (Flux 2 Klein 9B + NSFW v2 LoRA，t2i + 编辑 ≤4 参考图, no safety checker) |
| Stylized text-to-image (ref = style guide) | `generate_image` | prompt, model=**krea** (Krea V2 Large；上传图片作为风格参考，画面由 prompt 主导) |
| Portrait makeup / style transfer / element fusion | `generate_image` | prompt, model=**firered** (image-edit only, needs ≥1 ref image, max 7) |
| Style-locked set (icons / stickers / one art style across many images) | `generate_image` | prompt, model=**recraft_style** (Recraft V4 Styles Pro；1-10 张参考图锚画风，参考图只定风格不被改写；无参考图时使用 Recraft V4.1 Pro 文生图)；矢量版走 `vector_generation` 的 `style_images` |
| Commercially-safe multi-ref edit | `generate_image` | prompt, model=**fibo** (Bria Fibo Edit 1.5；**编辑专用**需 ≥1 ref、≤4 张且顺序有意义，支持 mask 局部重绘) |
| High instruction-following t2i / multi-ref edit | `generate_image` | prompt, model=**muse** (Meta Muse Image；文生图 + 多图编辑 ≤10 张，支持 21:9/9:21) |
| Generate image **with transparent background** (one call) | `generate_image` | prompt, **`remove_background: true`** — gpt 优先原生透明底，其他模型生成后抠图；实心结果自动回退抠图，省去二次调用 |
| LoRA preset image | `lora_generation` | prompt, preset, model |
| Batch edit images (same prompt) | `image_batch_edit` | image_paths, multimodal (prompt+ref), model_type=gpt |
| Mask edit (local edit by mask) | `image_mask_edit` | image_path, mask_path (PNG RGBA), multimodal, model_type=gpt |
| Erase area by mask | `image_erase` | image_path, mask_path |
| 360° equirectangular panorama | `generate_panorama` | multimodal (text + optional ref), 2:1 / 2048×1024 fixed |
| 找人体动作/姿势参考图（288 组 × 5 视角 AI 素模参考，内部测试开发用） | `pose_search` → `pose_fetch` | search: query(中/英/口语 如 躺/回头看/hands behind head；`match:"partial"`=近似结果要换词), system=full/sexy/upper/pair, category, angle=front/diag/side/high/low, compact=true+limit=300 列全库自己挑；只有静态摆姿；fetch: pose_id（组 id 或单张 id）, angle → 公开 PNG URL，再当 `reference_images` 传给 generate_image / generate_video |

`num_images` 是请求数量；批量生成中部分图片审核拒绝时，服务端可保留已完成的图片，交付数量以实际 `result` 列表为准。

### 图像处理

| Task | Tool | Key Params |
|------|------|------------|
| Image upscale | `upscale_image` | image_paths, model (`SeedVR` 默认 / `Crystal` / `Topaz` 照片 / **`TopazCG`** 3D 渲染·游戏 CG / **`TopazText`** 带文字 UI 图 / **`TopazAlpha`** ⚠️ **唯一保透明通道的档**，抠图·精灵图等 RGBA 图放大必须用它（固定 4× 边长、1024² 约 4 分钟，2K 以上的图慎投） / `Recraft` / `Ideogram` / `Sima` / `Flux`)。倍数固定 2×，无 scale 参数 |
| Image restore (deblur / denoise / dehaze / face / document) | `restore_image` | image_paths, defect (`去模糊` / `去噪` / `去雾` / `修脸` / `文档清晰`), fidelity (修脸专属, 0.0–1.0) |
| Remove background | `remove_background` | image_paths |
| Replace background | `replace_background` | image_paths, background_prompt |
| Resize image / extend canvas (unified) | `image_resize` | image_paths, preset (`1:1` / `16:9` / `9:16` / `4:3` / `3:4` / `4:5` / `5:4` / `X2双端` / `P2双端`) **or** width+height [+safe_width+safe_height] |
| Face swap | `face_swap` | body_image, face_image, model (HY-WU Edit默认/Flux LoRA/Qwen 2511 LoRA) |
| Virtual try-on | `virtual_tryon` | model_image, garment_image, prompt (可选, 穿着方式描述) |

### 视频生成

| Task | Tool | Key Params |
|------|------|------------|
| Text/image → video | `generate_video` | prompt, model, reference_images, ref_types (首帧图像/尾帧图像/元素参考/参考视频/参考音频/动作参考/**续接**), duration (秒数或省略/"auto"；越界自动吸附，绝不报错), **skip_prompt_enhance** (默认 false=先走 LLM 导演级润色改写 prompt；镜头写死的场景如游戏玩法设计稿/逐镜续拍传 true 原样下发)，model 不传默认 seadance25 |
| Seedance 2.5 (最长 30s / 大参考预算) | `generate_video` | prompt, model=**seadance25**, ref_types (mix 首帧/元素参考/参考视频/参考音频), max **30img+10video+10audio**, duration 4-30s, prompt 内用 `@Image 1`/`@Video 1`/`@Audio 1` 引用。skill 默认 `resolution="draft"` 出 480p 样片，直出选 720p 或 480p；超 30 秒多段分镜请显式选 720p。无 9:21 |
| Seedance 2.0 multimodal video | `generate_video` | prompt, model=**seadance**, ref_types (mix 首帧/元素参考/参考视频/参考音频), max 9img+3video+3audio |
| Seedance 2.0 video editing | `generate_video` | prompt, model=**seadance**, ref_types="参考视频,元素参考", upload source video + ref images |
| Seedance 2.0 video stitching (拼接 2-3 段) | `generate_video` | prompt, model=**seadance**, ref_types="参考视频,参考视频,...", upload 1-3 video clips to stitch |
| Video extend (从末尾续写) | `generate_video` | prompt (描述续写内容), model=**seadance**/seadance25/seadance_mini/ltx23/**flux3**, ref_types="**续接**", 上传一段视频自动裁尾续写 (仅 supports_extend=true 的模型可用)。flux3 走原生 extend-video 端点：仅收单视频（不可附加参考图/音频）、比例跟随源视频、直出音频 |
| **音频驱动生视频**（画面跟着音乐/台词走） | `generate_video` | prompt, model=**ltx**, ref_types="**参考音频**"（可加 ",首帧图像"），上传 2-20s 音频。LTX 2.5 audio-to-video：音轨是**主驱动**，画面按其节奏与时长生成——与其它模型「参考音频=附属音色参考」相反，故可**单独用音频**。此模式 duration/resolution 入参不生效（跟随音频，固定 1080p@24fps） |
| LTX 2.5 (t2v / 首帧 / 首尾帧) | `generate_video` | prompt, model=**ltx**, ref_types 留空 / "首帧图像" / "首帧图像,尾帧图像"。6/8/10s，720p\|1080p，仅 16:9\|9:16，直出原生音频。⚠️ 要**元素参考/参考视频/续接/最长 20s** 请用 model=**ltx23**（LTX 2.3，2.5 无这些端点） |
| Grok video (t2v / 首帧 / 多参考图) | `generate_video` | prompt, model=**grok**, ref_types 留空=文生视频 / "首帧图像" / "元素参考"(max 7 images + 可选 1 条参考音频)。1-15s；分辨率 text/ff 到 1080p，元素参考封顶 720p（选高了自动钳制） |
| Vidu Q4（首帧 / 元素参考，到 4K） | `generate_video` | prompt, model=**vidu**, ref_types "首帧图像" 或 "元素参考"(max 12)，resolution 可到 `2k`/`4k`，3-16s，带音频。文生/首尾帧仍是 q3（封顶 1080p） |
| HappyHorse 视频（百炼 t2v/i2v/r2v/video-edit） | `generate_video` | prompt, model=**happyhorse**, ref_types (text/首帧/元素参考 max 9/参考视频), duration 3-15s. 视频自带音频直出 |
| Gemini Omni Flash 视频（谷歌 t2v/i2v/ref/编辑，独立于 veo） | `generate_video` | prompt, model=**gemini_omni**, ref_types (text/首帧图像/元素参考 max 10/**参考视频**=编辑输入视频), 仅 16:9\|9:16, duration 3-10s. element 模式 prompt 内可用 `<IMAGE_REF_0>` 绑参考图；参考视频=edit 端点纯指令编辑(等价 video_modify)；无 resolution/audio/fflf |
| Video from video | `generate_video` | prompt, model, reference_images (video), ref_types="参考视频", duration (≤10s for Kling, ≤15s for Seadance/HappyHorse) |
| 3D 摆台分镜出片（灰模构图帧→真实感关键帧→逐镜头视频→拼接，站位/机位精确可控；shots_json 里 `motion`=灰盒运动参考视频下标→参考视频 v2v restyle，相机轨迹+走位运动级约束、优先于首尾帧） | `shot_composer_generate` | reference_images(灰模帧+运动参考视频+风格参考混排), shots_json(下标引用+@FRAME 提及+chain_prev 续接+motion), video_model, image_model, keyframe_mode(restyle/direct), stitch。long_running；配套前端 `/v2/shot-composer` |

Seedance 的 1080p/4K 旧直出请求会改送 720p。确认样片后，用 `generate_video_final` 及样片 `draft_id` 续生 1080p 成片。

### 视频处理与编辑

| Task | Tool | Key Params |
|------|------|------------|
| Video upscale | `video_upscale` | video_path, model (`bytedance` 默认=通用实拍，出 2K 且补到 30fps / `gaia_cg`=3D 渲染·游戏 CG / `gaia_anim`=2D 动画最省；后两档 2× 且保源帧率) |
| 视频插帧 / 慢动作 | `video_interpolate` | video_path, target_fps (16-120, 默认 60), slowdown_factor (1-8, 默认 1), model (`apollo` 默认 / `chronos` 同价对照 / `aion` 最强贵 2.7×)。生成中间帧，不是 `video_speed` 那种改播放速度（那个慢放靠重复帧会卡）。成本随输出帧数线性涨，慢放 N 倍即 N 倍价 |
| Video style change | `video_modify` | video_path, prompt, model (kling/wan/runway/happyhorse/seadance/**seadance25**(2.5 真视频编辑·输出画幅时长跟随源)/**gemini_omni**/**flux3**/ltx/grok/luma_ray32/**bernini**), reference_images. gemini_omni=谷歌 edit 端点纯指令编辑（简单指令最佳，不吃参考图）。flux3=FLUX.3 edit-video 纯指令改写（保运动/时序/构图，不吃参考图；输入自动裁到 14s，端点限 MP4<50MB/<15s；比例/时长/分辨率都不吃；$0.03/s@720p 最省）。Bernini-R 视频编辑专用：无参考图走 edit-video，带参考图自动切 reference-edit-video。⚠️ 输入含真人形象易被 fal/volc 审核拒绝（fal 报错挂在 prompt 字段但实为素材问题），无开关可关 |
| Add audio to video | `video_to_audio` | video_path, prompt |
| 视频重配音 (看懂视频→换音轨成片) | `video_dub_script`(出脚本) / `video_cue_sheet`(出时间轴) / `video_redub` | video_path; `engine`=scene(Seed-Audio 一遍换音轨,默认)/hybrid/multitrack(时间轴音效卡画面); prompt(脚本或hints,空则自理解); cue_sheet(可编辑时间轴JSON); 声音参考 voice/audio_urls/image_url(仅scene). long_running |
| Lip sync | `video_lipsync` | video_path, audio_path, sync_mode (latentsync=高质量/lipsync=快速) |
| Character animation | `video_portrait` | image_path, video_path, portrait_mode (视频替换角色/视频动作驱动图片) |
| 角色说话视频 (口播/数字人) | `video_avatar` | 形象三选一 image_path / video_path / avatar(内置形象+avatar_ratio)；内容二选一 script / audio_path。服务端按传参路由 kling·Avatar X·lipsync。script 走 Avatar X 时限 50-1500 字符；voice=clone 跟随参考视频本人音色。long_running。详见 references/tool_catalog.md |
| Change aspect ratio | `video_reframe` | video_path, target_ratio。MiniMax H3 Max 扩展画幅，默认 768p，输入 0.25–300s；支持 16:9/9:16/1:1/4:3/3:4/21:9/9:21，保留时间轴与音频 |
| Remove video background | `video_remove_background` | video_path, export_platform (none/sbs), export_quality (CRF, default 18), `model`=veed(默认,镂空/发丝最好)/veed_fast(省一半)/bria(按秒最省也最快,实拍打平但填镂空)/pixelcut(很慢,仅选型对照)/birefnet(matting,半透明素材)/ben(卡通对照)/**chroma**(本地绿幕色键,零成本,另收 key_color+keep_soft) |
| Video BG removal + SBS export (one step) | `video_remove_background` | video_path, export_platform=**sbs**, export_quality |
| 绿幕/蓝幕视频抠像（零 API 成本） | `video_remove_background` model=chroma **或** `video_chroma_key`(全套调参: tolerance/despill/output_format) | video_path, key_color(auto/green/blue/#RRGGBB), keep_soft(角色30/纯特效80-100) |
| Export SBS video (standalone) | `export_sbs_video` | input_videos (file list), quality (CRF int, required) |
| Remove video watermark (LLM 视觉定位 + Bria 擦除) | `video_remove_watermark` | video_path |
| Video erase / inpainting | `video_inpainting` | video_path, mask_prompt (LLM 找物体), enable_pass2 |
| 视频插入 / 中间插一段新镜头再接回原片 | `video_insert` | video_path, start_time (切入秒), resume_time (接回秒，必须晚于切入点，中间原片被替换) 或 pure_insert=true (纯插入不删原片，只传 start_time), prompt 和/或 reference_images(≤9)/reference_videos(≤3), duration 5-13, resolution 480p/768p. 返回**完整成片**（原片头 + 新片段 + 原片尾），只按插入秒数计费；整条成片按所选档重编码. long_running |
| 视频换人 / 换角色（保留动作·运镜·剪辑点·原音轨） | `video_recast` | video_path (5-30s，单镜头≤15s), reference_images (1-4 张，默认按画面**从左到右**对应人物), prompt (可选，指定谁换谁), resolution (`768P` $0.30/s / `1080P` $0.45/s), enhance_realism (真人素材). ⚠️ 约 1.5s 推近近景前段会出灰色残影；音轨原样保留（换声音接 video_redub）；prompt 换场景/画风只部分生效. long_running |
| Video overlay / 图层特效（确定性，本机 ffmpeg+HyperFrames） | `video_layer` | layer_type (**hud** 玩法HUD / **captions** 字幕烧入 / **polish** 颗粒+暗角电影质感 / **endcard** 片尾CTA(无需输入视频) / **transition** 两段转场), video_path [+video_b_path for transition] |
| Reverse-engineer Seedance 2.0 multi-shot prompt from a video | `seedance_prompt_reverse` | video_path |

### 音频与语音

| Task | Tool | Key Params |
|------|------|------------|
| Text-to-speech (TTS) | `text_to_speech` | text, model (gemini/xai/elevenlabs/minimax/seedspeech/fish/**fish_drama**=自然语言导演语气的 Drama 3 preview), voice, language_code, speakers_mapping (auto multi-speaker; ElevenLabs 自动路由到 text-to-dialogue) |
| 配音剧场 / 音频场景 (Seed-Audio 1.0，多角色对白+情绪+环境音 一遍出片) | `audio_scene` | prompt (台词或导演 brief；超 ~1000 字符服务端自动切段拼接)；声源三选一: voice (20 预设) / audio_urls (≤3 克隆参考音，正文 @AudioN 绑定) / image_url (看脸，与 audio_urls 互斥)；speed/volume/pitch. long_running |
| 翻译配音 (音频/视频跨语言配音，保留原说话人音色语气；ElevenLabs Dubbing) | `dubbing` | video_path / audio_path (二选一，视频优先), target_language (ISO 639-1 必填), source_language (空=自动), num_speakers (0=自动), highest_resolution. long_running |
| Music generation | `generate_music` | prompt, model (lyria / cassette / minimax=MiniMax Music 3), duration, lyrics, is_instrumental, lyrics_optimizer |
| Sound effect (SFX) | `generate_sound_effect` | text (≤450 chars for ElevenLabs), model=**elevenlabs** (default, Sound Effects V3), duration_seconds (0=auto, 0.5–30s; >30 clamped to 30), prompt_influence, loop |
| Voice clone (克隆音色 → 存库，可在 TTS 里 voice=name 复用) | `voice_clone` | audio_paths (1+ 段参考音频，多段自动拼接), name, model=minimax/fish. long_running |
| Audio stem separation (人声/鼓/贝斯/吉他/钢琴/其他分轨) | `separate_stems` | audio_path, model (htdemucs_6s 默认出 6 轨), stems (子集), output_format. long_running |
| Audio analysis (BPM / 调性 / 时长 / LUFS 响度) | `analyze_audio` | audio_path (本地 librosa+ffmpeg，不走云) |
| **语音转文字 / 转录 (ASR，带时间戳)** | `transcribe_audio` | audio_path (音频**或视频**，视频自动抽音轨); model=**scribe**(默认, Scribe V2: 词级时间戳+说话人分离, 语言自动识别) / **whisper**(Whisper v3: 段级时间戳, `task="translate"` 直出英文); language (ISO 码, 空=自动); diarize (仅 scribe)。返回 `{text, language, segments:[{start,end,text,speaker}], words[]}`，时间戳单位秒。long_running |

### 3D / 材质 / 动作

**绑骨与动作先按实际交付用途选。** 使用 `rig_model`、`generate_3d` 的 rig/animation 或 `generate_motion` 前，读 [references/rigging-and-animation.md](references/rigging-and-animation.md)。已有项目优先复用原骨架和动作；新增普通人形优先 Tripo + 精选 Mixamo，动物/特殊骨架优先试 Hyper3D，Meshy 补充标准人形动作。用户明确选择模型时沿用其选择；这些是用途建议，不是实测效果排名。

| Task | Tool | Key Params |
|------|------|------------|
| **先搜后生成**：通用道具/建筑/场景件先搜免费 CC0 素材库（Kenney 低模套件 / Poly Haven 写实），找到就别花钱生成 | `asset_search` → `asset_fetch` | search: query(中英), source=kenney/polyhaven, style=lowpoly/realistic, pack；fetch: asset_id（原样）或 `pack:kenney/<pack>` 整套 kit, resolution(仅 polyhaven)。交付 GLB 预览 + FBX + Unity 导入 zip |
| PBR material (text → tileable PBR) | `generate_pbr_material` | prompt, tiling_mode, upscale_factor |
| PBR material (photo → extract) | `generate_pbr_material` | prompt, image, image_role=提取材质 |
| PBR material (texture → PBR maps) | `generate_pbr_material` | image, image_role=生成PBR通道 |
| Image → 3D (高精度FBX) | `generate_3d` | image_paths, model=tripo_v31/hunyuan/rodin_gen25/meshy/hitem3d/trellis/pixal3d, face_limit. **多视角**：hunyuan/meshy/tripo_v31/tripo_p2/hitem3d 都支持最多 4 张（可选 `image_views` 按视角指定 front/back/left/right）；rodin_gen25 最多 5 张（无 view 概念）；trellis/pixal3d 单图 |
| Image → 3D Rodin Gen-2.5 | `generate_3d` | image_paths(1-5), face_limit(决定 tier 精度档, >500k 自动开 HighPack), model=`rodin_gen25`（官方 Hyper3D 直连为主 + fal `fal-ai/hyper3d/rodin/v2.5` 兜底 failover；官方挂了/额度耗尽自动切 fal） |
| Image → 3D (低多边形，**首选/前端默认**) | `generate_3d` | image_paths(≤4 多视角), model=**tripo_p2**（Tripo P2，新一代 P 系列 preview，2026-09 起为低面游戏资产默认；贴图更锐、网格更贴输入）, face_limit (三角 48-50000)，可选 **quad=true** 四边面直出 FBX+GLB 预览（面数钳 48-25000；quad 只有 tripo_p2 有，其他模型传了报错）；Tripo 官方后端为主 + fal `tripo3d/p2/image-to-3d` 兜底 failover（fal 只有单图端点，多视角仍走 tripo；fal 一次只返 1 个文件，缺的格式服务端本地 Blender 补齐，两条供给同样交付 GLB 预览 + FBX 下载）；可选 `texture_version`（Tripo 系贴图模型版本，`v3.5-20260815` 快约 3 倍同价但会洗掉源图明暗，不传=v3.0 历史行为） |
| Image → 3D Tripo 3.1 smart low poly | `generate_3d` | image_paths, model=**tripo_v31**, **smart_low_poly=true**, face_limit 1000-20000 (tripo 原生优先，fal 生成后重拓扑兜底；组合限制见工具目录) |
| Image → 3D Meshy V7.1 | `generate_3d` | image_paths(≤4 多视角), model=**meshy**, `geometry_resolution`=standard/2k/**4k（仅单图，v7.1 新增）**, face_limit 100-300k。含贴图 $1.20/次，v7.1 已取消高精度加价；旧的 `ultra_mode=true` 等价 `geometry_resolution="2k"` |
| Image → 3D 直出绑骨 + 动画 | `generate_3d` | image_paths, model=tripo_v31/meshy, `rig=true`. `rig_spec` 默认 **mixamo**（标准命名，Unity Humanoid/Mixamo 动作库通用）。`animation`：Tripo `preset:walk/...`(16项，含非人形 preset:quadruped:walk 等，强制 tripo 骨架) 或 `mixamo:<id>`（服务器 Mixamo 动画包 Blender 烘焙直出，清单 `GET /api/animation-pack`）；Meshy `preset:idle/free:walking/meshy:N` |
| **上传已有模型**绑骨 + 动画（含非人形） | `rig_model` | model_file, model=**tripo**（通用默认，普通人形优先配 Mixamo）/ **hyper3d**（动物、模板/自定义骨架，≤10 个预设或匹配骨架的外部 FBX）/ **meshy**（标准人形、基础走跑与人形预设）。参数与选型见 [绑骨与动作提醒](references/rigging-and-animation.md)，调用前查 live schema。**仅在需要重新绑骨时使用；已有项目骨架优先保留** |
| 3D 模型分件（拆角色为子件） | `segment_3d_model` | model_file, model_type=**rodin** (默认，全格式 obj/glb/stl/fbx/usd*，并行出 GLB+FBX) 或 **hunyuan** (仅 FBX，免订阅), strength 2-12 (仅 rodin) |
| 3D 重拓扑 / 智能低模（高模→干净低模） | `remesh_3d_model` | model_file (glb/obj/fbx/stl ≤150MB), **quad** (默认 true，四边面；⚠️ 强制 FBX 输出，服务端本地补 GLB 预览排首位), **face_limit** (0=自适应，否则 500-20000、quad 时上限 10000), bake (烘焙原贴图)。与 `reduce_face`（参数写死一键低模）的分工=**面数与拓扑可调**，适合卡面预算的 LOD/引擎导入 |
| Text → 3D motion | `generate_motion` | prompt, duration (default 5s), guidance_scale, seed。输出人体动作 FBX 草稿，不自动套到上传角色；已有合适动作优先复用，需做角色重定向与接地/握持/节奏调整 |
| Query training status | `query_training_status` | model_name (e.g. fal-ai/flux-lora-fast-training), request_id |

### 创意管线

| Task | Tool | Key Params |
|------|------|------------|
| Game character sprite sheet (AI multi-action, sheet-first 一次出整张) | `creative_workflow` | user_input, tool_id=**sprite_sheet** |
| Sprite sheet 全流程（角色描述/图 → 立绘 → 动作视频 → 切帧，单动作一次跑） | `character_sprite_pipeline` | character_prompt **或** character_image, action, view, frame_count, baseline, key_color(纯色幕布色键，推荐 magenta), frame_select(uniform/extremes 选帧), duration. long_running |
| 整套动作做成一张图集接状态机（8 个动作各一段视频 → 单张 atlas + 多 frameTag） | `character_sprite_set` | character_prompt **或** character_image, **actions**(顿号分隔), video_model, duration, frame_count, key_color, concurrency. long_running，**耗时按小时算**：实测 3 动作 48min，8 动作预留 1-2h（别按单段视频线性外推） |
| Video → sprite sheet（已有动作视频，只切帧 + manifest） | `video_to_sprite_sheet` | video_file, frame_count, columns, fps, baseline(center/bottom), remove_bg |
| Storyboard expansion (1 image → 8 scenes) | `creative_workflow` | tool_id=**storyboard_expand**, reference_files |
| 个性化全息收集卡 (主体照→全息卡面+透明版) | `generate_trading_card` | photo_path, card_theme (football/anime_gacha/monster/idol/esports), title_text, subtitle_text, reference_image (可选服装/风格参考). long_running |
| Creative pipeline (generic) | `creative_workflow` | user_input, tool_id |
| **One-shot game ad video** (意图 → 成片) | `auto_prompt_full_auto` | intent, model_type (default **seadance25**), aspect_ratio (default **9:16** 竖屏), job_id (传稳定 id = 断点续跑). 跑完整条 AUTO-Prompt 创意管线 + Hook→续接 Gameplay→合并，约 15-20min，自动后台轮询。**无 resolution 入参**——出片走服务端编排默认档 **720p**（Seedance） |

### 实用工具

| Task | Tool | Key Params |
|------|------|------------|
| Describe media | `describe_media` | media_path, prompt |
| Extract video frames | `extract_video_frames` | video_file, extract_first/last/keyframes, max_keyframes (local ffmpeg) |
| Download video from URL (yt-dlp) | `url_video_download` | url, quality (best/1080p/720p/480p), max_duration_min (默认 30, 超时长直接拒收), audio_only (mp3 only). 支持 YouTube/X/TikTok/B 站/Vimeo/微博 等 1000+ 站点 |

Additional tools（表外，schema 查 `--tool-schema`）: `image_remove_lighting`, `image_group_photo`, `image_camera_angle`, `image_keyframe`, `image_layered`, `image_split`, `video_speed`, `synthesize_card`, `correct_yellow_tint`, `vector_generation`, `screenshot_localization`, `pdf_enhancement`, `pdf_compression`, `video_compression`, `reduce_face`, `train_model`.

> 内部 / 未公开工具（`visibility=undocumented`，仅 UI / 内部 agent / 编排管线用，不建议直接调）：`video_concat`（多段拼接，AUTO-Prompt 内部用）、`video_to_image`（Gemini 视频转单图积木）、`canvas_agent` / `agent_run` / `agent_reply`（实验性 agent，需 DBOS flag）、`auto_prompt_generate`（AUTO-Prompt 单层）、`comic_generation` / `drama_generation`（端到端漫画/短剧）、`cf_*` 买量素材工厂全套（爆款入库 / 归因 / 衍生 / 视频还原）。需要请直接调 `/api/tools` 看 schema。

## Common Examples

### 图像

```bash
# Generate image (Nano Banana 2.1，默认约 2K；agent 优先，pika/fal 兜底)
python "<skill_path>/scripts/call_grfal.py" --tool generate_image --params "{\"prompt\": \"a cute cat in space\", \"model\": \"gemini\", \"num_images\": 2}"

# Generate image with auto background removal (one call → transparent PNG)
# 适用：素材生产（要素图/贴纸/电商主体图）。比「先 generate_image 再 remove_background」快 ~20s。
python "<skill_path>/scripts/call_grfal.py" --tool generate_image --params "{\"prompt\": \"a single red apple, studio lighting\", \"model\": \"flux\", \"num_images\": 1, \"remove_background\": true}"

# Remove background (local file)
python "<skill_path>/scripts/call_grfal.py" --tool remove_background --file image_paths=C:\Users\photo.png

# Upscale image
python "<skill_path>/scripts/call_grfal.py" --tool upscale_image --file image_paths=low_res.png --params "{\"model\": \"SeedVR\"}"

# Describe an image
python "<skill_path>/scripts/call_grfal.py" --tool describe_media --file media_path=screenshot.png --params "{\"prompt\": \"describe this image in detail\"}"
```

### 视频生成

```bash
# Generate video from image (first frame control)
python "<skill_path>/scripts/call_grfal.py" --tool generate_video --params "{\"prompt\": \"camera slowly zooms in\", \"model\": \"kling\"}" --file reference_images=keyframe.png

# Generate video with first + last frame control
python "<skill_path>/scripts/call_grfal.py" --tool generate_video --params "{\"prompt\": \"smooth transition\", \"model\": \"kling\", \"ref_types\": \"首帧图像,尾帧图像\"}" --file reference_images=start.png --file reference_images=end.png

# Video-to-video (reference video mode)
python "<skill_path>/scripts/call_grfal.py" --tool generate_video --params "{\"prompt\": \"make it more cinematic\", \"model\": \"kling\", \"ref_types\": \"参考视频\", \"duration\": 10}" --file reference_images=input.mp4

# Seedance 2.0 multimodal (image + video + audio references)
python "<skill_path>/scripts/call_grfal.py" --tool generate_video --params "{\"prompt\": \"参考图片1的角色，使用视频1的运镜，音色参考音频1\", \"model\": \"seadance\", \"ref_types\": \"元素参考,参考视频,参考音频\"}" --file reference_images=char.png --file reference_images=camera.mp4 --file reference_images=voice.mp3

# Seedance 2.0 video editing (replace object)
python "<skill_path>/scripts/call_grfal.py" --tool generate_video --params "{\"prompt\": \"将视频1中的香水替换成图片1中的面霜\", \"model\": \"seadance\", \"ref_types\": \"参考视频,元素参考\"}" --file reference_images=source.mp4 --file reference_images=product.png

# Seedance 2.0 - 续接 (从上传视频末尾续写)
python "<skill_path>/scripts/call_grfal.py" --tool generate_video --params "{\"prompt\": \"镜头拉远，主角缓缓转身离开\", \"model\": \"seadance\", \"ref_types\": \"续接\"}" --file reference_images=previous.mp4

# HappyHorse t2v (text-to-video, 自带音频)
python "<skill_path>/scripts/call_grfal.py" --tool generate_video --params "{\"prompt\": \"a horse galloping across a sunset prairie\", \"model\": \"happyhorse\", \"duration\": 5}"

# HappyHorse video-edit (改写已有视频)
python "<skill_path>/scripts/call_grfal.py" --tool generate_video --params "{\"prompt\": \"换成赛博朋克风格的霓虹夜景\", \"model\": \"happyhorse\", \"ref_types\": \"参考视频\"}" --file reference_images=input.mp4

# 3D 摆台分镜出片：灰模构图帧（任何 previz 渲染）→ 真实感关键帧 → 视频；shots_json 用 reference_images 下标引用帧
python "<skill_path>/scripts/call_grfal.py" --tool shot_composer_generate --params "{\"shots_json\": \"{\\\"shots\\\": [{\\\"frames\\\": [0], \\\"prompt\\\": \\\"push-in on the figure, moody warehouse\\\", \\\"duration\\\": 5}], \\\"style_refs\\\": []}\", \"video_model\": \"seadance\", \"resolution\": \"720p\"}" --file reference_images=previz.png
```

### 视频处理

```bash
# Video background removal + SBS export (recommended one-step workflow)
python "<skill_path>/scripts/call_grfal.py" --tool video_remove_background --params "{\"export_platform\": \"sbs\", \"export_quality\": 18}" --file video_path=input.mp4

# 换模型：bria 按秒计价最省（真人实拍与默认 veed 打平；有细镂空的素材别用）
python "<skill_path>/scripts/call_grfal.py" --tool video_remove_background --params "{\"model\": \"bria\"}" --file video_path=interview.mp4

# 绿幕素材走本地色键：零 API 成本，且保住发光/投影/颗粒的半透明（AI 抠像会删掉这些）
python "<skill_path>/scripts/call_grfal.py" --tool video_remove_background --params "{\"model\": \"chroma\", \"key_color\": \"green\", \"keep_soft\": 90}" --file video_path=fx_greenscreen.mp4

# Standalone SBS export (if you already have a WebM with alpha channel)
python "<skill_path>/scripts/call_grfal.py" --tool export_sbs_video --params "{\"quality\": 18}" --file input_videos=transparent.webm

# Download a video by URL (YouTube/TikTok/B站 等 1000+ 站点，via yt-dlp)
python "<skill_path>/scripts/call_grfal.py" --tool url_video_download --params "{\"url\": \"https://www.youtube.com/watch?v=xxx\", \"quality\": \"1080p\", \"max_duration_min\": 30}"
```

### 3D

```bash
# Tripo 3.1 多视角，按视角名指定（避免上传顺序错乱）
python "<skill_path>/scripts/call_grfal.py" --tool generate_3d --params "{\"model\": \"tripo_v31\", \"image_views\": [\"front\", \"back\", \"left\"]}" --file image_paths=front.png --file image_paths=back.png --file image_paths=left.png

# Tripo 3.1 smart low poly (game-ready 低面数)
python "<skill_path>/scripts/call_grfal.py" --tool generate_3d --params "{\"model\": \"tripo_v31\", \"smart_low_poly\": true, \"face_limit\": 10000}" --file image_paths=character.png

# Tripo 3.1 直出绑骨 + Mixamo 动画包动作 (默认 mixamo 骨架, 服务器 Blender 烘焙; id 见 GET /api/animation-pack)
python "<skill_path>/scripts/call_grfal.py" --tool generate_3d --params "{\"model\": \"tripo_v31\", \"rig\": true, \"animation\": \"mixamo:sword_slash\"}" --file image_paths=character.png

# 新的普通人形优先 Tripo + Mixamo；先 --list-animations 取得真实 ID，再传 animation="mixamo:<id>"
# 明确选择 Meshy 人形绑骨 + 自带基础走路时，必须显式指定 model
python "<skill_path>/scripts/call_grfal.py" --tool rig_model --params "{\"model\": \"meshy\", \"animation\": \"free:walking\"}" --file model_file=character.glb

# 给「上传的已有」非人形模型绑骨 + 动画 (Tripo，四足/多足/鸟/蛇/水生)
python "<skill_path>/scripts/call_grfal.py" --tool rig_model --params "{\"model\": \"tripo\", \"rig_kind\": \"quadruped\", \"animation\": \"preset:quadruped:walk\"}" --file model_file=dog.glb

# 动物/特殊骨架优先试 Hyper3D；先发现匹配角色的动作 ID，再调用 rig_model
python "<skill_path>/scripts/call_grfal.py" --tool list_hyper3d_animations --params "{\"category\": \"canine\"}"
```

### 创意管线

```bash
# Game character sprite sheet (AI-generated, multi-action pixel art)
python "<skill_path>/scripts/call_grfal.py" --tool creative_workflow --params "{\"tool_id\": \"sprite_sheet\", \"user_input\": \"一个中世纪骑士，需要待机、行走、攻击、死亡四个动作\"}"

# Sprite sheet with reference image (upload your own character ref)
python "<skill_path>/scripts/call_grfal.py" --tool creative_workflow \
  --params "{\"tool_id\": \"sprite_sheet\", \"user_input\": \"这个角色，需要待机、行走、攻击三个动作\"}" \
  --file reference_files=my_character.png

# Storyboard expansion: upload 1 storyboard panel → get 8 style-consistent cinematic scene variants
python "<skill_path>/scripts/call_grfal.py" --tool creative_workflow \
  --params "{\"tool_id\": \"storyboard_expand\", \"user_input\": \"延伸出8个有故事感的相关场景\"}" \
  --file reference_files=my_storyboard.png

# One-shot game ad video: 一句意图 → 成片（Think→L5 创意管线 + Hook→续接 Gameplay→合并，约 15-20min）
# 自动后台模式，返回 task_id；传稳定 job_id 可断点续跑
python "<skill_path>/scripts/call_grfal.py" --tool auto_prompt_full_auto --params "{\"intent\": \"会七十二变的猪\", \"model_type\": \"seadance25\", \"aspect_ratio\": \"9:16\"}" --timeout 1800
# 轮询拿成片：--check-task <task_id> → done 时返回 {final, hook, gameplay} url
```

## Troubleshooting

### Common errors

| Error | Cause | Fix |
|-------|-------|-----|
| Connection failed | Server not running / not on intranet | Start GRFal or connect to company network（见 Endpoints & Reachability） |
| SSL certificate error | Self-signed cert | Use `--insecure` or install CA cert |
| HTTP 401 | 无 token，或 token 过期（>30d 未用） | Run `--auth-bootstrap`（或 `--set-refresh-token`），完成浏览器授权 |
| HTTP 403 | Token lacks required scopes | Re-run `--auth-bootstrap`; 仍 403 找管理员加 scope |
| Timeout | Long-running task | Increase `--timeout`（轮询预算，见 Long tasks 一节） |
| Tool not found | Invalid tool name | Run `--list-tools` to check |
| File not found | Wrong local path | Verify file path exists |
| `validation_errors` in response | Param failed schema check (enum/required) | Read each item's `field` + `code` + `allowed`; retry with fixed value (no user prompt needed) |

### Server logs

遇到解释不通的错误（任务消失、莫名失败、后端问题），**先查服务端日志**：

```bash
# View systemd journal (real-time server output)
python "<skill_path>/scripts/call_grfal.py" --view-logs

# View more lines
python "<skill_path>/scripts/call_grfal.py" --view-logs --log-lines 500

# View specific date's runtime log
python "<skill_path>/scripts/call_grfal.py" --view-logs grfal_20260204.log
```

**When to check logs:** 任务提交后结果一直不来；意外的 "task not found"；后端 failover 异常；任何说不通的报错。

**Log types:** `systemd-journal`（默认，systemd 服务实时 stdout/stderr）；`grfal_YYYYMMDD.log`（按天 runtime 日志，含详细处理信息）。

**Web UI**: https://grfal.tap4fun.com/api/logs/viewer

## Transport

This skill calls the single-envelope task API (2026-06): `POST /api/tasks` to submit
(with a `wait` window for one-round-trip short tasks) and `GET /api/tasks/{id}` to poll —
the same endpoints the v2 SPA and PS plugin use. Responses are always the same envelope
shape; the terminal `result` field carries the tool's output verbatim.

> History: this script previously used `POST /api/call` (sync) + `/api/async/submit|status|result`
> (background). Those URLs were **retired on 2026-09-16**: the server now answers `410 Gone` with a
> JSON hint (`{"success": false, "error": "...请更新...", "retired": true, "use": "/api/tasks"}`).
> If you see that, your copy of this skill is stale — run `git -C ~/.claude/skills/grfal-api pull`.
> Earlier still (pre-2026-06) there was a gradio-style two-step SSE path — long gone.

## Evals

See [references/evals/](references/evals/) — trigger cases + capability rubric.

## Trigger vocabulary（完整触发词表）

> Frontmatter description 有 system-prompt 截断上限（约 1.5KB 后被截，尾部触发词对模型不可见），
> 因此 description 只保留类别词 + 高频词。完整词表存档于此，供 evals 与人工维护参考；
> 新增能力时把「类别词」进 description、「长尾词」进这里。

"generate image", "generate video", "upscale", "remove background",
"3D model", "PBR material", "PBR texture", "材质生成", "贴图",
"virtual try-on", "lora", "grfal", "AI art", "compress video",
"image processing", "video editing", "face swap", "grok video",
"seedance", "seadance", "豆包视频", "即梦", "视频编辑", "视频延长", "视频插入", "插入镜头", "中间插一段", "insert scene",
"音频参考", "多模态视频",
"happyhorse", "happy horse", "百炼视频", "通义万相视频", "dashscope video",
"sprite sheet", "game sprite", "game character sprites", "pixel art character",
"storyboard", "storyboard expand", "分镜拓展", "分镜扩展", "分镜延伸",
"shot composer", "3D 摆台", "分镜摆台", "摆台出片", "灰模构图", "previz", "previs",
"构图帧", "站位", "机位", "blocking", "shot blocking", "精确构图视频", "分镜出片",
"精灵图", "游戏角色精灵图", "像素角色", "角色动作帧", "游戏角色生成",
"画图", "帮我画", "P图", "修图", "生成图片", "视频生成",
"姿势参考", "动作参考", "姿势库", "pose reference", "pose library", "人体姿势", "参考姿势图",
"抠图", "超分", "换背景", "扩图", "文生图", "文生视频", "视频压缩",
"TTS", "text to speech", "语音合成", "配音", "多角色配音",
"配音剧场", "广播剧", "audio scene", "radio drama", "Seed-Audio", "seedaudio", "看脸定音色",
"翻译配音", "视频翻译配音", "dubbing", "dub video", "译制", "跨语言配音", "保留音色翻译",
"music generation", "音乐生成", "生成音乐", "BGM",
"sound effect", "SFX", "音效生成", "生成音效",
"voice clone", "音色克隆", "克隆声音", "复刻音色",
"stem separation", "音频分轨", "人声分离", "提取人声", "demucs", "伴奏分离",
"analyze audio", "音频分析", "bpm 检测", "测调性", "响度 lufs",
"transcribe", "transcription", "ASR", "speech to text", "STT", "whisper", "scribe",
"语音转文字", "语音识别", "转录", "听写", "出字幕", "字幕文件", "视频转文字",
"提取台词", "说话人分离", "diarization", "词级时间戳", "音频转文本",
"video sprite sheet", "视频转精灵图", "动作视频切帧",
"video overlay", "视频叠层", "字幕烧入", "片尾卡", "endcard", "电影质感", "视频转场",
"extract video frames", "视频帧截取", "视频抽帧", "首帧", "尾帧", "关键帧",
"panorama", "360 panorama", "全景图", "360 全景", "等距柱状", "equirectangular",
"mask edit", "局部修图", "蒙版编辑", "image erase", "擦除", "抹除元素",
"video inpainting", "视频擦除", "视频抹除", "视频去物体", "视频遮罩",
"text to motion", "动作生成", "3D 动作", "motion generation",
"rig", "auto rig", "绑骨", "自动绑骨", "骨骼", "mixamo", "mixamo 动画", "3D 动画", "角色动画",
"humanoid", "unity humanoid", "blender 烘焙", "动画包", "动作库",
"url video download", "视频下载", "youtube 下载", "tiktok 下载", "b 站下载", "yt-dlp",
"视频续接", "视频续写", "video extend", "extend video",
"视频换人", "换角色", "角色替换", "recast", "video recast", "换演员",
"auto_prompt_full_auto", "auto prompt", "全自动成片", "一键出片", "全自动出片",
"一句话成片", "意图成片", "买量素材一键", "game ad video", "游戏广告视频",
"灵感重构", "一键短视频广告"
