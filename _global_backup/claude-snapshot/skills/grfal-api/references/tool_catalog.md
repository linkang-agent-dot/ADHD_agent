# GRFal Tool Catalog - Detailed Parameters

Complete parameter reference for ~60 user-facing GRFal API tools. Admin-only pipeline tools (`comic_*`, `drama_*`, `cf_*`) and internal `visibility=undocumented` building blocks (`video_concat`, `video_to_image`, `canvas_agent`, `agent_run`/`agent_reply`, `auto_prompt_generate`) are not listed here — query `GET /api/tools` for those.

> Call any tool via: `python call_grfal.py --tool <name> --params '<json>' [--file key=path]`

## Image Generation

### generate_image
Text-to-image and image-to-image generation.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| prompt | str | required | Text prompt describing the image |
| reference_images | List[str] | [] | Reference images (URLs or base64). Use `--file reference_images=path` |
| model | str | "gpt" | Model: gpt (gpt-image-2.5: 生图/单次编辑 flare，`edit_profile=multi_round` 与 mask edit 走 sunburst; 2026-09-09 升级), **gemini** (Nano Banana 2.1，2026-10-08 升级；文生图 + 图生图编辑 ≤10 张参考图，出图 ~2K；agent 优先，pika/fal 自动故障转移兜底), grok, **flux** (FLUX.3，2026-10-08 升级；固定 2K 出图，文生图 + 编辑 ≤10 张参考图（单张超 4MP 自动缩到长边 2000）；无 9:21/3:1/1:3，自动就近钳到 1:2 / 21:9；局部修图仍走旧版 flux-pro fill), **seedream** (即梦豆包 Seedream v5 Pro；文生图 + 图生图编辑，最多 10 张参考图，出图 ~2K；pika/fal/volc 三后端自动故障转移), **jimeng31** (即梦文生图 3.1，即梦 AI 官方 CV 接口（非方舟）；**仅文生图**、不收参考图，2K 出图，比例 1:3~3:1；单供给链无 failover，审核拒绝直接报 content policy), qwen, wan, runway, vidu, kling, **ideogram** (Ideogram V4.5，文字渲染强；编辑=第 1 张为底图 + 最多 4 张参考图，共 ≤5 张), hunyuan, zimage, **firered** (image-edit only, needs ≥1 ref), **krea** (Krea V2 Large；t2i 为主，参考图作风格引导，extra_aspect_ratios 含 landscape_3_2/portrait_2_3/portrait_4_5，3:4 自动映射 2:3), **luma** (Luma Uni-1 Max；文生图 + 图生图编辑，多图参考首图为编辑底图全部图作参考 ≤8 张；不支持 4:3/3:4 自动钳到 3:2/2:3), **klein** (Flux 2 Klein 9B base，内置 NSFW v2 LoRA；t2i + 图生图编辑 ≤4 张参考图，无 safety checker，prompt 原样透传不走 LLM 增强), **reve** (Reve 2.1；文生图 + 单图编辑 + 多图融合 remix ≤8 张，prompt 可用 `<frame>N</frame>` 指代第 N 张参考图（0 起）；支持 21:9/3:1/1:3 长条比例，无 9:21 自动钳 1:2), **muse** (Meta Muse Image；指令遵循强，文生图 + 多图参考编辑 ≤10 张；支持 21:9/9:21/3:2/2:3), **fibo** (Bria Fibo Edit 1.5；商用授权安全的**编辑专用**模型，需 ≥1 张参考图、最多 4 张且顺序有意义（第 1 张是被编辑底图），支持局部重绘；无 21:9), **recraft** (Recraft V4.1 Pro；**仅文生图**，印刷级 hero 图/海报), **recraft_style** (Recraft V4 Styles Pro；上传 1-10 张参考图**锚定画风**后按 prompt 出同风格图，参考图只定风格不被改写；不传参考图时使用 Recraft V4.1 Pro 文生图) |
| num_images | int | 2 | 请求生成的图片数量。批量出图中部分图片审核拒绝时，已完成的图片会保留，返回数量可能少于请求数；以实际 `result` 列表为准。没有已完成图片时仍按审核失败处理 |
| aspect_ratio | str / None | None | 可选指定（`landscape_16_9` / `portrait_16_9` / `landscape_4_3` / `portrait_4_3` / `square_hd` / `landscape_21_9` / `portrait_21_9`）。**留空 / `"auto"` / `""` 都走 LLM 据 prompt 自动推断**（前端永远传 `"auto"` 是为了对齐 Gradio 严格 input 校验）。非法值由 normalize_aspect_ratio 兜底。 |
| background | str | "auto" | 出图底色。`auto`=按 prompt 自动判断——写了「透明背景/去背景/transparent background/no background/cutout」就出带 alpha 的 PNG（不用再抠图）；`transparent`=强制透明底；`opaque`=强制不透明。gpt 原生出透明底；其他模型（gemini/nano-banana/flux…）服务端自动改走生成后抠图，等价于 `remove_background: true`，不必再额外传 |
| edit_profile | str / None | None | 编辑档位，仅带 reference_images 时生效。`multi_round`=多轮连续修图（gpt 切 GPT-Image-2.5 **Sunburst**，主体/构图跨轮更稳、稍慢）；留空=单次编辑（Flare）。同一张图反复改稿时传它 |
| remove_background | bool | false | 输出透明 PNG，省去随后单独调用 `remove_background`。gpt 配合 `background=auto/transparent` 时优先原生透明底，只有返回实心图才回退抠图；显式 `background=opaque` 时仍生成后抠图。其他模型生成后自动并行抠图。`num_images>1` 时对所有实际产出处理；抠图失败返回原图 |

```bash
# Text-to-image
python call_grfal.py --tool generate_image --params "{\"prompt\": \"a cute cat\", \"model\": \"gemini\"}"

# Image-to-image (with reference)
python call_grfal.py --tool generate_image --params "{\"prompt\": \"make it more colorful\"}" --file reference_images=input.png

# Seedream v5 Pro (即梦豆包；文生图 + 多图融合编辑，最多 10 张参考图，中英文 prompt 均可)
python call_grfal.py --tool generate_image --params "{\"prompt\": \"赛博朋克城市夜景，霓虹灯，雨后街道\", \"model\": \"seedream\", \"aspect_ratio\": \"landscape_16_9\"}"
# Seedream 多图融合（把多张参考图的主体/元素合成一张，最多 10 张）
python call_grfal.py --tool generate_image --params "{\"prompt\": \"把这些元素融合成一张桌面静物照\", \"model\": \"seedream\"}" --file reference_images=a.png --file reference_images=b.png

# FireRed Edit (image-only, 1-7 reference images required, good for portrait makeup / style transfer / element fusion)
python call_grfal.py --tool generate_image --params "{\"prompt\": \"add natural makeup and enhance skin tone\"}" --file reference_images=portrait.png

# ZImage (NSFW-capable realistic model with built-in LoRA, 支持 t2i + 单图 i2i)
# Best for: photorealistic portraits, candid snapshots, film grain aesthetic
# Reference prompt: "amateur digital snapshot, candid, smartphone capture, high ISO noise, direct on-camera flash, visible pores, detailed skin texture. A beautiful young woman with a realistic natural body taking a mirror selfie in a dimly lit motel bathroom. She is completely nude, displaying highly detailed and accurate anatomical features, natural skin imperfections and subtle sweat. Messy hair, intimate and raw erotic atmosphere, slight lens distortion, uncensored"
python call_grfal.py --tool generate_image --params "{\"prompt\": \"amateur digital snapshot, visible pores, detailed skin texture. A woman posing in natural light\", \"model\": \"zimage\", \"num_images\": 1}"

# ZImage image-to-image (单张参考图改写，max_reference_images=1)
python call_grfal.py --tool generate_image --params "{\"prompt\": \"natural light portrait, film grain\", \"model\": \"zimage\", \"num_images\": 1}" --file reference_images=input.png

# Flux Klein 9B (NSFW-capable, built-in NSFW v2 LoRA, t2i + 图生图编辑最多 4 张参考图)
# 与 zimage 互补：zimage 偏写实快照单图 i2i；klein 是 Flux 2 蒸馏系，支持多参考图编辑
python call_grfal.py --tool generate_image --params "{\"prompt\": \"...\", \"model\": \"klein\", \"num_images\": 1}"
python call_grfal.py --tool generate_image --params "{\"prompt\": \"change outfit to ...\", \"model\": \"klein\", \"num_images\": 1}" --file reference_images=input.png

# Generate + auto remove background (one call, transparent PNG out)
# 用于素材生产场景：要素图、贴纸、电商主体图等。比"先 generate_image 再 remove_background"快 ~20s 且少一次排队。
python call_grfal.py --tool generate_image --params "{\"prompt\": \"a single red apple, studio lighting, white background\", \"model\": \"flux\", \"num_images\": 1, \"remove_background\": true}"
```

### lora_generation
Generate images using LoRA presets.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| prompt | str | required | Text prompt |
| reference_images | List[str] | [] | Reference images (max 1, for depth/canny control only) |
| preset | str | required | LoRA preset name |
| model | str | "flux_dev" | Model: flux_dev, flux_pro, qwen, flux2, z_image, **ideogram**, **krea**。ideogram/krea 走各自专属底模（非 control LoRA）：ideogram 支持参考图 i2i（参考构图/参考轮廓两种都近似为 strength i2i），krea 纯文生不吃参考图 |
| ref1_type | str | "参考构图" | Reference type: 参考构图 (depth), 参考轮廓 (canny)。仅 flux 系 control LoRA 用；ideogram i2i 时两种均按 strength i2i 处理 |

### image_batch_edit
Batch-edit a list of images with the same prompt (and optional shared reference images).

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| image_paths | List[str] | required | Images to edit. Use `--file image_paths=path` |
| multimodal | dict | required | `{"text": "<prompt>", "files": [<optional_ref_paths>]}`. Files are shared refs added to every edit |
| model_type | str | "gpt" | Model: gpt (default, gpt-image-2.5 flare), gemini, flux, ... — same matrix as `generate_image` |
| background | str | "auto" | 同 `generate_image`：auto 按 prompt 判透明底 / transparent / opaque（gpt 原生；此编辑路径其他模型忽略） |

```bash
python "<skill_path>/scripts/call_grfal.py" --tool image_batch_edit \
  --params "{\"multimodal\": {\"text\": \"add subtle film grain and warm tones\", \"files\": []}, \"model_type\": \"gpt\"}" \
  --file image_paths=a.png --file image_paths=b.png --file image_paths=c.png
```

### image_mask_edit
Local edit by binary mask (gpt-image-2.5 **sunburst** mask edit). Mask is RGBA PNG: alpha > 0 = edit, alpha == 0 = preserve. Server composites the result with the original outside the masked region (FAL gpt-image-2.5/sunburst/edit otherwise repaints whole image).

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| image_path | str | required | Source image. Use `--file image_path=path` |
| mask_path | str | required | RGBA PNG mask. Use `--file mask_path=path` |
| multimodal | dict | required | `{"text": "<prompt>", "files": []}` |
| model_type | str | "gpt" | Model (only gpt is well-validated for mask edit) |
| num_images | int | 1 | Number of variants |

### image_erase
Erase the masked region (no prompt, no replacement — pure inpainting fill). Local LaMa-style fallback after FAL.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| image_path | str | required | Source image. Use `--file image_path=path` |
| mask_path | str | required | RGBA PNG. alpha > 0 = erase target. Use `--file mask_path=path` |

### generate_panorama
360° equirectangular panorama. Fixed 2:1 / 2048×1024. Backends: fal (gpt-image-2.5 flare) → azure (gpt-image-2). Use a photo-sphere viewer to browse.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| multimodal | dict | required | `{"text": "<scene description>", "files": [<optional_ref>]}`. Optional ref guides composition |

```bash
python "<skill_path>/scripts/call_grfal.py" --tool generate_panorama \
  --params "{\"multimodal\": {\"text\": \"sunrise over a misty alpine lake, photorealistic equirectangular 360 panorama\", \"files\": []}}"
```

---

### pose_search
搜索内部**人体姿势参考库**（288 组姿势 × 最多 5 视角 正面/斜侧/侧面/俯视/仰视，共 1439 张 900×1200 AI 参考图，素模线稿风格；仅限内部测试开发，含成人向体系 `sexy`/`pair`）。给生图/生视频找动作参考，秒回，不走长任务。
> **只有静态摆姿**（站/坐/跪/躺/趴/蹲、双人拥抱等），没有跑、跳、打斗类动态动作——要这些别在这里找。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| query | str | "" | 中/英/口语都行（`躺` / `回头看` / `hands behind head` / `P012`），匹配姿势名 + 看图生成的中英关键词与描述；空格或逗号分隔多词为 AND；留空=全部 |
| system | str | "all" | `full`（全身单人·标准）/ `sexy`（全身单人·性感）/ `upper`（上半身单人）/ `pair`（双人）/ `all` |
| category | str | "" | 动作分类（站姿/坐姿/趴卧/跪立/蹲姿…；取自结果 `category` 或留空时返回的 `meta`） |
| angle | str | "all" | `front`/`diag`/`side`/`high`/`low`；指定后每组只留该视角 |
| limit / offset | int | 20 / 0 | 分页（limit ≤ 200，按姿势组计；compact 时 ≤ 300） |
| compact | bool | false | 精简模式：只回 `id/system/category/name/angles/desc`，不带图片 URL；`compact=true, limit=300` 一次列完全库（约 8K token） |

返回 `{items:[{id,system,system_name,number,category,name,desc,images:[{id,angle,angle_name,thumbnail,image}]}], total, has_more, match}`；query 和 category 都空（且非 compact）时附 `meta`（体系/分类计数）。

**怎么找**：先用 1~2 个短词搜（`躺`、`回头`、`kneeling`）。`match:"partial"` = 没有姿势命中全部词，结果只是近似——减词/换词重搜；还找不到就 `compact=true, limit=300`（可带 system/category 缩小）列出全库，按 `name`/`desc` 自己挑 id。`thumbnail`/`image` 是需登录的库内 URL，**不能直接当参考图传给其他工具**——先 `pose_fetch`。

### pose_fetch
按 `pose_search` 的 id 取原图（900×1200 PNG），存进资源库，返回公开 URL，可直接作为 `generate_image` 的 `reference_images` / `generate_video` 参考图。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| pose_id | str | required | 姿势 id（如 `full_single_P001`，取全部视角）或单张 id（如 `full_single_P001_side`） |
| angle | str | "all" | 只取某视角（`front`/`diag`/`side`/`high`/`low`）；pose_id 是单张 id 时忽略 |

输出按 正面/斜侧/侧面/俯视/仰视 顺序的 PNG URL 列表。

```bash
python "<skill_path>/scripts/call_grfal.py" --tool pose_search --params "{\"query\": \"回头\", \"system\": \"full\"}"
python "<skill_path>/scripts/call_grfal.py" --tool pose_fetch --params "{\"pose_id\": \"full_single_P066\", \"angle\": \"diag\"}"
```

---

## Image Processing

### liveportrait
Adjust face expressions. All params range -1.0 to 1.0 (0 = no change); wink is 0.0 to 1.0.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| image_paths | List[str] | required | Face images. Use `--file image_paths=path` |
| rotate_pitch | float | 0 | Pitch rotation (nodding), -1~1 |
| rotate_yaw | float | 0 | Yaw rotation (shaking head), -1~1 |
| rotate_roll | float | 0 | Roll rotation (tilting head), -1~1 |
| blink | float | 0 | Blink, -1~1 |
| eyebrow | float | 0 | Eyebrow raise/lower, -1~1 |
| wink | float | 0 | Single-eye wink, 0~1 |
| pupil_x | float | 0 | Pupil horizontal shift, -1~1 |
| pupil_y | float | 0 | Pupil vertical shift, -1~1 |
| aaa | float | 0 | Mouth open (aaa), -1~1 |
| eee | float | 0 | Mouth shape (eee), -1~1 |
| woo | float | 0 | Mouth shape (woo), -1~1 |
| smile | float | 0 | Smile, -1~1 |

### upscale_image
Image super-resolution. 倍数固定 2x（各档模板写死），**没有 scale 参数**，传了会被忽略。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| image_paths | List[str] | required | Images to upscale. Use `--file image_paths=path` |
| model | str | SeedVR | See table below |

| model | 什么时候选它 |
|-------|-------------|
| `SeedVR` (默认) | 通用，快 |
| `Crystal` | 锐化向 |
| `Topaz` | Topaz Standard V2，真人照片；**默认开人脸增强**，风格化/二次元脸会被往写实修 |
| `TopazCG` | Topaz CGI 模型，3D 渲染图、游戏 CG；不做人脸增强 |
| `TopazText` | Topaz Text Refine，带文字的 UI 图 / 广告图，字形边缘不糊 |
| `TopazAlpha` | WARNING **全站唯一保 alpha 通道的档**。`remove_background` / `chroma_key` / `image_layered` / `video_to_sprite_sheet` 产出的 RGBA 图要放大**必须**选它——其余档会把透明背景压成不透明。代价是慢（1024 见方约 4 分钟）且输出是 4x 边长而非 2x |
| `Recraft` | 插画向 |
| `Ideogram` | 保字（图内文字） |
| `Sima` | 快 |
| `Flux` | 重构式放大（会改细节） |

### restore_image
Smart-dispatch image restoration (deblur / denoise / dehaze / face restore / document sharpen). Pick `defect` per the dominant defect; routes to NAFNet / MixDehazeNet / CodeFormer / DocRes endpoints internally.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| image_paths | List[str] | required | Images. Use `--file image_paths=path` |
| defect | str | "去模糊" | Mode: 去模糊 (NAFNet/deblur) / 去噪 (NAFNet/denoise) / 去雾 (mix-dehaze-net, outdoor) / 修脸 (CodeFormer, identity-preserving) / 文档清晰 (DocRes/appearance) |
| fidelity | float | 0.6 | CodeFormer 修脸 only. 0=美化优先(身份可能漂移), 1=最大保身份, 推荐 0.5~0.7 |

```bash
# 去模糊
python "<skill_path>/scripts/call_grfal.py" --tool restore_image \
  --params "{\"defect\": \"去模糊\"}" --file image_paths=blurry.jpg

# 修脸（高保真度，老照片优先保身份）
python "<skill_path>/scripts/call_grfal.py" --tool restore_image \
  --params "{\"defect\": \"修脸\", \"fidelity\": 0.8}" --file image_paths=old_portrait.jpg

# 文档清晰化
python "<skill_path>/scripts/call_grfal.py" --tool restore_image \
  --params "{\"defect\": \"文档清晰\"}" --file image_paths=scan.jpg
```

> **不是 `restore_image`，而是 `upscale_image`** if the only problem is "low resolution / want bigger" — restore_image 只修瑕疵不放大。两个能串：先 `restore_image` 修，再 `upscale_image` 放大。

### remove_background
AI background removal.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| image_paths | List[str] | required | Images. Use `--file image_paths=path` |
| add_edge | bool | false | Add white edge around subject |

### replace_background
Replace background with AI-generated one.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| image_paths | List[str] | required | Images. Use `--file image_paths=path` |
| background_prompt | str | required | Description of new background |
| light_direction | str | "无" | Light direction for compositing |

### image_resize
Unified resize / outpaint entry. Auto-routes to one of three paths based on input
(transparent to caller):

- **Transparent PNG** → local PIL (preserves alpha)
- **Safe-zone preset (X2双端 / P2双端) or explicit safe_width/safe_height** → AI edge fill
  via `openai/gpt-image-2.5/flare/edit` (game art "phone + pad" dual-screen adaptation)
- **Other** → `fal-ai/smart-resize` (2K nano-banana-pro recomposition)

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| image_paths | List[str] | required | Images. Use `--file image_paths=path` |
| preset | str | "" | Aspect preset (overrides width/height). One of: `1:1` `16:9` `9:16` `4:3` `3:4` `4:5` `5:4` `X2双端` `P2双端` |
| width | int | 0 | Target width (px). Required when preset is empty |
| height | int | 0 | Target height (px). Required when preset is empty |
| safe_width | int | 0 | Safe-zone width. Non-zero enables dual-screen mode (main visual fits inside, edges AI-filled) |
| safe_height | int | 0 | Safe-zone height. Used together with safe_width |

**Examples**
- Resize to 1080×1920: `preset=9:16` (or `width=1080 height=1920`)
- X2 dual-screen adaptation: `preset=X2双端` (auto: 1440×1920 + safe 1080×1920)
- Custom dual-screen: `width=1600 height=2400 safe_width=1200 safe_height=2400`

### image_remove_lighting
Remove uneven lighting, restore uniform illumination.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| image_paths | List[str] | required | Images. Use `--file image_paths=path` |

### image_group_photo
Multi-character composite photo.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| image_paths | List[str] | required | Character images. Use `--file image_paths=path` |
| prompt | str | required | Scene description |

### face_swap
Face swap - replace the head in a body image with a face from a reference image. Supports multiple models.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| body_image | str | required | Body image (the base image to keep). Use `--file body_image=path` |
| face_image | str | required | Face reference image (head to transplant). Use `--file face_image=path` |
| model | str | "HY-WU Edit (默认)" | Model: "HY-WU Edit (默认)" (best quality), "Flux LoRA", "Qwen 2511 LoRA" |
| prompt | str | (see below) | Swap instruction prompt. Can be customized for specific needs |

**Models:**
- **HY-WU Edit (默认)**: Native image editing model, best overall quality, safety checker disabled
- **Flux LoRA**: Flux Klein 9B + custom head_swap LoRA
- **Qwen 2511 LoRA**: Qwen image edit + custom head_swap LoRA

**Default prompt** (recommended, produces best results):
```
head_swap: start with Picture 1 as the base image, keeping its lighting, environment, and background. remove the head from Picture 1 completely and replace it with the head from Picture 2, strictly preserving the hair, eye color, nose structure of Picture 2. copy the direction of the eye, head rotation, micro expressions from Picture 1, high quality, sharp details, 4k. Describe the expression in Picture 1 and copy it to the new image.
```

```bash
# Face swap with default model (HY-WU Edit, recommended)
python call_grfal.py --tool face_swap --file body_image=body.png --file face_image=face.png

# Face swap with specific model
python call_grfal.py --tool face_swap --file body_image=body.png --file face_image=face.png --params "{\"model\": \"Flux LoRA\"}"

# Face swap with custom prompt
python call_grfal.py --tool face_swap --file body_image=body.png --file face_image=face.png --params "{\"prompt\": \"head_swap: replace the head in Picture 1 with the face from Picture 2, keep the hairstyle from Picture 2, match the lighting of Picture 1\"}"
```

### image_camera_angle
Change camera viewing angle.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| image_paths | List[str] | required | Images. Use `--file image_paths=path` |
| horizontal_angle | float | 0 | Horizontal rotation angle |
| vertical_angle | float | 0 | Vertical rotation angle |

### image_keyframe
Generate video keyframes/storyboards.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| image_paths | List[str] | required | Reference images. Use `--file image_paths=path` |
| prompt | str | required | Keyframe description |

### image_layered
Semantic layer separation: splits an image into [background, element layers...] as full-frame transparent PNGs, each element in its ORIGINAL position. long_running. Note: only `engine=grounded` is pixel-faithful (stack ≈ original image); the default `official` engine redraws every layer, so restacking is a close approximation, not the original pixels.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| image_paths | List[str] | required | Images to separate. Use `--file image_paths=path` |
| engine | str | "official" | `official` (default & what the web UI uses: Seedream 5.0 Pro's own layerize endpoint — one call returns base + up to 16 layers with model-written layer names; elements are redrawn & amodal-completed, background inpainted by the model) / `grounded` (cut from ORIGINAL pixels, move-safe, the only pixel-faithful engine) / `seedream` (the older self-built disassembly pipeline, kept as fallback; unstable — measured runs that blew up layer scale or garbled on-image text) / `sam` (legacy object-only SAM; the only engine that honors auto_detect/num_layers). Images with aspect ratio > 3:1 are rejected. |
| prompt | str | "" | official engine only: English description of which elements to separate. Empty = model decides. |
| auto_detect | bool | true | sam engine only: AI decides which elements to separate |
| num_layers | int | 6 | sam engine only (1-8), when auto_detect=false |

Per-layer name is in each output's sidecar meta `prompt`. First output = clean background layer.

### image_layered_box
Manually box-select one region of an image and cut it into a single full-frame transparent layer -- supplements elements that image_layered's auto detection missed (flat UI plates, bubbles). Fast (not long_running).

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| image_paths | List[str] | required | Same source image. Use `--file image_paths=path` |
| box | List[float] | required | [x1, y1, x2, y2] in ORIGINAL image pixels |
| mode | str | "crop" | `crop` = rectangle cut (reliable for plates/bubbles) / `cutout` = SAM edge-accurate cutout (falls back to crop on miss) |

### image_split
Split image into sub-images and upscale each.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| image_paths | List[str] | required | Images. Use `--file image_paths=path` |

---

## Video Generation

### generate_video
Text-to-video and image-to-video generation with advanced control modes.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| prompt | str | required | Video description |
| reference_images | List[str] | [] | Reference images/videos. Use `--file reference_images=path` (can specify multiple times) |
| ref_types | str | "" | Reference types (comma-separated): "首帧图像,尾帧图像,元素参考,参考视频,参考音频,动作参考,**续接**". If omitted, first image defaults to 首帧, others to 元素参考. 续接：上传一段视频让模型从其末尾续写下文（仅 supports_extend=true 的模型可用：seadance/seadance25/seadance_mini/ltx23/flux3；flux3 走原生 extend 端点仅收单视频。⚠️ ltx 升 2.5 后不支持续接，续接走 ltx23） |
| model | str | "seadance25" | Model（按线上使用频次排序；**不传默认 seadance25**，以 `--tool-schema generate_video` 为准）: **seadance**(最常用), **seadance25**(默认·Seedance 2.5·单次最长30s·参考30图+10视频+10音频·Draft 480p/720p/480p), **seadance_mini**(2.0 快/省版·封顶720p), kling, **vidu**(首帧/元素参考≤12=Vidu Q4·到 2k/4k；文生/首尾帧=q3、参考视频=q2-pro), sora, **ltx**(LTX 2.5·text/ff/fflf/**audio音频驱动**·6/8/10s·720p|1080p), **ltx23**(LTX 2.3·元素参考/参考视频/续接/5-20s), veo3, **gemini_omni**(谷歌Omni Flash·独立于veo·快), happyhorse, wan, hailuo, **hailuo_max**(H3-Max·H3 后训练变体·text/ff/fflf/元素参考≤9/**首帧(+尾帧)+元素参考**/参考视频·480P|768P|1080P 无 2K), luma_ray32, grok, runway |
| duration | int / "auto" | "auto" | Duration in seconds. **留空 / `"auto"` / 脏值 → 自动**（能推断的走 LLM 从 prompt 推断；seadance 等让模型自决）。给数字（`10` 或 `"10"`）→ 显式控制，并**智能兜底**：越界自动 clamp、非离散选项自动**吸附到最近合法值**，绝不报错。各模型范围见下方 Model Notes（seadance 4-15s、**seadance25 4-30s**、grok 4-15s、vidu 3-16s、wan 5/10/15s、veo3 4/6/8s、gemini_omni 3-10s、sora 4/8/12s、luma_ray32 5/10s、**ltx 6/8/10s**（2.5 pro 档）、**ltx23 5-20s**、happyhorse 3-15s、kling 3-15s、hailuo 5-15s、**hailuo_max 5-15s**、runway 2-10s）。 |
| aspect_ratio | str / None | None | 可选指定（"16:9" / "9:16" / "21:9" / "9:21" 等）。**留空 / `"auto"` / 脏值都走自动推断**（prompt 显式比例 → 参考素材尺寸 → LLM 推断，依次降级）。前端约定永远传 `"auto"` 来对齐 Gradio 严格 input 校验。 |
| resolution | str / None | None | 可选输出分辨率档位。显式传 `"auto"` 使用 workflow 默认档。Seedance 普通生成支持 `720p`/`480p`，旧的 1080p/4K 请求按 720p 执行。Seedance 2.5 的 skill 调用省略分辨率时使用 `draft` 出 480p 样片；超 30 秒的多段分镜请显式选 720p。样片确认后用 `generate_video_final(draft_task_id=<draft_id>)` 续生 1080p 成片。其他模型：veo3 `4k/1080p/720p`、vidu `4k/2k/1080p/720p/540p/360p`（**按模式收窄**：首帧/元素参考走 Q4，支持 `4k/2k/1080p/720p/540p`、无 360p（选 360p 抬到 540p）；文生/首尾帧/参考视频封顶 1080p，选 2k/4k 就近钳到 1080p，不报错）、sora `true_1080p/1080p/720p`、luma_ray32 `1080p/720p/540p`、wan `1080p/720p`、grok `1080p/720p/480p`（**按模式收窄**：文生/首帧支持 1080p，多参考图端点封顶 720p，选高了服务端就近向下钳制不报错）。**ltx** `720p/1080p`（LTX 2.5 把比例与清晰度拆成两个字段后才可选档）。**hailuo_max** `1080p/768p/480p`（2026-09-08 上游补上 1080P；它是「768P 原生结果的 latent 精修」而非原生 1080P 生成，价格却是 768P 的两倍。**仍没有 2K**——照 hailuo 传 2k 会被当不支持档位忽略）。其余模型（kling/hailuo/ltx23/happyhorse/runway）暂不支持选档，传了也走自动（hailuo 03 固定 2K，端点只有这一档）。 |
| skip_prompt_enhance | bool | false | **跳过 GRFal 的「导演级润色」**，把 prompt 原样下发给模型（所有视频模型通用），同时省掉那次 LLM 调用。默认 false = 先让 LLM 按导演视角改写 prompt：适合一句话随手出片，但会**改掉你写的镜头**——2026-10-29 同一条 hailuo_max 玩法 prompt 对照：润色后变成「特写 → 拉远到大全景」的电影运镜、机位距离来回变好几倍；不润色则 10s 全程稳定的第三人称跟拍。**镜头/分镜已写死的场景必须传 true**：游戏玩法设计稿视频（game-gen video-first）、逐镜续拍/帧链（交互电影 last_frame 就是这么用的）、已调好的 seedance 分镜 prompt。空 prompt + true 直接报错（没有可改写的内容） |

**Advanced Control Modes:**
- **首帧 (First Frame)**: Control starting frame only
- **首尾帧 (fflf)**: Control both start and end frames
- **元素参考 (Element)**: Insert specific elements/characters into video
- **fflf + 元素 (fflf_element)**: kling / luma_ray32 / hailuo_max - combine a start frame (optionally an end frame) + element references. 有尾帧时元素上限按模型：kling 截到 2 张，hailuo_max 不截（≤9）；luma_ray32 不支持尾帧
- **参考视频 (Video Reference)**: Generate video from reference video (max 10s for Kling, 15s for Seadance)。flux3 的参考视频 = `blackforestlabs/flux-3/edit-video` 纯指令改写（保运动/时序/构图），**仅收单个视频**，附加参考视频/图/音频会被直接拒绝；与它的「续接」是两个不同端点
- **参考音频 (Audio Reference)**: Seadance 2.0 only - reference audio for voice/music/sound cloning
- **续接 (Extend)**: seadance/seadance25/seadance_mini/ltx23/flux3 - 从上传视频的最后一帧无缝续写下文。seadance 系/ltx23 走 video_reference 协议（自动裁尾段 + prompt 前嫁接续写指令）；flux3 走原生 extend-video 端点（仅收单视频、比例跟随源视频、直出音频）。与 "参考视频" 拼接多段不同，"续接" 是单段视频的延续

**Model Notes:**
- **seadance** (即梦豆包2.0, Seedance 2.0): Most versatile model. Supports all modes + audio reference + web search.
  - **Multimodal reference**: Mix up to 9 images + 3 videos + 3 audio files in a single request
  - **Audio reference** (`ref_types` includes "参考音频"): Clone voice timbre, music melody, or dialogue from audio files (.wav/.mp3)
  - **Video editing**: Upload source video as "参考视频" + optional ref images + edit instructions in prompt (e.g., "replace X with Y in 视频1")
  - **Video extending**: Upload 1-3 video clips as "参考视频" + transition descriptions to stitch them into a continuous video
  - **Web search**: Automatically enabled for text-only mode; model decides whether to search based on prompt
  - Duration: 4-15s (auto by default), aspect ratios: 21:9/16:9/4:3/1:1/3:4/9:16
  - Generates audio by default (video includes sound)
  - Prompt format: use "图片N", "视频N", "音频N" to reference the Nth image/video/audio in order
- **seadance25** (即梦豆包2.5, Seedance 2.5): 2.5 换代版，同 5 模式 + 续接 + 视频修改。相对 2.0 的差异：
  - **单次最长 30s**（2.0 是 15s）——4-30s 整数秒，没有更长的档（31s 起直接报错）
  - **参考预算大涨**：最多 30 张图 + 10 段视频 + 10 段音频（2.0 是 9+3+3）。视频/音频每段 1.8-30.2s、
    合计不超过 30.2s；所有模态文件总数 ≤50
  - **prompt 引用语法是 `@Image 1` / `@Video 1` / `@Audio 1`**（2.0 用「图片N/视频N/音频N」，别混用）
  - **真视频编辑**（`video_modify` 或 ref_types="参考视频"）：换主体/改色/去水印/去BGM保人声，
    输出画幅与时长强制跟随源视频（prompt 里别要求改这两项）
  - 负向指令（"no subtitles, no background music"）在 2.5 上才可靠遵从
  - 直出支持 720p 或 480p，skill 默认 480p Draft 样片。
  - ⚠️ 比例不支持 `9:21`（其余 21:9/16:9/4:3/1:1/3:4/9:16 都支持）
  - 直出后端为 volc → pika → fal，Draft 为 volc → fal；**视频修改仅 volc**（fal/pika 都无 2.5 编辑端点）
  - 价格显著高于 2.0：720p 约 ¥1.51/s（volc）/ $0.473/s（fal），480p 约 ¥0.67/s / $0.22/s；
- **seadance_mini** (即梦豆包2.0 Mini, Seedance 2.0 Mini): seadance 的快/省平行版（约半价、出片更快）。同 5 模式（text/ff/fflf/element/video_reference）+ 续接，参数与 seadance 一致。**分辨率封顶 720p**（仅 `720p`/`480p`，无 1080p/4k）。适合批量/试验/成本敏感场景。
- **grok** (Grok Imagine Video by xAI, v1.5): 三模式 — 文生视频(ref_types 留空)、首帧图生视频("首帧图像")、多参考图生视频("元素参考"，最多 **7** 张 + 可选 1 条参考音频)。1-15s。分辨率 text/首帧支持 1080p，多参考图端点封顶 720p（选 1080p 会自动钳到 720p，不报错）。视频修改走 edit-video（无 v1.5 版）。
- **happyhorse** (阿里百炼 HappyHorse 1.1): 全模式视频生成（text/ff/element/video_reference）。视频默认带音频直出（不可关闭推理音频）。
  - **t2v** (text-to-video): 文生视频，prompt 必填
  - **i2v** (ff, image-to-video): 首帧图生视频
  - **r2v** (element): 元素参考，最多 9 张参考图
  - **video-edit** (video_reference): 视频改写，可选附加参考图（双入口：generate_video with ref_types="参考视频" 或 video_modify）
  - 版本：text/ff/element 三模态已升 1.1（aliyun `happyhorse-1.1-*` / fal `alibaba/happy-horse/v1.1/*`）；video_reference/video_modify(video-edit) 仍 1.0（fal 无 v1.1 video-edit 端点）
  - Duration: 3-15s (integer), 分辨率 720P/1080P (默认 1080P)
  - Backends: aliyun (主，全模式) + fal failover (仅 text/ff，element/video_reference 仅 aliyun)
  - 账号需在百炼控制台申请加白后激活；watermark 默认 false（true 在右下角加 "Happy Horse" 字样）
- **gemini_omni** (谷歌 Gemini Omni Flash): fal `google/gemini-omni-flash` 视频套装，**独立于 veo**。快、端点极简。三生成模式 + 视频编辑：
  - **text** (t2v): 文生视频
  - **ff** (i2v, image-to-video): 首帧图生视频（ref_types="首帧图像" + 1 图）
  - **element** (reference-to-video): 多参考图生视频，最多 10 张（ref_types="元素参考"）。**prompt 内可用 `<IMAGE_REF_0>`/`<IMAGE_REF_1>` 标签把第 N 张参考图绑到具体角色/物体**
  - **video-edit** (edit): 纯指令编辑，prompt 用简单指令最佳（如 "make this video anime, keep everything else the same"），不吃参考图。**双入口**：generate_video with ref_types="参考视频"（video_reference 模式）或独立 video_modify 工具，都走同一 edit 端点
  - 端点极简：仅 `prompt` + 图/视频 + `aspect_ratio` + `duration`。**只支持 16:9 / 9:16**（其余比例按朝向就近钳），时长 **int 3-10s（默认 8）**。**没有** resolution / audio / negative_prompt / 首尾帧(fflf) 开关
  - Backend: fal only
- **hailuo** (MiniMax 海螺 03, 2026-07-31 从 2.3 换代): 四模式 text / ff / fflf / element，fal 单后端。**03 合并了 2.3 的 pro/standard 分档**，只有一套端点。
  - **text** (t2v): 文生视频
  - **ff** / **fflf** (i2v): 首帧、首尾帧同一端点（03 原生支持尾帧，不再退回上一代 02）。**输出画幅跟随首帧**，该端点没有比例参数
  - **element** (reference-to-video): 多参考图生视频，最多 **9 张**（ref_types="元素参考"）。**prompt 内按 `Image 1`/`Image 2` 的顺序引用第 N 张参考图**（与 seadance 的「图片N」、gemini_omni 的 `<IMAGE_REF_0>` 是三套不同写法，别混用）
  - Duration: **int 5-15s**（默认 5）；分辨率**固定 2K**（端点只有这一档，不可选）
  - 比例（text/element）：21:9 / 16:9 / 4:3 / 1:1 / 3:4 / 9:16
  - 端点极简：**没有** prompt_optimizer / enable_safety_checker / negative_prompt（2.3 有 prompt 优化开关，03 已移除）
  - 计价 2K $0.26/s；element 模式前 5 张参考图免费、每多 1 张 +$0.04
- **hailuo_max** (MiniMax H3-Max, 2026-08-27 接入 / 2026-09-01 补 ref2v / 2026-09-08 补 1080P 档): H3 的后训练变体，fal 单后端。
  模式：**text / ff / fflf / 元素参考 / 首帧(+尾帧)+元素参考 / 参考视频**（比 `hailuo` 多一个首尾帧+元素组合）。
  - **text** (t2v)：比例 21:9 / 16:9 / 4:3 / 1:1 / 3:4 / 9:16
  - **ff** / **fflf** (i2v)：首帧、首尾帧同一端点（原生 `end_image_url`）。**输出画幅跟随首帧**，该端点无比例参数
  - **元素参考 / 参考视频** (ref2v)：同一端点。参考图 ≤9 张、参考视频 ≤3 段、参考音频 ≤3 段
    （视频/音频每段 2-15s、合计 ≤15s；图+视频+音频合计 ≤12 个文件；音频不能单独作为唯一参考）。
    prompt 里按 **Image 1 / Video 1 / Audio 1** 的「模态+序号」引用各素材（同 `hailuo`，别用「图片N」那套）
  - **首帧(+尾帧)+元素参考** (ref2v，2026-10-08)：`ref_types` 写 `"首帧图像,元素参考,...[,尾帧图像][,参考音频]"`。
    视频精确从首帧开始、停在尾帧（尾帧可省），元素参考负责让角色/物件入画并保持一致；**输出画幅跟随首帧**。
    首尾帧不算参考图：prompt 里的 **Image N 只按元素参考的顺序编号**（首帧不是 Image 1）。
    可再带参考音频（≤3 段）。所有文件合计仍受 9 个文件的上传上限约束（首帧+尾帧+元素+音频）
  - Duration: **int 5-15s**（默认 5）；分辨率 **1080P / 768P / 480P 三档**（默认 768P，**没有 2K**）。
    1080P 是 2026-09-08 补的 latent 精修档（不是原生 1080P 生成），$0.16/s vs 768P $0.08/s、480P $0.05/s
  - 端点自带的提示词改写（`prompt_expansion_mode`）服务端固定关闭；GRFal 自己的「导演级润色」默认仍会改写 prompt，要原样下发传 `skip_prompt_enhance: true`（见上方参数表）
- For video files, they will be auto-detected as videos; set `ref_types` to "参考视频"
- For audio files (.wav/.mp3), they will be auto-detected; `ref_types` auto-set to "参考音频" (Seadance only)
- **vidu**: Supports text, first-frame, first+last-frame (fflf), element reference (up to 12 images), and video reference (up to 4 images + 2 videos).
  - **First-frame (ff) and element modes use Vidu Q4** (2026-10, via fal; native Vidu q3 as fallback). Q4 resolution: 540p/720p/1080p/**2k/4k** (no 360p). ff output aspect follows the first frame (no aspect_ratio). Audio output on by default
  - fflf / text modes use viduq3 (Q4 has no such endpoints; max 1080p — 2k/4k requests are clamped to 1080p)
  - Video reference mode uses viduq2-pro (only model supporting video references)
  - Duration: 3-16s. Aspect ratios: 16:9, 9:16, 4:3, 3:4, 1:1
- Kling model supports advanced features such as fflf_element and video_reference
- **ltx** (Lightricks LTX-2.5 Pro): lightricks/ltx-2.5/*/pro 系列（2026-08-12 从 2.3 换代）。四模式：
  - **text** (t2v): 文生视频
  - **ff** (i2v): 首帧控制图生视频
  - **fflf**: 首尾帧过渡（2.5 新增，LTX 2.3 没有）
  - **audio**: **音频驱动生视频**（2.5 新增）。ref_types 传 "参考音频"，音轨是**主驱动**——画面按音乐/台词的节奏与时长生成，不是给画面配一条音色参考。可单独用音频，也可再配 1 张首帧图（ref_types="参考音频,首帧图像"）。音频须 2-20s（超长自动裁到 20s）；此模式端点无时长/分辨率入参，输出跟随音频、固定 1080p@24fps，传 `duration`/`resolution` 不生效
  - 全模式直出原生音频。比例只支持 **16:9 / 9:16**（其它比例按朝向自动就近钳制；ff/fflf/audio 不指定时跟随首帧画幅）
  - Duration: 6/8/10s（pro 档端点枚举，`duration` 留空走 LLM 推断后吸附到最近档）。⚠️ 比 2.3 的 20s **短**——要长片/元素参考/参考视频/续接请改用 `ltx23`
  - Resolution: 720p / 1080p 可选（$0.12 / $0.17 每秒）
  - 新增 `camera_motion` 运镜枚举（dolly_in/out/left/right、jib_up/down、static、focus_shift），目前未经 tool 入参暴露
  - Backend: fal only。2.5 无 LoRA 端点，2.3 的 sulphur LoRA 不再生效；也没有 enable_safety_checker 开关
- **ltx23** (Lightricks LTX-2.3 Quality): fal-ai/ltx-2.3-quality 系列，内置 sulphur 默认 LoRA。2.5 没有对应端点的能力保留在这一档。四模式：
  - **text** (t2v) / **ff** (i2v): 同 2.5，但内置 sulphur r1024 LoRA
  - **element**: 元素参考生视频（ingredient 端点，内置 Ingredients IC-LoRA）
  - **video_reference** (ref-video): 参考视频生视频，取参考视频的运动/结构；可选再传 1 张风格/角色锚图（ref_types 用 "参考视频" + 一张图，最多 2 个素材）
  - **续接** (extend): 支持（2.5 不支持——续接复用 video_reference 协议，而 2.5 没有该端点）
  - 视频直出带音频；比例按所选/首帧映射到端点 resolution 枚举（16:9/9:16/1:1/4:3/3:4，不支持的比例如 21:9 会回退）
  - Duration: 5-20s（端点按 num_frames 控制，9-481 帧 @24fps；秒数自动换算成 8k+1 帧）
  - Backend: fal only。enable_safety_checker 已关
- **luma_ray32** (Luma Ray 3.2): luma/agent/ray/v3.2 系列，t2v/i2v 两个端点都支持参考图引导。四模式：
  - **text** (t2v): 文生视频
  - **element**: 纯参考图引导生成（t2v + reference_image_urls，最多 4 张，ref_types 用 "元素参考"）
  - **ff** (i2v): 首帧控制图生视频
  - **fflf_element**: 首帧 + 参考图组合（i2v + reference_image_urls，ref_types 用 "首帧图像,元素参考,..."）
  - Duration: 5s/10s 二选一（10s 价格 2x），不支持尾帧。720p 输出（1080p 4x 价格未开放）
  - Aspect ratios: 16:9/9:16/21:9/4:3/3:4/3:2/2:3/1:1
  - Backend: fal only

```bash
# Text-to-video (duration auto — 不传 duration，由模型/LLM 定长)
python call_grfal.py --tool generate_video --params "{\"prompt\": \"a cat walking\", \"model\": \"kling\"}" --timeout 600

# 显式控制时长（duration 给秒数；越界/非选项会被服务端智能吸附到最近合法值）
python call_grfal.py --tool generate_video --params "{\"prompt\": \"a cat walking\", \"model\": \"ltx\", \"duration\": 10}" --timeout 600

# 显式分辨率档位（resolution 给档位；auto/不支持档位走默认；快出图选 720p 省时省钱）
python call_grfal.py --tool generate_video --params "{\"prompt\": \"a cat walking\", \"model\": \"seadance\", \"resolution\": \"720p\"}" --timeout 600

# 4K 出片（veo3）
python call_grfal.py --tool generate_video --params "{\"prompt\": \"a hummingbird hovering near a flower, ultra slow motion\", \"model\": \"veo3\", \"resolution\": \"4k\"}" --timeout 600

# Sora 高质量 1080p 档（true_1080p）
python call_grfal.py --tool generate_video --params "{\"prompt\": \"a chef plating a dessert in a fine-dining kitchen\", \"model\": \"sora\", \"resolution\": \"true_1080p\"}" --timeout 600

# Vidu Q4 首帧图生视频到 4K（vidu 的首帧/元素参考支持 2k/4k）
python call_grfal.py --tool generate_video --params "{\"prompt\": \"camera slowly orbits the product\", \"model\": \"vidu\", \"resolution\": \"4k\"}" --file reference_images=keyframe.png --timeout 900

# 低档快速预览 / 省钱（vidu 文生视频支持到 360p）
python call_grfal.py --tool generate_video --params "{\"prompt\": \"storyboard rough of a car chase\", \"model\": \"vidu\", \"resolution\": \"360p\"}" --timeout 600

# 时长 + 分辨率组合（两个入参可同时显式控制）
python call_grfal.py --tool generate_video --params "{\"prompt\": \"a dragon flying over a castle\", \"model\": \"seadance\", \"duration\": 8, \"resolution\": \"720p\"}" --timeout 600

# 图生视频 + 指定分辨率（resolution 对所有模式生效，不止文生视频）
python call_grfal.py --tool generate_video --params "{\"prompt\": \"camera slowly pushes in\", \"model\": \"veo3\", \"resolution\": \"4k\"}" --file reference_images=keyframe.png --timeout 600

# Gemini Omni Flash - text-to-video (16:9/9:16 only, duration 3-10s)
python call_grfal.py --tool generate_video --params "{\"prompt\": \"a neon-lit street at night, camera glides forward\", \"model\": \"gemini_omni\", \"aspect_ratio\": \"9:16\", \"duration\": 8}" --timeout 600

# Gemini Omni Flash - image-to-video (first frame)
python call_grfal.py --tool generate_video --params "{\"prompt\": \"the character turns and smiles\", \"model\": \"gemini_omni\", \"ref_types\": \"首帧图像\"}" --file reference_images=keyframe.png --timeout 600

# Gemini Omni Flash - reference-to-video (bind refs with <IMAGE_REF_0> in prompt, up to 10 imgs)
python call_grfal.py --tool generate_video --params "{\"prompt\": \"<IMAGE_REF_0> walks into <IMAGE_REF_1>, cinematic\", \"model\": \"gemini_omni\", \"ref_types\": \"元素参考,元素参考\"}" --file reference_images=hero.png --file reference_images=room.png --timeout 600

# Image-to-video (first frame control)
python call_grfal.py --tool generate_video --params "{\"prompt\": \"camera slowly pans\", \"model\": \"kling\"}" --file reference_images=keyframe.png --timeout 600

# First + last frame control (fflf)
python call_grfal.py --tool generate_video --params "{\"prompt\": \"smooth transition\", \"model\": \"kling\", \"ref_types\": \"首帧图像,尾帧图像\"}" --file reference_images=start.png --file reference_images=end.png --timeout 600

# First frame + element reference (fflf_element: kling / luma_ray32 / hailuo_max)
python call_grfal.py --tool generate_video --params "{\"prompt\": \"character walks through scene\", \"model\": \"kling\", \"ref_types\": \"首帧图像,元素参考,元素参考\"}" --file reference_images=bg.png --file reference_images=char1.png --file reference_images=char2.png --timeout 600

# hailuo_max: first frame + element + end frame (prompt refers to the element as Image 1)
python call_grfal.py --tool generate_video --params "{\"prompt\": \"camera pushes in on the woman; Image 1, the orange cat, trots past behind her\", \"model\": \"hailuo_max\", \"ref_types\": \"首帧图像,元素参考,尾帧图像\", \"duration\": 5}" --file reference_images=first.png --file reference_images=cat.png --file reference_images=last.png --timeout 900

# Video reference mode (video-to-video)
python call_grfal.py --tool generate_video --params "{\"prompt\": \"make it more cinematic\", \"model\": \"kling\", \"ref_types\": \"参考视频\", \"duration\": 10}" --file reference_images=input.mp4 --timeout 600

# Grok Imagine - multi-reference element mode (up to 4 images)
python call_grfal.py --tool generate_video --params "{\"prompt\": \"the characters interact in an epic battle scene\", \"model\": \"grok\", \"ref_types\": \"元素参考,元素参考\"}" --file reference_images=char1.png --file reference_images=char2.png --timeout 600

# Seedance 2.0 - multimodal reference (images + video + audio)
python call_grfal.py --tool generate_video --params "{\"prompt\": \"参考图片1的角色形象，使用视频1的运镜方式，音色参考音频1\", \"model\": \"seadance\", \"ref_types\": \"元素参考,参考视频,参考音频\"}" --file reference_images=character.png --file reference_images=camera_ref.mp4 --file reference_images=voice_ref.mp3 --timeout 600

# Seedance 2.0 - video editing (replace object in video)
python call_grfal.py --tool generate_video --params "{\"prompt\": \"将视频1中的香水替换成图片1中的面霜，运镜不变\", \"model\": \"seadance\", \"ref_types\": \"参考视频,元素参考\"}" --file reference_images=source_video.mp4 --file reference_images=replacement.png --timeout 600

# Seedance 2.0 - video extending (stitch 2-3 clips)
python call_grfal.py --tool generate_video --params "{\"prompt\": \"视频1画面结束后，镜头转场进入室内，接视频2\", \"model\": \"seadance\", \"ref_types\": \"参考视频,参考视频\"}" --file reference_images=clip1.mp4 --file reference_images=clip2.mp4 --timeout 600

# Seedance 2.0 - 续接 (从上传视频末尾续写下文，单段)
# 与 "参考视频" 拼接多段不同：续接走 video_reference + 自动裁尾段 + EXTEND prompt 前缀，模型从末帧续画
python call_grfal.py --tool generate_video --params "{\"prompt\": \"镜头拉远，主角缓缓转身离开\", \"model\": \"seadance\", \"ref_types\": \"续接\"}" --file reference_images=previous.mp4 --timeout 600

# HappyHorse - text-to-video (t2v)
python call_grfal.py --tool generate_video --params "{\"prompt\": \"a horse galloping across a sunset prairie, cinematic\", \"model\": \"happyhorse\", \"duration\": 5}" --timeout 600

# HappyHorse - image-to-video (i2v / 首帧)
python call_grfal.py --tool generate_video --params "{\"prompt\": \"the character starts to dance gracefully\", \"model\": \"happyhorse\", \"duration\": 5}" --file reference_images=keyframe.png --timeout 600

# HappyHorse - element reference (r2v, max 9 images)
python call_grfal.py --tool generate_video --params "{\"prompt\": \"角色在城市夜景中奔跑\", \"model\": \"happyhorse\", \"ref_types\": \"元素参考,元素参考\"}" --file reference_images=char.png --file reference_images=scene.png --timeout 600

# HappyHorse - video edit (video_reference)
python call_grfal.py --tool generate_video --params "{\"prompt\": \"换成赛博朋克风格的霓虹夜景\", \"model\": \"happyhorse\", \"ref_types\": \"参考视频\"}" --file reference_images=input.mp4 --timeout 600
```

### shot_composer_generate
3D Shot Composer 分镜摆台出片管线（long_running）。前端 `/v2/shot-composer` 用 3D 摆台（灰模假人+几何体道具+相机机位）截出**灰模构图帧**，本工具逐镜头把它变成成片：灰模帧 → restyle 成真实感关键帧（构图/站位/机位严格锁定）→ 首帧/首尾帧出视频 → ffmpeg 拼接。程序化调用时灰模帧也可以是任何 previz 渲染图（Blender 灰模、GPT 拼的构图草图等）。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| prompt | str | "" | 全局风格描述（如 "IMAX photorealistic, rainy midnight"），拼进每镜 prompt 尾部 |
| reference_images | List[str] | required | **所有文件的有序统一列表**：灰模构图帧 + 角色/风格参考图混排。`--file reference_images=path` 多次传 |
| shots_json | str (JSON) | required | `{"shots": [{"frames": [文件索引...], "prompt": "镜头描述", "duration": 秒, "chain_prev": false, "motion": 文件索引}], "style_refs": [文件索引...]}`。frames/style_refs/motion 都是 reference_images 的**下标**。镜头 ≤8；restyle 模式每镜 ≤2 帧（首/尾），direct 模式 ≤4。**motion**=灰盒运动参考视频（前端时间轴录制或任何 previz clip，webm/mp4 均可，自动归一）——有 motion 时走 参考视频 v2v restyle（相机轨迹+走位+节奏运动级约束，优先于首尾帧），重绘关键帧降为画面观感锚（元素参考）；只有 motion 没有 frames 也是合法镜头（纯 v2v） |
| video_model | str | "seadance" | 视频模型，需支持 ff/fflf：seadance/seadance_mini/kling/vidu/wan/veo3/hailuo/luma_ray32 等 |
| image_model | str | "gemini" | 灰模重绘模型：gemini(Nano Banana)/seedream/nanobanana_lite |
| keyframe_mode | str | "restyle" | **restyle**=灰模先重绘成真实感关键帧再出视频（推荐）；**direct**=灰模帧直接作元素参考（prompt 内可用 @FRAME n → 自动转 `<IMAGE_REF_n>`） |
| aspect_ratio | str / None | None | 比例（"16:9"/"9:16"…），透传生图+生视频 |
| resolution | str / None | None | 视频分辨率档位，Seedance 2.5 的 skill 默认 `draft`，可选 720p/480p 直出 |
| stitch | bool | true | 多镜头是否 ffmpeg 拼成 final.mp4 |

**语义要点：**
- 镜头 prompt 里的 `@FRAME 1`/`@FRAME 2` 引用截帧：restyle/fflf 模式帧已物理绑定首/尾槽位，mention 自动改写为 "the opening/closing frame"；direct 模式改写为 `<IMAGE_REF_n>`
- `chain_prev: true`（第 2+ 镜）：首帧自动用上一镜**生成视频的末帧**（ffmpeg 抽取，已是真实感、跳过重绘）——跨镜头无缝衔接；该镜自己截的帧作尾帧
- style_refs 每镜重绘都带上 → 跨镜头角色/风格一致
- 返回 `{"shots": [{index, keyframes, video, prompt}], "final_video"}`；任一镜失败返回 `success:false + error("镜头 n/m 失败")`，**已完成镜头的产物保留在返回里**（不白跑）

```bash
# 两镜头出片：镜头1 首尾帧（frames 0,1），镜头2 一帧 + 续接上镜（chain_prev），hero.png 作角色参考
python call_grfal.py --tool shot_composer_generate \
  --params "{\"prompt\": \"IMAX photorealistic, rainy midnight convenience store\", \"shots_json\": \"{\\\"shots\\\": [{\\\"frames\\\": [0, 1], \\\"prompt\\\": \\\"A man enters from the left @FRAME 1, walks to the counter @FRAME 2\\\", \\\"duration\\\": 5}, {\\\"frames\\\": [2], \\\"prompt\\\": \\\"Cut to a medium two-shot, they talk\\\", \\\"chain_prev\\\": true}], \\\"style_refs\\\": [3]}\", \"video_model\": \"seadance\", \"resolution\": \"720p\"}" \
  --file reference_images=shot1_f1.png --file reference_images=shot1_f2.png --file reference_images=shot2_f1.png --file reference_images=hero.png \
  --timeout 3600

# 单镜头快验（1 帧 → 首帧模式；灰模可以是任何 previz 渲染）
python call_grfal.py --tool shot_composer_generate \
  --params "{\"shots_json\": \"{\\\"shots\\\": [{\\\"frames\\\": [0], \\\"prompt\\\": \\\"handheld push-in on the figure, moody warehouse\\\", \\\"duration\\\": 5}], \\\"style_refs\\\": []}\", \"video_model\": \"seadance_mini\", \"resolution\": \"720p\"}" \
  --file reference_images=previz.png --timeout 1800

# motion 模式（对标 Blockout）：灰盒运动参考视频钉死相机轨迹+走位，关键帧锚画面观感
python call_grfal.py --tool shot_composer_generate \
  --params "{\"shots_json\": \"{\\\"shots\\\": [{\\\"frames\\\": [1], \\\"motion\\\": 0, \\\"prompt\\\": \\\"the guard walks past the crate, camera pushes in\\\", \\\"duration\\\": 5}], \\\"style_refs\\\": []}\", \"video_model\": \"seadance\", \"resolution\": \"720p\"}" \
  --file reference_images=previz_motion.webm --file reference_images=previz_frame.png --timeout 3600
```

---

## Video Processing

### video_upscale
Video super-resolution (2x upscale). long_running.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| video_path | str | required | Video file. Use `--file video_path=path` |
| model | str | bytedance | 按素材类型选，见下表 |

| model | 什么时候选它 | 计价 |
|-------|-------------|------|
| `bytedance` (默认) | 通用 / 真人实拍。输出 2K，并把帧率补到 30fps | $0.0144/s |
| `gaia_cg` | 3D 渲染、游戏 CG。2x，保源帧率不动时间轴 | $0.20/10s@1080p |
| `gaia_anim` | 2D 动画 / 卡通。线条与平色块不被糊成渐变，2x，保源帧率 | $0.10/10s@1080p |

### video_interpolate
插帧 / 真慢动作：生成中间帧，不是复制帧。long_running.

**跟 `video_speed` 的分工**：`video_speed` 是本机 ffmpeg 改 PTS，慢放靠重复帧、看着卡；
这里是云端生成新帧，慢放依然顺滑，代价是按输出帧数计费。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| video_path | str | required | Video file. Use `--file video_path=path` |
| target_fps | int | 60 | 输出帧率 16-120 |
| slowdown_factor | int | 1 | 慢放倍数 1-8。1=只补帧率不慢放；4=时长变 4 倍 |
| model | str | apollo | `apollo`=默认通用运动 / `chronos`=同价的另一套光流权重（遮挡、穿插运动时对照跑）/ `aion`=最强最贵（大位移、强运动模糊才值） |

计价：apollo/chronos 约 $0.30 per 10s of 60fps 1080p 输出，aion 约 $0.80。
成本随**输出**帧数线性涨——慢放 N 倍 = 时长 N 倍 = 价格 N 倍。

### video_modify
Modify video style or elements (video editing with AI).

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| video_path | str | required | Video file. Use `--file video_path=path` |
| prompt | str | required* | Modification description (*prompt 和 reference_images 至少给一个) |
| model | str | varies | Model: kling, wan, runway, happyhorse, seadance, seadance25, seadance_mini, gemini_omni, flux3, ltx, grok, luma_ray32, bernini |
| reference_images | List[str] | [] | Optional reference images for style/element control (当前管线取 1 张) |

**Model Notes (12 模型):**
- Kling (快手): max 10s, supports reference images
- Wan (阿里): max 5s, style transfer
- Runway: max 5s, video-to-video transformation
- HappyHorse (阿里百炼 video-edit): max 15s, 等价于 generate_video + ref_types="参考视频"
- Seadance (即梦豆包2.0): max 15s, 纯指令驱动（无参考图时不走首帧改图）
- Seadance Mini (即梦豆包2.0 Mini): max 15s, 纯指令驱动，同 seadance；快/省版，封顶 720p
- Gemini Omni Flash (谷歌 `google/gemini-omni-flash/edit`): 纯指令编辑，无参考图；**prompt 用简单指令最佳**（"make this video anime, keep everything else the same"）。区域限制 EEA/瑞士/英国（我方服务器不受影响）
- FLUX.3 (`blackforestlabs/flux-3/edit-video`): max 14s（端点限 MP4<50MB/<15s），纯指令改写、保运动/时序/构图，不吃参考图；**比例/时长/分辨率/音频一概不吃**（端点只有 prompt+video_url+safety_tolerance）。$0.03/s@720p，编辑档里最便宜。等价入口：generate_video + ref_types="参考视频"
- LTX: max 10s, 纯指令驱动（ltx/ltx23 两档共用 ltx-2.3-22b/video-to-video——2.5 无 video-to-video 端点）
- Grok: max 8s, 纯指令驱动
- Luma Ray 3.2: max 5s, v2v（带参考图作目标首帧）
- Bernini-R (fal): max 5s, 视频编辑专用双端点——无参考图走 `edit-video`（自然语言指令编辑），带参考图自动切 `reference-edit-video`（参考图的物体/材质/风格带进视频）

**内容审核注意（fal/volc）:**
- 输入视频/参考图含真人形象时大概率被审核拒绝（volc 报 `InputVideoSensitiveContentDetected`，fal 报 `content_policy_violation`）。
- fal 的审核拒绝统一报在 `prompt` 字段上，**不代表文字有问题**——文字无害时先怀疑素材。
- Bernini-R 端点无 `enable_safety_checker` 开关，审核是 fal 服务端强制，绕不开；遇拒换素材或换审核宽松的模型（如 luma_ray32）。

```bash
# Basic video style modification
python call_grfal.py --tool video_modify --params "{\"prompt\": \"make it look like watercolor painting\", \"model\": \"kling\"}" --file video_path=input.mp4 --timeout 600

# Video editing with reference image
python call_grfal.py --tool video_modify --params "{\"prompt\": \"transfer the style\", \"model\": \"kling\"}" --file video_path=input.mp4 --file reference_images=style_ref.png --timeout 600

# Gemini Omni Flash edit (instruction-only, keep everything else the same)
python call_grfal.py --tool video_modify --params "{\"prompt\": \"make this video anime style, keep everything else the same\", \"model\": \"gemini_omni\"}" --file video_path=input.mp4 --timeout 600
```

### video_to_audio
Generate audio/soundtrack for video.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| video_path | str | required | Video file. Use `--file video_path=path` |
| prompt | str | "" | Audio description |

### video_redub / video_dub_script / video_cue_sheet
**视频重配音**：看懂视频 → 生成音频 → ffmpeg 换音轨成片。long_running。三种引擎（`engine`，按视频类型选）：
- **scene**（默认）：Seed-Audio 一遍出片（对白+情绪+环境音混好的浑然底）→ 贴回。适合对白/广播剧；但 Seed-Audio 无时间控制，音效不卡画面。
- **hybrid**：scene 的 Seed-Audio 底 + cue sheet 定时音效叠加 → 时间轴混音。既保留浑然底又拿到音效卡点；成本约 multitrack 的 1/10。
- **multitrack**：环境/配乐/音效/对白全分轨生成，按 cue sheet 时间戳 ffmpeg 落位混音。动作/混剪最优（音效卡视觉事件）；成本最高。

两个「看懂视频」前置工具（可先审阅再喂回 `video_redub`）：
- `video_dub_script(video_path, hints)` → scene 引擎用：出 `[AESTHETIC]/[EXECUTION]` 配音脚本（喂回 `prompt`）。
- `video_cue_sheet(video_path, hints)` → hybrid/multitrack 引擎用：出结构化时间轴 cue sheet JSON（喂回 `cue_sheet`），返回 `{cue_sheet, duration_sec}`。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| video_path | str | required | 原视频。`--file video_path=path` |
| engine | str | scene | `scene` / `hybrid` / `multitrack`（仅 video_redub） |
| prompt | str | "" | scene 引擎=配音脚本（[AESTHETIC]/[EXECUTION]）；hybrid/multitrack=视频理解 hints（cue_sheet 空时才用）。**留空 = 内部自动看懂视频生成** |
| cue_sheet | str | "" | hybrid/multitrack 的时间轴 JSON（video_cue_sheet 产出，可编辑）；留空 = 自动看懂视频生成 |
| hints | str | "" | （video_dub_script / video_cue_sheet）风格/情绪/指定语言或台词 |
| voice / audio_urls / image_url | — | "" | 声音参考（**仅 scene 引擎**，同 audio_scene，全空 = 模型自造声音） |
| speed / volume / pitch | num | 1/1/0 | 韵律（仅 scene 引擎） |

```bash
# 一发入魂：看懂视频 + 自造声音 + 出成片（scene）
python call_grfal.py --tool video_redub --file video_path=clip.mp4 --timeout 600

# 先出脚本审阅，再用指定预设音色重配（scene）
python call_grfal.py --tool video_dub_script --file video_path=clip.mp4 --params "{\"hints\": \"悬疑、中文对白\"}"
python call_grfal.py --tool video_redub --file video_path=clip.mp4 --params "{\"prompt\": \"<上一步脚本>\", \"voice\": \"monkey_king_zh\"}" --timeout 600

# 动作/混剪：多轨时间轴，音效卡画面（multitrack）
python call_grfal.py --tool video_redub --file video_path=action.mp4 --params "{\"engine\": \"multitrack\"}" --timeout 600
# 或先出时间轴审阅再喂回
python call_grfal.py --tool video_cue_sheet --file video_path=action.mp4 --params "{\"hints\": \"重低音、命中音效\"}"
python call_grfal.py --tool video_redub --file video_path=action.mp4 --params "{\"engine\": \"hybrid\", \"cue_sheet\": \"<上一步 JSON>\"}" --timeout 600
```

> 时长以视频为准（ffmpeg 裁齐）；**纯替换音轨（非叠加原声）**。scene = 整段音轨一遍出；hybrid/multitrack = 按秒级时间戳 ffmpeg adelay 落位混音（治 Seed-Audio 音效不卡画面）。视频理解走 gemini native video，**短视频效果最好**（过大自动降级抽帧）。

### video_lipsync
Synchronize lip movements with audio.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| video_path | str | required | Video file. Use `--file video_path=path` |
| audio_path | str | required | Audio file. Use `--file audio_path=path` |
| sync_mode | str | "latentsync" | `latentsync`=高质量(慢), `lipsync`=快速(质量稍低) |

### video_portrait
Video-driven character animation / motion transfer.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| image_path | str | required | Character image (single). Use `--file image_path=path` |
| video_path | str | required | Driving video. Use `--file video_path=path` |
| portrait_mode | str | required | `视频替换角色`=用图片替换视频中的人物, `视频动作驱动图片`=用视频动作驱动静态图片 |

### video_avatar
Talking-character video. Give it **a likeness** + **something to say**; the server picks the model.

Pick ONE likeness (`video_path` > `avatar` > `image_path`) and ONE content (`script` > `audio_path`).
Routing is inferred from which params you send — there is no mode flag:

| Likeness | Content | Routes to |
|----------|---------|-----------|
| `image_path` | `audio_path` | kling ai-avatar v2 pro (~$0.115/s) |
| `image_path` | `script` | TTS → kling ai-avatar |
| `video_path` | `script` | Avatar X custom — clones the speaker's voice from the video (~$0.3/s) |
| `video_path` | `audio_path` | latentsync lip-sync |
| `avatar` | `script` | Avatar X stock avatar (~$0.3/s) |
| `avatar` | `audio_path` | **rejected** — stock avatars have a fixed voice |

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| image_path | str | "" | Character photo. Use `--file image_path=path` |
| audio_path | str | "" | Driving audio (mp3/wav). Use `--file audio_path=path` |
| video_path | str | "" | Reference video, 1-120s, **9:16 or 16:9 only**. Needs ≥10s of speech to clone the voice. Use `--file video_path=path` |
| avatar | str | "" | Stock avatar: Ayesha, Farhan, Giulia, Jasmine, Luke, Maya, Michael, Neha, Tariq, Valerie |
| avatar_ratio | str | "9:16" | Stock avatar framing: `9:16` or `16:9` |
| script | str | "" | Line to speak. **50-1500 chars** on the Avatar X routes (stock avatar / reference video); no minimum on the photo route |
| voice | str | "clone" | `clone` = follow the speaker in `video_path` (video route only). Otherwise a TTS voice: Kore, Puck, Charon, Zephyr, Aoede, Leda, Fenrir |
| prompt | str | "" | Optional performance note — photo route only |

> Cost scales with **output** seconds and output length is driven by script length, so it is not knowable up front: 50 chars ≈ 4s ≈ $1.2, the 180s cap ≈ $54.

### video_reframe
使用 MiniMax H3 Max 智能扩展画幅，保留源视频时间轴与音频，默认输出 768p。输入时长 0.25–300s；本地超长文件自动裁剪，URL 输入由上游校验。源视频须使用方形像素（SAR=1:1）。`long_running`，提交后保存 task_id 并轮询。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| video_path | str | required | Video file. Use `--file video_path=path` |
| target_ratio | str | required | Target: 16:9, 9:16, 1:1, 4:3, 3:4, 21:9, 9:21 |

```bash
# 智能扩展为超宽画幅
python "<skill_path>/scripts/call_grfal.py" --tool video_reframe --params "{\"target_ratio\": \"21:9\"}" --file video_path=input.mp4
```

### video_remove_background
Remove video background → transparent VP9 WebM. Input is trimmed to the first 30s (cost gate). `long_running`.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| video_path | str | required | Video file. Use `--file video_path=path` |
| model | str | "veed" | Matting model — see table below. Aliases accepted: `auto`/`default`→veed, `fast`→veed_fast, `bria_v3`→bria, `ben2`→ben, `chroma_key`/`greenscreen`/`绿幕`→chroma. Unknown values are rejected with the full option list |
| export_platform | str | "none" | `"sbs"` = also export left-RGB/right-Alpha H.264 MP4 for Unity (returns both files). Anything else = no export |
| export_quality | int | 18 | CRF for the SBS export (lower = better) |
| key_color | str | "auto" | **model="chroma" only.** Backdrop color. Keep `auto` (samples the corners of the first frames) unless you know the exact backdrop value — the named presets are *exact* pure colors (`green` = 0,255,0), so on a real backdrop like `#00B140` they only push the background to semi-transparent instead of clearing it (measured: same clip → `auto` 87% fully transparent, `green` 0%). Accepts `auto`, `green`, `blue`, `magenta`, `white`, `black`, `#RRGGBB`, `"r,g,b"` |
| keep_soft | int | 30 | **model="chroma" only.** 0-100 semi-transparency retention. 30 for characters, 80-100 for pure FX (smoke/particles/glow) |

| model | Cost | Pick it when |
|-------|------|--------------|
| `veed` (default) | $0.0225 / 30 frames | Best on cutouts, hair strands, thin twigs (2026-08 bake-off winner) |
| `veed_fast` | $0.012 / 30 frames | Same params, ~half price — batch pre-screening / previews |
| `bria` | $0.0042 / **second** | Cheapest (~$0.13 per 30s). Ties veed on live-action people. ⚠️ Fills medium-size cutout holes solid |
| `pixelcut` | $0.022 / 30 frames | Comparison only — ⚠️ very slow (3s clip took 310s vs bria's 22s) and emits fully transparent frames across hard cuts |
| `birefnet` | GPU-time | BiRefNet-matting weights — the only shot at soft alpha on veils / smoke / glass |
| `ben` | GPU-time | Open-source BEN2, useful cross-check on cartoon / 2D animation |
| `chroma` | **free** (local CPU) | Green/blue-screen source only. Deterministic color key: keeps glow, ground shadow, particles semi-transparent. `export_platform="sbs"` emits SBS directly |

> All three AI vendors (veed/bria/pixelcut) bake the original background into semi-transparent fabric
> (bridal veils, sheer skirts): mean alpha 0.97-0.98. Try `birefnet`, or get alpha from upstream.

```bash
# default model, one-step SBS export for Unity
python call_grfal.py --tool video_remove_background --params "{\"export_platform\": \"sbs\"}" --file video_path=clip.mp4

# cheap model for a talking-head clip (no fine cutouts)
python call_grfal.py --tool video_remove_background --params "{\"model\": \"bria\"}" --file video_path=interview.mp4

# green-screen FX footage, local color key, keep the glow soft
python call_grfal.py --tool video_remove_background --params "{\"model\": \"chroma\", \"key_color\": \"green\", \"keep_soft\": 90}" --file video_path=fx.mp4
```

### video_speed
Change video playback speed.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| video_path | str | required | Video file. Use `--file video_path=path` |
| speed | float | required | Speed multiplier: 0.25 to 4.0 (1.0 = original, >1 faster, <1 slower) |

### video_remove_watermark
Automatically detect and remove watermarks from video. Uses LLM vision to detect watermark positions on the first frame, then calls bria video eraser to remove them.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| video_path | str | required | Video file. Use `--file video_path=path` |

```bash
python call_grfal.py --tool video_remove_watermark --file video_path=watermarked.mp4 --timeout 600
```

### export_sbs_video
Export side-by-side transparent video (for Unity).

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| input_videos | List[str] | required | Videos to export. Use `--file input_videos=path` |
| quality | int | required | Output quality |

### video_inpainting
Erase a moving object from a video by describing it (LLM finds it on the first frame, Bria video eraser removes across all frames).

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| video_path | str | required | Source video. Use `--file video_path=path` |
| mask_prompt | str | required | Description of what to erase, e.g. "the red car in the foreground" |
| enable_pass2 | bool | false | Run a second cleanup pass for stubborn artifacts (slower) |
| num_inference_steps | int | 30 | Sampling steps (10-50) |

```bash
python "<skill_path>/scripts/call_grfal.py" --tool video_inpainting \
  --params "{\"mask_prompt\": \"the floating microphone in the center\"}" --file video_path=interview.mp4 --timeout 900
```

### video_insert
视频插入（海螺 H3-Max，fal `minimax/h3-max/insert-video`）：保留源视频 `0 ~ start_time`，接上一段**新生成的** `duration` 秒镜头，再从源视频 `resume_time` 处接回剩余部分，返回**完整成片**（不是只返回插入片段）。long_running（自动后台，实测 8s 源 + 5s 插入约 2.5 分钟）。仅 fal 一条供给链，无 failover。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| video_path | str | required | 源视频。`--file video_path=path` |
| start_time | float | required | 切入点（秒，1.625-60）：原片保留到这里 |
| resume_time | float | required | 接回点（秒，≤60）：插入片段结束后从原片这里继续。**必须晚于 start_time**（24fps 帧轴上至少 1 帧；相等/早于都拒）。start~resume 之间的原片会被新片段替换。`pure_insert=true` 时不用传 |
| prompt | str | "" | 插入片段内容描述。与 reference_images / reference_videos **至少给一项** |
| reference_images | List[str] | [] | 参考图 ≤9 张（角色/物体/风格），`--file reference_images=path`（可多次） |
| reference_videos | List[str] | [] | 参考视频 ≤3 段，`--file reference_videos=path`（可多次） |
| duration | int | 5 | 插入片段时长 5-13 秒（超出自动钳） |
| resolution | str | "768p" | `480p`（$0.05/s）/ `768p`（$0.06/s）。**只按插入片段秒数计费**，原片部分不计 |
| pure_insert | bool | false | **纯插入（不删原片）**：只传 start_time，接回点自动取 start + 1 帧（上游不允许两点相等），原片仅丢 1 帧 ≈0.04s。成片时长 ≈ 源时长 + duration。新片段结尾会回到切入点画面（模型自己淡入淡出切出再切回），适合插特写/闪回/空镜/旁白镜头；插"改变状态"的动作（如拔剑）会被拉回原状态，这种用普通模式 |
| color_match | bool | true | 插入片段与原片调色匹配 |
| enable_prompt_expansion | bool | true | 模型侧自动扩写提示词 |

> ⚠️ **整条成片按所选档重编码**：原片部分也会被降到该分辨率（实测 1280×720 源 → 832×480@480p）。在意原片清晰度就选 768p。
> 时间点越界（<1.625、>60、超过源视频时长、接回点不晚于切入点）提交前直接报错，不扣费（上游对先后关系是排完队才校验，曾让人白等 7 分钟）。成片时长 = start_time + duration + (源时长 − resume_time)。

```bash
# 在第 3 秒插入 5 秒新动作，从原片第 4 秒接回（成片 = 3 + 5 + 剩余）
python "<skill_path>/scripts/call_grfal.py" --tool video_insert \
  --params "{\"prompt\": \"the hero suddenly draws a glowing sword and swings it at the camera\", \"start_time\": 3, \"resume_time\": 4, \"duration\": 5, \"resolution\": \"768p\"}" \
  --file video_path=clip.mp4 --timeout 900

# 纯插入：第 3 秒切出去插一个 5 秒特写，再从原处接回（原片只丢 1 帧）
python "<skill_path>/scripts/call_grfal.py" --tool video_insert \
  --params "{\"prompt\": \"cut to a close-up of the old clock on the wall, its hands spinning fast\", \"start_time\": 3, \"pure_insert\": true}" \
  --file video_path=clip.mp4 --timeout 900

# 用参考图指定插入的角色
python "<skill_path>/scripts/call_grfal.py" --tool video_insert \
  --params "{\"prompt\": \"a dragon lands in the courtyard\", \"start_time\": 2.5, \"resume_time\": 3}" \
  --file video_path=clip.mp4 --file reference_images=dragon.png --timeout 900
```

### video_recast
视频换人（海螺 H3-Max，fal `minimax/h3-max/recast`）：把视频里的人换成参考图里的角色，**保留原动作、运镜、剪辑点和原音轨**，返回同时长成片。默认按画面中**从左到右**的顺序，把参考图依次对应到主要人物，每个人在其出现的所有镜头里都被替换。long_running（自动后台，实测 6.5s 约 2 分钟、10s 约 3 分钟）。仅 fal 一条供给链，无 failover。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| video_path | str | required | 源视频，**5-30 秒**，单个镜头不超过 15 秒。`--file video_path=path` |
| reference_images | List[str] | required | 新角色图 1-4 张，一张图对应一个人。`--file reference_images=path`（可多次，顺序=左→右） |
| prompt | str | "" | 可选（≤2000 字符）：指定谁换成谁（如 "The man in the red shirt becomes the person in image 1"），或还要保留/改变什么 |
| resolution | str | "768P" | `768P`（$0.30/s）/ `1080P`（$0.45/s），按源视频秒数计费，参考图不另收费 |
| enhance_realism | bool | false | 真人素材可开：皮肤质感更自然、新人物与场景融合更好 |

> ⚠️ 已知局限（2026-10-27 动漫实测，4 次实跑）：
> - 约 1.5 秒内的**推近近景镜头**前段会出现灰色糊脸残影（稳定复现），这类镜头建议避开或单独处理
> - 全屏特效转场（速度线等）可能被改成角色续演，特效丢失
> - **音轨原样保留**，新角色仍是原配音——换声音接 `video_redub` / `text_to_speech`
> - prompt 能改光照（如夜景），但**换场景/换画风只部分生效**且跨镜头不一致；换背景要先自己合成新底的源视频再换人
> - 服装会沿用原片版型，偶有原角色残留（辫子等）

```bash
# 两人打斗：图 1 换左边的人、图 2 换右边的人
python "<skill_path>/scripts/call_grfal.py" --tool video_recast \
  --file video_path=fight.mp4 --file reference_images=hero.png --file reference_images=heroine.png --timeout 900

# 用 prompt 明确对应关系，1080P
python "<skill_path>/scripts/call_grfal.py" --tool video_recast \
  --params "{\"prompt\": \"The man in the red shirt becomes the person in image 1; the girl in the yellow top becomes the person in image 2.\", \"resolution\": \"1080P\"}"   --file video_path=scene.mp4 --file reference_images=a.png --file reference_images=b.png --timeout 900
```

### video_layer
给视频套**确定性**图层/特效（本机 ffmpeg + HyperFrames 渲染，非 AI 生成）。买量成片收尾常用：套电影质感 / 烧字幕 / 加玩法 HUD / 拼片尾 CTA / 两段转场。long_running（自动后台）。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| layer_type | str | "polish" | `hud`(玩法 HUD 叠层) / `captions`(字幕烧入) / `polish`(电影质感颗粒+暗角) / `endcard`(片尾 CTA 卡，**无需输入视频**) / `transition`(两段视频转场) |
| video_path | str | "" | 主视频。Use `--file video_path=path`。除 `endcard` 外都必填 |
| video_b_path | str | "" | 第二段视频，仅 `transition` 需要。Use `--file video_b_path=path` |
| title | str | "" | endcard 标题 |
| cta_text | str | "DOWNLOAD NOW" | endcard 行动号召文案 |
| app_name | str | "" | endcard 应用名 |
| rating | int | 5 | endcard 星级 |
| hint | str | "TAP TO PLAY" | hud 提示文字 |
| arrow | str | "up" | hud 箭头方向：up/down/left/right/none |
| score | int | 9240 | hud 显示分数 |
| caption_text | str | "" | captions 字幕文本 |
| caption_style | str | "caption-highlight" | `caption-highlight` / `caption-neon-glow` |
| auto_transcribe | bool | false | captions 自动转写（无 caption_text 时由音轨生成字幕） |
| grain | float | 0.5 | polish 颗粒强度 |
| vignette | float | 0.6 | polish 暗角强度 |
| transition | str | "fade" | transition 类型：fade/whip/... |
| transition_duration | float | 0.5 | transition 时长（秒） |
| accent | str | "#ff8a3b" | 主题色（hud/endcard/captions/transition 强调色） |

> `hud` / `endcard` 走 HyperFrames（需 Node 22 + 系统 Chrome）；`polish` / `captions` / `transition` 仅需 ffmpeg。

```bash
# 套电影质感（颗粒 + 暗角）
python "<skill_path>/scripts/call_grfal.py" --tool video_layer --params "{\"layer_type\": \"polish\", \"grain\": 0.5, \"vignette\": 0.6}" --file video_path=raw.mp4 --timeout 600

# 片尾 CTA 卡（无需输入视频）
python "<skill_path>/scripts/call_grfal.py" --tool video_layer --params "{\"layer_type\": \"endcard\", \"title\": \"HAMSTER MART\", \"cta_text\": \"DOWNLOAD NOW\", \"rating\": 5}" --timeout 600

# 两段视频转场
python "<skill_path>/scripts/call_grfal.py" --tool video_layer --params "{\"layer_type\": \"transition\", \"transition\": \"whip\", \"transition_duration\": 0.6}" --file video_path=a.mp4 --file video_b_path=b.mp4 --timeout 600
```

---

## Utility & Special

### virtual_tryon
Virtual clothes try-on.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| model_image | str | required | Model/person image. Use `--file model_image=path` |
| garment_image | str | required | Garment image. Use `--file garment_image=path` |
| prompt | str | optional | Natural-language styling instruction (how the garment is worn). Defaults to a neutral front-facing studio shot; override for specific looks (e.g. "shirt tucked in", "jacket worn open") |

### describe_media
Describe image or video content using AI. Returns a text description.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| media_path | str | required | Image or video. Use `--file media_path=path` |
| media_type | str | "auto" | Force type: auto, image, video |

### seedance_prompt_reverse
Reverse-engineer a Seedance 2.0 multi-shot timestamp prompt from an existing video. Uses two analysis passes (motion + per-shot detail) and merges them programmatically.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| video_path | str | required | Source video. Use `--file video_path=path` |

Returns a string formatted as Seedance 2.0 expects: `[0-2s] ... [2-5s] ... [5-8s] ...`. Feed it back into `generate_video` with `model="seadance"`.

### synthesize_card
Card compositing (content + frame overlay). Uses @batch_image_process decorator.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| content_image_path | str | required | Content image. Use `--file content_image_path=path` (or image_paths for batch) |
| frame_image_path | str | required | Frame image (with transparent holes). Use `--file frame_image_path=path` |

### generate_trading_card
**个性化全息收集卡**（复刻并泛化 fal `workflow-3d-card`）：把一张主体照做成全息收集卡（卡面图 + 透明版 PNG）。long_running。三步链：LLM(`card_prompt` 多模态)看主体照+可选参考图按主题随机捏数据写出图 prompt → gemini edit 出全息卡面（45° 倾斜/彩虹箔，2:3 竖版）→ remove_background 出透明卡片。主题由 `config/card_themes.json` 驱动。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| photo_path | str | required | 主体照片（保留长相）。`--file photo_path=path` |
| card_theme | str | football | football(足球) / anime_gacha(游戏角色) / monster(怪兽) / idol(小卡) / esports(电竞) |
| title_text | str | "" | 名字/标题（留空让模型自拟） |
| subtitle_text | str | "" | 副标题（语义随主题：国家/阵营/系别/组合/战队；留空自拟） |
| reference_image | str | "" | 可选服装/球衣/风格参考图，提供则严格匹配。`--file reference_image=path` |

```bash
python call_grfal.py --tool generate_trading_card --file photo_path=face.jpg --params "{\"card_theme\": \"football\", \"title_text\": \"Bobby\", \"subtitle_text\": \"France\"}" --timeout 600
```

### correct_yellow_tint
Fix yellow color cast in images.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| image_paths | List[str] | required | Images. Use `--file image_paths=path` |
| strength | int | required | Correction strength |
| red_adj | int | required | Red channel adjustment |
| green_adj | int | required | Green channel adjustment |
| blue_adj | int | required | Blue channel adjustment |
| saturation_adj | int | required | Saturation adjustment |

### vector_generation
Generate vector graphics (SVG). Style is described in the prompt (no style enum). $0.30 per image.
**两条路自动切换**：不给 `style_images` → Recraft V4.1 Pro text-to-vector；给了 → Recraft V4 Styles Pro text-to-vector，用参考图锚定画风（`style_match=precise`），适合一整套图标/贴纸保持同一风格。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| prompt | str | required | Description including style (e.g. "line art", "bold flat color", "halftone", "engraving") |
| size | str | "square_hd" | Output size: square_hd / square / portrait_4_3 / portrait_16_9 / landscape_4_3 / landscape_16_9 |
| style_images | List[str] | None | 可选风格参考图 1-10 张（超出自动截断）。Use `--file style_images=path`。**只锚画风、不会被改写成内容**；给了就切 V4 Styles Pro 端点 |

### screenshot_localization
Multi-language screenshot localization. Uses GPT Image 2.5 Flare, outputs at platform-native dimensions.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| image_paths | List[str] | required | Screenshots. Use `--file image_paths=path` |
| languages | List[str] | required | Language codes: ru-RU, en-US, fr-FR, de-DE, id, it-IT, pt-PT, es-ES, ja-JP, ko-KR, zh-TW, ar-SA, tr-TR, vi-VN, th-TH, pt-BR, es-MX, ms-MY, hi-IN, zh-HK, fil-PH |
| platform | str | required | Platform: android, ios, ipad |
| extra_prompt | str | "" | Additional localization instructions |

### pdf_enhancement
PDF text clarity enhancement (via Gemini).

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| pdf_file | str | required | PDF file. Use `--file pdf_file=path` |
| custom_prompt | str | None | Custom enhancement prompt |
| max_concurrency | int | 4 | Max parallel processing |

### pdf_compression
Compress PDF file size.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| pdf_file | str | required | PDF file. Use `--file pdf_file=path` |
| image_quality | int | 75 | Image quality (1-100) |
| compress_images | bool | true | Whether to compress images |
| max_image_size | int | None | Max image dimension in pixels |
| remove_metadata | bool | true | Remove metadata |

---

## 3D & Training

### asset_search
搜索内部 3D 素材库（**CC0 免费可商用**：Kenney 风格化低模套件——同套件同调色板同比例，适合拼场景；Poly Haven 写实 PBR）。
> **先搜后生成**：箱子/木桶/树/栅栏/家具/建筑件这类通用道具先搜，找不到再 `generate_3d`。秒回，不走长任务。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| query | str | "" | 中英文均可（`木桶` / `barrel` / `fence gate`），多词 AND；中文靠预生成关键词，搜不到就换英文 |
| source | str | "all" | `kenney`（低模套件）/ `polyhaven`（写实）/ `all` |
| style | str | "all" | `lowpoly` / `realistic` / `all` |
| pack | str | "" | 限定套件 slug（取自结果 `pack` 字段，如 `fantasy-town-kit`） |
| limit / offset | int | 20 / 0 | 分页（limit ≤ 200） |

返回 `{items:[{id,label,source,pack,pack_name,style,license,tris,rigged,thumbnail,preview_glb}], total, has_more}`；query 和 pack 都空时附 `packs` 套件清单。

### asset_fetch
按 `asset_search` 的 id 取素材，交付 Unity 可直接导入的文件并存进资源库。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| asset_id | str | required | 结果里的 `id` 原样传；**整套 kit** 用 `pack:<source>/<pack>`（如 `pack:kenney/pirate-kit`） |
| resolution | str | "1k" | 贴图档 `1k`/`2k`/`4k`，**仅 polyhaven** 生效（缺档自动退到最近档） |

输出 `[<name>.glb（贴图已内嵌的预览）, <name>.fbx, <name>_unity.zip（FBX + Textures/ + 角色的 Animations/ + README + LICENSE）]`；整套 kit 只返回 `[<pack>_unity.zip]`。Kenney 秒级（库内本地文件）；Poly Haven 首次按需下载，1k 约 8s。

```bash
python call_grfal.py --tool asset_search --params "{\"query\": \"木桶\"}"
python call_grfal.py --tool asset_fetch --params "{\"asset_id\": \"kenney/pirate-kit/barrel\"}"
python call_grfal.py --tool asset_fetch --params "{\"asset_id\": \"pack:kenney/fantasy-town-kit\"}"
```

### generate_3d
3D model generation from image.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| image_paths | List[str] | [] | Reference images (for image-to-3D). Use `--file image_paths=path` |
| model | str | required | Model: hunyuan, rodin_gen25, meshy, tripo_v31, tripo_p2, hitem3d, trellis, pixal3d |
| face_limit | int | varies | Max face count for mesh |
| image_views | List[str] | None | 与 `image_paths` 一一对应的视角标签（`front`/`back`/`left`/`right`）。仅对配置了 view_slots 的多视角模型生效（hunyuan / tripo_v31 / tripo_p2 / meshy / hitem3d）；不传则按上传顺序回退到旧的位置映射。**长度必须等于 image_paths，且不能重复**。单图 + image_views 时视角标签忽略 |
| quad | bool | false | 四边面拓扑直出，**仅 `tripo_p2`**（其他模型设为 true 直接报错）。开启时 Tripo 原生出 FBX，服务端本地 Blender 补一份同名 GLB 预览（tripo / fal 两条供给都补）。face_limit 钳到 48-25000（四边面上限是三角面的一半）。默认关=三角面 GLB |
| texture_version | str | "" | 贴图模型版本，**仅 Tripo 系**（`tripo_v31` / `tripo_p2`，其他模型传了报错）：`v3.5-20260815`（2026-09 新版，贴图阶段约快 3 倍、同价；但默认会洗掉源图明暗——风格化 2D 原画里画师画的明暗会丢）/ `v3.0-20250812`（保留更多源图明暗）/ `v2.5-20250123`。不传 = 沿用历史行为（v3.0）。tripo_v31 传值会锁定 tripo 官方后端（fal 那条不支持） |
| smart_low_poly | bool | false | **Tripo 3.1 (`tripo_v31`) 专属**低多边形优化（game-ready）。tripo 原生优先，失败时 fal 先生成基础网格再重拓扑兜底，目标面数只用于重拓扑阶段。face_limit 自动钳到 1000-20000，default 10000。同时启用 `rig` / `generate_parts` 或指定 `texture_version` 时仍限 tripo。fal 低模兜底返回 GLB；其他模型设为 true 直接报错 |
| geometry_resolution | str | "" | 几何精度档，**仅 `meshy`**（Meshy V7.1）。`standard` / `2k` / `4k`——**`4k` 只有单图端点有**（v7.1 新增，多图 enum 里没这档，传了直接报错；`2k` 单图多图都行）。不传=不下发，走端点默认 standard。**v7.1 已取消 v7 的 ultra 加价，高档不多收钱** |
| ultra_mode | bool | false | 超精细几何，仅 `meshy` / `hitem3d` 支持（其他模型设为 true 直接报错）：**meshy** = 已弃用的别名，等价 `geometry_resolution="2k"`（上游 v7.1 自己标的 Deprecated），仍仅单图，两者同传时 geometry_resolution 胜——**新代码直接用 geometry_resolution**；**hitem3d** = 切 Hi3D 的 2048master 精度档，单图/多视角都支持，但 $2.10→$9.10/次，慎开 |
| pose_mode | str | "" | 生成姿势，仅 `meshy` 生效（其他模型传非空值报错）。`a-pose`（不传时的 workflow 默认，角色资产/下游绑骨的行业标准）/ `t-pose` / `none`（不约束姿势，道具、载具、建筑用它，免被硬掰成人形站姿） |
| rig | bool | false | 直出绑骨（Tripo / Meshy 支持） |
| animation | str | "" | 预设动画（仅 Tripo / Meshy；Tripo: preset:walk/run/... 16 项（含非人形 preset:quadruped:walk / hexapod:walk / serpentine:march 等，自动按拓扑绑骨），或 `mixamo:<id>` 走服务器 Mixamo 动画包（Blender 烘焙直出，清单 `GET /api/animation-pack`）；Meshy: preset:idle/free:walking/meshy:N (0-587)） |
| rig_spec | str | "mixamo" | 骨架规范，仅 Tripo 模型生效：`mixamo`（默认，Mixamo 标准命名，引擎/Mixamo 动作库通用，Unity Humanoid 映射准确）或 `tripo`。**Tripo 预设动画强制 tripo 骨架**：带 `animation: preset:*` 时默认值自动切为 tripo，显式传 mixamo + Tripo 预设动画会报错 |

**Model details:**

| Model | Output | Face Limit | Notes |
|-------|--------|------------|-------|
| hunyuan | FBX | 10k-1500k | 支持多视角(最多4张图，view_slots: front/back/left/right)，推荐 |
| rodin_gen25 | GLB/FBX/OBJ/STL/USDZ | tier 映射 | Hyper3D 官方 Rodin Gen-2.5（取代旧 FAL Rodin v2），1-5 图或纯文本，face_limit→tier 档位（≤5k=Extreme-Low, ..., >500k=Extreme-High+HighPack 4K 贴图） |
| meshy | FBX | 100-300k | **Meshy V7.1**（`fal-ai/meshy/v7.1/{image,multi-image}-to-3d`，2026-09-22 从 v7 升）。支持多视角(最多4张，view_slots: front/back/left/right)；`geometry_resolution` 选几何精度 standard/2k/**4k（仅单图）**。含贴图 $1.20/次，绑骨 +$0.20、动画 +$0.12；v7.1 **取消了 ultra 加价** |
| tripo_v31 | FBX / GLB（fal 低模兜底） | 48-2000k | Tripo 3.1，雕塑级精度，支持多视角(4张，view_slots: front/back/left/right)；可选 `smart_low_poly=true` 走低多边形优化（tripo 原生优先，fal 生成后重拓扑兜底，面数 1000-20000） |
| tripo_p2 | GLB（quad 时 FBX+GLB 预览） | 48-50000（quad 48-25000） | Tripo P2（`P2-20260801` preview），P 系列（**低面首选，前端默认**）：贴图更锐、网格更贴输入，支持多视角(4张，view_slots: front/back/left/right)；唯一支持 `quad` 的 Tripo 档。两条供给：tripo 官方为主 + fal `tripo3d/p2/image-to-3d` 兜底 failover（2026-09-22 加；fal 只有单图端点，多视角仍走 tripo）。两条路都交付「GLB 预览 + FBX 下载」：fal 端点一次只返 1 个文件，缺的那个由服务端本地 Blender 补。上一代 tripo_p1 已于同日下线 |
| hitem3d | GLB | 100k-5000k | Hi3D V3.0（Hitem3D）。单图与多视角是**两个端点**，服务端按图片数自动选；多视角最多 4 张（view_slots: front/back/left/right）。贴图 + PBR 直出。`face_limit=0` 时不下发面数、端点自适应。**贵**：$2.10/次（2048quality），`ultra_mode=true` 切 2048master → $9.10/次 |
| trellis | FBX | 100k-2000k | 单图生成 |
| pixal3d | GLB | 100k-2000k | 单图生成，texture_size 2k 默认（可配 1k/2k/4k），decimation_target=200k 默认 |

```bash
# Tripo 3.1 (高精度FBX)
python call_grfal.py --tool generate_3d --params "{\"model\": \"tripo_v31\", \"face_limit\": 100000}" --file image_paths=input.png

# Tripo P2 (低多边形GLB，默认首选)
python call_grfal.py --tool generate_3d --params "{\"model\": \"tripo_p2\", \"face_limit\": 5000}" --file image_paths=input.png

# Tripo P2 四边面低模（直出 FBX + GLB 预览，面数 ≤25k）
python call_grfal.py --tool generate_3d --params "{\"model\": \"tripo_p2\", \"quad\": true, \"face_limit\": 8000}" --file image_paths=input.png

# Tripo 3.1 多视角，按视角名指定（避免上传顺序错乱）
python call_grfal.py --tool generate_3d --params "{\"model\": \"tripo_v31\", \"image_views\": [\"front\", \"back\", \"left\"]}" --file image_paths=front.png --file image_paths=back.png --file image_paths=left.png

# Tripo 3.1 smart_low_poly（game-ready 低面数，tripo 优先，fal 两步兜底）
python call_grfal.py --tool generate_3d --params "{\"model\": \"tripo_v31\", \"smart_low_poly\": true, \"face_limit\": 10000}" --file image_paths=character.png

# Tripo 3.1 直出绑骨（默认 Mixamo 标准骨架，Unity Humanoid / Mixamo 动作库直接通用）
python call_grfal.py --tool generate_3d --params "{\"model\": \"tripo_v31\", \"rig\": true}" --file image_paths=character.png

# Tripo 3.1 直出绑骨 + 走路动画（预设动画走 Tripo 自家骨架，不能配 mixamo）
python call_grfal.py --tool generate_3d --params "{\"model\": \"tripo_v31\", \"rig\": true, \"animation\": \"preset:walk\"}" --file image_paths=character.png

# Tripo 3.1 直出绑骨 + Mixamo 动画包动作（mixamo 骨架 + 服务器 Blender 烘焙；id 见 GET /api/animation-pack）
python call_grfal.py --tool generate_3d --params "{\"model\": \"tripo_v31\", \"rig\": true, \"animation\": \"mixamo:sword_slash\"}" --file image_paths=character.png
```

```bash
# Hi3D V3.0 多视角（单图/多视角自动选端点；face_limit 留空=端点自适应）
python call_grfal.py --tool generate_3d --params "{\"model\": \"hitem3d\", \"image_views\": [\"front\", \"back\"]}" --file image_paths=front.png --file image_paths=back.png
```

**动作 id 怎么查（两套库分开）：**
- **Meshy 576 个固定动作**（`model=meshy`，传 `animation: meshy:N`）：离线索引 `references/meshy_animation_index.md`（id/name/category，5 分类），`grep -i attack` 拿 id。云端固定库，不随服务器变。
- **Mixamo 动画包**（Tripo 模型，传 `animation: mixamo:<id>`）：随美术往服务器 `assets/animations/mixamo/` 补货而变，运行时查、别写死：`python call_grfal.py --list-animations`（= `GET /api/animation-pack`）。

### reduce_face
Reduce 3D model face/polygon count (uses Tencent Hunyuan 3D).

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| model_file | str | required | 3D model file (GLB/OBJ). Use `--file model_file=path` |

### remesh_3d_model
Retopologise a high-poly model into a clean low-poly mesh (Tripo `highpoly_to_lowpoly`).
和 `reduce_face` 的分工：reduce_face 参数写死、一键出低模；这条**面数与拓扑可调**，适合卡死面预算的游戏 LOD / 引擎导入。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| model_file | str | required | 3D model file (GLB/OBJ/FBX/STL, ≤150MB). Use `--file model_file=path` |
| quad | bool | true | 四边面拓扑（DCC/引擎友好）。⚠️ 开启时 Tripo **强制 FBX 输出**，服务端会本地转一份同名 GLB 供预览并排在结果首位；关闭则出三角面 |
| face_limit | int | 0 | 目标面数。`0` = 模型自适应；有值时钳进 500-20000（**quad 时上限 10000**） |
| bake | bool | true | 把原模型贴图烘焙到重拓扑后的网格上 |

Long-running (minute-scale). Returns `[glb, fbx]`（quad 时首位是本地补的 GLB 预览）或 `[glb]`。

```bash
# 四边面重拓扑（默认）——出 FBX + GLB 预览
python call_grfal.py --tool remesh_3d_model --file model_file=highpoly.glb

# 卡死 5000 面的三角低模（游戏 LOD）
python call_grfal.py --tool remesh_3d_model --file model_file=highpoly.glb --params "{\"quad\": false, \"face_limit\": 5000}"
```

### segment_3d_model
Split one 3D model into multiple part files (character / asset segmentation).

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| model_file | str | required | 3D model file. Use `--file model_file=path` |
| model_type | str | "rodin" | `rodin` (Rodin BANG!，全格式 obj/glb/stl/fbx/usd*，并行出 GLB+FBX，每次 1.0 credit) 或 `hunyuan` (混元 Part Splitter，**仅 FBX**，免订阅，face ≤30k；传非 FBX 会自动 fallback 到 rodin) |
| strength | int | 5 | 切分强度 2-12（仅 `rodin` 生效），值越大子件越多 |

Long-running (minute-scale). Returns a list of part model URLs.

```bash
# Rodin BANG! — 角色拆部件（GLB 预览 + FBX 下载 一起出）
python call_grfal.py --tool segment_3d_model --file model_file=character.glb --params "{\"model_type\": \"rodin\", \"strength\": 6}"

# 混元 Part Splitter — 免订阅，仅 FBX
python call_grfal.py --tool segment_3d_model --file model_file=character.fbx --params "{\"model_type\": \"hunyuan\"}"
```

### rig_model
给**已有/上传的** 3D 网格自动绑骨（+可选动画）。通用默认 Tripo；新做动物/特殊骨架优先试 Hyper3D，Meshy 补充标准人形动作。已有项目骨架优先复用，选型先读 [绑骨与动画提醒](rigging-and-animation.md)。
> 和 `generate_3d` 的内嵌 `rig` 区别：generate_3d 绑「刚生成」的模型；`rig_model` 绑「你上传」的已有模型（从别处导出的、或 GRFal 早先产出的）。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| model_file | str | required | 已有 3D 模型文件/URL。Use `--file model_file=path`。**Meshy 接口只吃 GLB**，传 FBX/OBJ/STL/GLTF 会自动用服务器 Blender 转 GLB（材质保留）；Tripo 原生收 glb/obj/fbx/stl。>30 万面先 `reduce_face` |
| model | str | "tripo" | `tripo`（通用默认，普通人形优先配 Mixamo）/ `hyper3d`（动物、模板/自定义骨架、多动作）/ `meshy`（标准人形与预设动作补充）；此顺序不是视觉效果排名 |
| rig_kind | str | "auto" | **仅 model=tripo**。骨架类型：`auto`（自动识别）/ `biped` / `quadruped` / `hexapod` / `octopod` / `avian` / `serpentine` / `aquatic` / `others` |
| animation | str | "" | namespace 随 model 而定。**meshy**：空/`free:walking`/`free:running`/`meshy:N`（真实 ID 不连续，离线索引仅作候选）。**tripo**：空/`preset:*`（含对应非人形动作）/`mixamo:<id>`（人形，清单 `--list-animations`）。**hyper3d**：空或 `hyper3d:<id>`，多动作使用 animation_presets |
| height_meters | float | 1.7 | **仅 model=meshy**。角色身高近似（米），影响绑骨缩放 |
| animation_presets | list[str] | [] | **仅 hyper3d**，最多 10 个不同的真实动作 ID，先查 `list_hyper3d_animations`；与 animation_urls 互斥 |
| animation_urls | list[str] | [] | **仅 hyper3d**，最多 10 个匹配骨架的单 Take FBX，每个 ≤25 MiB；支持 `--file animation_urls=path` |
| bone_template | str | "auto" | **仅 hyper3d**，auto/human/quadruped/bird/dragon/kaiju/custom |
| skinning_method | str | "shell" | **仅 hyper3d**，shell 通用平滑蒙皮 / core 人形关节对照 |
| geometry_file_format | str | "fbx" | **仅 hyper3d**，fbx/glb/usdz |
| in_place | bool | false | **仅 hyper3d**，循环预设原地播放；外部 FBX 不支持 |
| image_url | str | null | **仅 hyper3d**，可选 JPG/PNG/WebP 参考图辅助选模板或描述建骨 |
| skeleton_description / hierarchy | str / list[object] | null | **仅 hyper3d custom**，描述或 1–256 节点骨架二选一，详细约束查 live schema |

Long-running（分钟级）。Tripo/Meshy 输出绑骨 GLB/FBX；Hyper3D 完整模型按 geometry_file_format 输出，FBX 档本地补 GLB 预览。基础走跑随 Meshy 绑骨提供。
> 限制：Meshy 仅人形双足；Tripo 非人形需拓扑清晰（prerigcheck 不过会报错），内部选择非人形绑骨版本。Hyper3D 输入需自包含，+Y 向上、+Z 朝前；模型专属参数不能混传。

```bash
# Tripo 通用：仅绑骨（默认；不表示保留上传模型原有骨架）
python call_grfal.py --tool rig_model --file model_file=character.glb

# Meshy 人形：绑骨 + 免费走路动画
python call_grfal.py --tool rig_model --file model_file=character.glb --params "{\"model\": \"meshy\", \"animation\": \"free:walking\"}"

# Meshy 人形：绑骨 + 付费预设动画（id 见 references/meshy_animation_index.md，grep -i attack）
python call_grfal.py --tool rig_model --file model_file=character.glb --params "{\"model\": \"meshy\", \"animation\": \"meshy:36\"}"

# Tripo 四足：绑骨 + 四足行走（动物也可优先试 Hyper3D；动作命名空间不可混用）
python call_grfal.py --tool rig_model --file model_file=dog.glb --params "{\"model\": \"tripo\", \"rig_kind\": \"quadruped\", \"animation\": \"preset:quadruped:walk\"}"

# Tripo 自动识别骨架 + 仅绑骨（不套动画）
python call_grfal.py --tool rig_model --file model_file=creature.glb --params "{\"model\": \"tripo\"}"
```

### train_model
LoRA model training.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| zip_file | str | required | Training data ZIP. Use `--file zip_file=path` |
| mode | str | required | Training mode |
| trigger_word | str | "" | LoRA trigger word |

### query_training_status
Poll FAL training task status.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| model_name | str | required | FAL model id, e.g. `fal-ai/flux-pro-trainer` or `fal-ai/flux-lora-fast-training` |
| request_id | str | required | The request_id returned by `train_model` |

### generate_motion
Text-to-3D-motion (humanoid animation clip).

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| prompt | str | required | Action description, e.g. "a person walks forward and waves" |
| duration | float | 5.0 | Clip length in seconds |
| guidance_scale | float | 5.0 | Prompt adherence |
| seed | int | 0 | Random seed (0 = random) |

### generate_pbr_material
Generate or extract PBR material maps (albedo / normal / roughness / metallic / height). Three modes via `image_role`:
- `提取材质` (default with image): photo → tileable PBR
- `生成PBR通道` (with texture image): existing color texture → PBR channels
- (no image, prompt-only): text → tileable PBR

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| multimodal | dict | required | `{"text": "<material description>", "files": [<optional_image>]}` |
| image_role | str | "提取材质" | "提取材质" or "生成PBR通道" |
| tiling_mode | str | "both" | "both" / "horizontal" / "vertical" / "none" |
| upscale_factor | int | 0 | 0=no upscale, 2/4 = post upscale |

---

## Creative Workflows

### creative_workflow
End-to-end creative pipeline (character design, PPT, game sprite sheet, etc.).

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| user_input | str | required | Creative brief/instructions |
| tool_id | str | "ppt_generation" | Workflow: **sprite_sheet**, p2_fighter_design, x2_hero_design, p2_festival_design, p2_carrier_design, p2_mech_design, p2_mech_skin_design, ppt_generation |
| reference_files | List[str] | [] | Reference files. Use `--file reference_files=path` |

**sprite_sheet** — AI 生成游戏角色多动作精灵图（sheet-first 流水线）：
- 模型一次性出整张 N×M 网格 sheet（gpt / GPT-Image-2.5 原生透明底直出，无色键；不支持透明的模型退回洋红 #FF00FF 色键）→ 切帧 → baseline 对齐 → 拼合干净 sheet + 单帧透明 PNG
- 同一角色所有动作一次出图，避免逐帧漂移（待机/行走/攻击/死亡等）
- 可上传参考图作为角色外观基础（使用 `--file reference_files=path`）

```bash
# 游戏角色精灵图（纯文字描述）
python call_grfal.py --tool creative_workflow \
  --params "{\"tool_id\": \"sprite_sheet\", \"user_input\": \"一个中世纪骑士，需要待机、行走、攻击、死亡四个动作\"}" \
  --timeout 600

# 带参考图（以自有角色图为基础）
python call_grfal.py --tool creative_workflow \
  --params "{\"tool_id\": \"sprite_sheet\", \"user_input\": \"这个角色，生成待机、行走、攻击三个动作\"}" \
  --file reference_files=my_character.png \
  --timeout 600

# 其他 creative_workflow 示例
python call_grfal.py --tool creative_workflow --params "{\"user_input\": \"design a sci-fi mech\", \"tool_id\": \"p2_mech_design\"}" --timeout 600
```

> **四种精灵图入口的取舍：**
> - `creative_workflow` + `tool_id=sprite_sheet`：sheet-first，模型一次出整张 N×M 网格 → 切帧。多动作可一次出，最快最省。
> - `character_sprite_pipeline`：角色描述/图 → 立绘 → **动作视频** → 切帧。单动作一次跑（含图生视频，慢，分钟级），动作更自然。
> - `character_sprite_set`：**一套动作 → 一张 atlas**。每个动作各出一段视频，合并成单张图集 + 多 frameTag manifest，直接接引擎状态机。**耗时按小时算**：prod 实测 3 动作 48min（单段 H3 后端仅 4.3min，差额全在排队+编排），8 动作预留 1-2h。
> - `video_to_sprite_sheet`：**已有动作视频**，纯切帧 + 出 manifest。最底层积木。
>
> **两个横切参数**（后三个入口共用）：
> - `key_color`：留空 = 神经抠图 rembg；填幕布色 = 确定性色键，**立绘和视频都会被要求画在这块幕布上**。
>   推荐 `magenta`——角色几乎不会用纯洋红，比绿幕更不容易误伤皮肤/植被，边缘更干净且零 API 成本。
> - `frame_select`：`uniform` 按时间等分（循环动画走/跑/待机靠它保持相位均匀）；`extremes` 挑姿态极值帧
>   （拳伸到最远、腿抬到最高，一次性动作更有力，且避开运动模糊最重的过渡帧）；`auto` 按动作文本判断。
>   极值选帧帧距不均，manifest 会逐帧写真实时长（`meta.variableDuration=true`）。

### character_sprite_pipeline
角色精灵图工作室全流程：角色描述/图 → 立绘（按动作归一化到目标视角）→ 图生视频 → 切帧成精灵图。**单动作一次跑**（图生视频很慢，实测均值 ~487s、最长 38min，long_running 自动后台）；多动作 = 多次调用，sheet 可后续合并。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| character_prompt | str | "" | 角色文字描述（无 character_image 时必填） |
| character_image | str | None | 已有角色图（本地路径 / URL）；给了就跳过生图，走视图归一化。Use `--file character_image=path` |
| action | str | "idle breathing..." | 动作描述，如 "walk cycle, looping" / "attack" / "idle breathing" |
| view | str | "auto" | 目标视角：`auto`(按动作推：走/攻→侧视，待机→正面) / `side` / `front` / `three_quarter` / `back` |
| video_model | str | "seadance25" | 图生视频后端：seadance25(默认) / hailuo(MiniMax-H3，配 duration=5 是短动作常用组合) / seadance / kling / grok / vidu / wan / runway。**无 resolution 入参**——动作视频走服务端编排默认档 **720p**（Seedance） |
| image_model | str | "gpt" | 生立绘 / 视图归一化的图像模型 |
| frame_count | int | 8 | 精灵图帧数（均匀采样） |
| columns | int | 0 | 网格列数；0 → 自动 ceil(sqrt(n)) |
| fps | int | 0 | manifest 帧率；0 → 由 帧数/时长 推导，兜底 12 |
| baseline | str | "center" | 帧对齐：`center` / `bottom`(脚底基线，行走动画推荐) |
| remove_bg | bool | true | 是否逐帧抠底 |
| key_color | str | "" | 幕布色。留空 = 神经抠图；填了走确定性色键：立绘由 gpt 2.5 透明直出后本地贴上幕布（幕布必平），视频在幕布上演。`magenta`(推荐) / `green` / `#RRGGBB` / `r,g,b` / `auto` |
| frame_select | str | "auto" | 选帧策略：`auto`(按动作类型判断) / `uniform`(循环动画保相位) / `extremes`(挑姿态极值) |
| max_cell | int | 512 | 单帧 cell 的像素上限（0=不限），防止源分辨率把 sheet 带飞 |
| duration | str | "" | 动作视频时长（秒）。留空走该模型 workflow 默认档；各模型可选值不同（hailuo 支持 5-15s） |
| padding | int | 8 | 拼合时各 cell 间距 |

返回 `{sheet, preview, frames[], manifest, character_image, video, view, fps, select, status}`（路径自动转 /api/output/ URL）。

```bash
# 纯文字：骑士走路循环
python call_grfal.py --tool character_sprite_pipeline \
  --params "{\"character_prompt\": \"中世纪骑士，钢甲蓝披风，全身正面\", \"action\": \"walk cycle, side view, looping\", \"frame_count\": 8, \"baseline\": \"bottom\"}" \
  --timeout 1800

# 已有角色图：攻击动作
python call_grfal.py --tool character_sprite_pipeline \
  --params "{\"action\": \"swings sword in a wide arc, attack animation\", \"frame_count\": 10, \"video_model\": \"seadance\"}" \
  --file character_image=hero.png --timeout 1800
```

### character_sprite_set
**一套动作 → 一张 sprite atlas**：立绘 → 每个动作各一段视频 → 抠底切帧 → 合并成单张图集 + 多 frameTag manifest。
做"能接状态机的角色"用这个：`play("punch")` 在引擎里直接可用。long_running，**耗时按小时算**——prod 实测 3 动作 48min，8 动作预留 1-2h。

三个让它真能进引擎的细节：**一张立绘喂所有动作**（角色不会一个动作一个样，还省 N-1 次生图）；
**跨动作统一 cell + baseline**（各动作单独归一化会让跳跃变小、待机变大，切动作时角色忽大忽小）；
**逐动作选帧策略**（循环类保均匀相位，一次性动作挑极值，不是一刀切）。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| character_prompt | str | "" | 角色文字描述（无 character_image 时必填） |
| character_image | str | None | 已有角色图；给了就跳过生图，归一化后当所有动作的首帧。Use `--file character_image=path` |
| actions | str | required | 多个动作，用 **顿号/分号/换行** 分隔（西文逗号不分隔，它是动作内修饰语）。如 `"idle、walk cycle、jump、punch"` |
| view | str | "auto" | `auto` 逐动作推断（走路→侧视、待机→正面），或统一指定 side/front/three_quarter/back |
| video_model | str | "seadance25" | 图生视频后端。hailuo(MiniMax-H3) 配 duration=5 是短动作常用组合 |
| image_model | str | "gpt" | 生立绘 / 视图归一化的图像模型 |
| duration | str | "" | **每段**动作视频时长（秒）；留空走模型默认档 |
| frame_count | int | 6 | **每个动作**的帧数 |
| key_color | str | "magenta" | 幕布色（默认走洋红色键）。传 `""` 改回神经抠图 rembg |
| frame_select | str | "auto" | 选帧策略，默认逐动作判断 |
| baseline | str | "bottom" | 跨所有动作统一的对齐基线 |
| concurrency | int | 2 | 同时在跑的动作数。视频后端有并发限制和熔断，调太高会触发 failover 反而更慢 |
| max_cell | int | 512 | 单个 cell 的像素上限（0=不限）。不钳的话 cell 由源分辨率决定，2K 素材实测出到 7696×5128 的图，引擎装不下 |
| padding | int | 8 | 图集内 cell 间距 |

返回 `{atlas, manifest, clips[], character_image, failures[], status}`。
`clips[]` = 每个动作的 `{name, action, sheet, preview, video, n, select}`；
**单个动作失败只进 `failures[]`，不废掉整批**（跑了半小时不该因为一个动作全丢）。

```bash
# 8 个动作 → 一张 atlas（H3 + 洋红幕布 + 5s clip）
python call_grfal.py --tool character_sprite_set   --params "{\"character_prompt\": \"pixel-art knight, steel armor, blue cape\", \"actions\": \"idle、walk cycle、jump、punch、kick、block、hurt、die\", \"video_model\": \"hailuo\", \"duration\": \"5\", \"frame_count\": 6}"   --timeout 3600

# 已有立绘，3 个动作，不用幕布
python call_grfal.py --tool character_sprite_set   --params "{\"actions\": \"待机、行走、攻击\", \"key_color\": \"\", \"frame_count\": 8}"   --file character_image=hero.png --timeout 3600
```

### video_to_sprite_sheet
把一段动作视频切成游戏可用的精灵图 + TexturePacker JSON manifest（底层积木 / 中途进入）。适用「已有动作视频，只想切帧」。本机 ffmpeg。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| video_file | str | required | 输入视频（本地路径 / URL）。Use `--file video_file=path` |
| frame_count | int | 8 | 输出帧数 = 精灵图总帧数 |
| key_color | str | "" | 幕布色；留空走神经抠图。见上方横切参数说明 |
| frame_select | str | "uniform" | `uniform` / `extremes`。底层工具没有动作上下文，默认保持 uniform |
| columns | int | 0 | 网格列数；0 → 自动 ceil(sqrt(n)) |
| fps | int | 0 | manifest 帧率；0 → 由 帧数/时长 推导，兜底 12 |
| baseline | str | "center" | 帧对齐：`center` / `bottom`(脚底基线，行走推荐) |
| remove_bg | bool | true | 逐帧神经抠图（视频帧无纯色底，默认开） |
| padding | int | 8 | 拼合时各 cell 间距 |

返回 `(images, manifest_path, status)`：images = [clean_sheet, anim_preview(APNG, 可选), frame_0, frame_1, ...]。

```bash
python call_grfal.py --tool video_to_sprite_sheet --params "{\"frame_count\": 8}" --file video_file=walk.mp4 --timeout 600
python call_grfal.py --tool video_to_sprite_sheet --params "{\"frame_count\": 12, \"columns\": 4, \"fps\": 24, \"baseline\": \"bottom\"}" --file video_file=attack.mp4 --timeout 600
```

---

### auto_prompt_full_auto
一句意图 → 全自动产出可投放的「成片」短视频广告。内部一条龙跑完整条 AUTO-Prompt 创意管线（Think 情绪角度 → L1 赛道载体 → L2 危机关系 → L3 Hook 分镜 → L4 核心玩法循环 → L5 成片 Prompt，**每层自动 pick-best 选优**），再 **生成 Hook 视频 → 续接 Gameplay 视频 → 合并成片**。约 15-20 分钟，long_running（脚本自动走后台模式，提交即返回 task_id）。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| intent | str | required | 一句话灵感/意图（如「会七十二变的猪」「末日里开烧烤店」） |
| model_type | str | "seadance25" | 视频模型；默认 seadance25（支持续接模式，让 Gameplay 段延续 Hook 段的画风/镜头/光照）。**无 resolution 入参**——出片走服务端编排默认档 **720p**（Seedance） |
| aspect_ratio | str | "9:16" | 画幅，默认竖屏；"16:9" / "9:16" / "1:1" 等。seadance 已确保按此出片 |
| job_id | str | "" | 可选作业 ID。**传一个稳定 id 即开启断点续跑**：服务重启或失败后，用同一 job_id 再调一次 = 从已完成步的 checkpoint 续跑，不重复烧钱 |

返回（完成时）：`{"job_id", "l5Name", "final": <成片url>, "hook": <url>, "gameplay": <url>}`。`final` 即可直接下载的拼接成片。

```bash
# 一句意图 → 成片（竖屏）。脚本自动后台，返回 task_id
python call_grfal.py --tool auto_prompt_full_auto \
  --params "{\"intent\": \"会七十二变的猪\", \"model_type\": \"seadance25\", \"aspect_ratio\": \"9:16\"}" \
  --timeout 1800
# → {"task_id": "auto_prompt_full_auto_xxx", "note": "...using background mode automatically"}

# 轮询直到成片（约 15-20min；done 时返回 final/hook/gameplay url）
python call_grfal.py --check-task auto_prompt_full_auto_xxx

# 断点续跑：传稳定 job_id，重启/失败后同 id 再调 = 从断点继续
python call_grfal.py --tool auto_prompt_full_auto \
  --params "{\"intent\": \"末日里开烧烤店\", \"aspect_ratio\": \"9:16\", \"job_id\": \"ad-bbq-001\"}" \
  --timeout 1800
```

> **进度/中间产物的真相源**：作业进度 + 全部中间产物（Hook/Gameplay Prompt → Hook 视频 → Gameplay 视频 → 成片）统一持久化在按 `job_id` 索引的作业记录里，抗服务重启。UI/编排方可轮询 `GET /api/auto-prompt/full-auto-jobs`（本脚本不暴露该 GET，按 task_id `--check-task` 拿最终成片即可）。**不要**依赖任务状态接口（`GET /api/tasks/{id}`，旧 `/api/async/status` 已是过渡 alias）的逐步中间字段——该并行机制已并入统一作业记录、不再返回。

---

## Local Processing Tools

### video_compression
Batch compress videos using H.265/HEVC via local ffmpeg（2 并发，部分成功语义）.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| video_files | List[str] | required | Input video files. Repeat `--file video_files=path` for multi-file. 传单字符串也兼容（老 PS 插件 / API 直调）。 |
| crf | int | 28 | Quality control (0-51). Higher = smaller file, lower quality |
| preset | str | "slower" | Encoding speed preset: ultrafast/superfast/veryfast/faster/fast/medium/slow/slower/veryslow |
| max_height | int | 1080 | Max output height in pixels (1080 = 1080p) |
| audio_bitrate | str | "64k" | Audio bitrate (32k/64k/96k/128k/192k) |

返回 `data=压缩后路径列表`；部分成功时仍返回成功项的路径，`error` 字段聚合失败项；`extra.reports` 给每个视频的尺寸/压缩率明细。`long_running=True`（多视频 slower preset 轻松超 5min，会自动走异步轮询）。

```bash
# 单文件
python call_grfal.py --tool video_compression --file video_files=input.mp4

# 批量
python call_grfal.py --tool video_compression --file video_files=a.mp4 --file video_files=b.mp4 --file video_files=c.mp4

# 自定义参数
python call_grfal.py --tool video_compression --file video_files=input.mp4 --params "{\"crf\": 24, \"preset\": \"slow\", \"max_height\": 720}"
```

### extract_video_frames
Extract first/last/keyframes from a video via local ffmpeg.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| video_file | str | required | Input video. Use `--file video_file=path` |
| extract_first | bool | true | Extract first frame |
| extract_last | bool | true | Extract last frame |
| extract_keyframes | bool | true | Extract I-frame keyframes |
| max_keyframes | int | 20 | Max keyframes to output |

```bash
python call_grfal.py --tool extract_video_frames --file video_file=input.mp4
python call_grfal.py --tool extract_video_frames --file video_file=input.mp4 --params "{\"extract_keyframes\": false, \"extract_first\": true, \"extract_last\": true}"
```

### url_video_download
基于 yt-dlp 从 URL 下载视频到本地。覆盖 YouTube / X (Twitter) / TikTok / B 站 / Vimeo / 微博 等 1000+ 站点。返回的本地路径可直接喂给其他视频工具（剪辑器 / 配音 / 画幅调整 / 提清晰度 / 变速 等）。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| url | str | required | 视频页面 URL（必须以 http:// 或 https:// 开头）。播放列表只取第一项 |
| quality | str | "best" | 画质偏好：`best` / `1080p` / `720p` / `480p`（按 height 上限筛选 best video+audio 流） |
| max_duration_min | int | 30 | 时长上限（分钟）。先 `extract_info(download=False)` 探时长，超限直接拒收，省得下完才发现 |
| audio_only | bool | false | 仅下载音频（postprocess 成 192kbps mp3），用于只需要声音的场景 |

**返回**：`(本地相对路径, 状态文本)`；失败返回 `(None, 错误说明)`。文件落在 `output/url_video_download/YYYY-MM-DD/<timestamp>_<title>.mp4`。

```bash
# 下载 YouTube 视频（最佳画质，时长 ≤ 30 min）
python "<skill_path>/scripts/call_grfal.py" --tool url_video_download --params "{\"url\": \"https://www.youtube.com/watch?v=xxxxx\"}"

# 锁定 1080p 并放宽时长到 60 分钟
python "<skill_path>/scripts/call_grfal.py" --tool url_video_download --params "{\"url\": \"https://www.bilibili.com/video/BVxxxxx\", \"quality\": \"1080p\", \"max_duration_min\": 60}"

# 仅取音频（mp3，用于音乐剪辑 / TTS 参考音色）
python "<skill_path>/scripts/call_grfal.py" --tool url_video_download --params "{\"url\": \"https://www.youtube.com/watch?v=xxxxx\", \"audio_only\": true}"
```

> 服务器需安装 `yt-dlp`（pip install yt-dlp）。短链 / 嵌入页通常能自动解析，若失败可换成视频详情页 URL。

---

## Audio Generation

### text_to_speech
TTS multi-model router. Supports single-speaker and multi-speaker ("Name: dialogue" format auto-detected).

**Models** (pick via `model` param):
- `gemini` (default) — google/gemini-3.8-flash-tts, 30 voices, auto language detect, `style_instructions`, inline `<laugh>` `<sigh>`; multi-speaker = **exactly 2** speakers (3+ → error, use elevenlabs); **always outputs WAV**; input ≤ 8192 tokens
- `xai` — xai/tts/v1, 5 voices (eve/ara/rex/sal/leo), 21 language enum; no multi-speaker
- `elevenlabs` — elevenlabs/tts/eleven-v4, 20 voices; **auto-routes** to `text-to-dialogue/eleven-v3` when 2+ "Name:" speakers detected
- `minimax` — speech-2.8-hd, 18 voices + clone（voice=音色库克隆名）
- `seedspeech` — ByteDance Seed-Speech v2, 40+ voices, 10 langs
- `fish` — Fish Audio S2.1 Pro（官方 API），83 langs 自动识别（忽略 language_code），文本内可写 `[excited]` `[whispering]` `[开心]` 等**方括号自然语言**情绪/语气标签；voice = 预设（温柔女声/活力女声/女大学生/央视旁白/宣传片男声/Sarah/Selene/Adrian/Ethan/元気な女性/落ち着いた女性/士道，默认 温柔女声）/ 任意 32 位 fish.audio 音色 id / 音色库克隆名；支持 clone。单声道（多角色会去掉 "Name:" 前缀串读）
- `fish_drama` — Fish Drama 3（preview）：与 `fish` 同一套音色（预设/音色 id/克隆名都通用），区别是文本里**直接用自然语言描述语气/节奏/角色状态**来"导演"表演（如「（压低声音，带着哭腔）我真的不知道……」），适合广播剧/情绪戏。preview 模型，行为可能变；单声道

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| text | str | required | Text to synthesize. Inline tags: elevenlabs `[sigh]` `[laughing]` `[whispering]`; gemini `<laugh>` `<sigh>` (put other delivery direction in style_instructions) |
| model | str | "gemini" | "gemini" / "xai" / "elevenlabs" / "minimax" / "seedspeech" / "fish" / "fish_drama" |
| voice | str | "Kore" | Voice name. Falls back to model default if not in model's voice set. gemini: Kore/Puck/Charon/...; xai: eve/ara/rex/sal/leo; elevenlabs: Aria/Roger/Sarah/Charlotte/... |
| style_instructions | str | "" | Tone/style directive (gemini only) |
| temperature | float | 1.0 | Ignored (no current model uses it) |
| output_format | str | "mp3" | Ignored by TTS models (gemini always wav; others mp3) |
| language_code | str | "" | BCP-47/ISO 639-1 lang code; empty = auto. xai uses its own enum (auto/en/zh/...); gemini/fish ignore it (auto-detect) |
| speakers_mapping | dict | null | Multi-speaker: `{"Alice": "Kore", "Bob": "Puck"}` (gemini: exactly 2 speakers → speakers[]+turns[]; elevenlabs switches to dialogue endpoint with inputs[]; xai ignores) |

```bash
# Single-speaker, Gemini (default)
python call_grfal.py --tool text_to_speech --params "{\"text\": \"Hello, how are you today?\", \"voice\": \"Kore\"}"

# XAI Grok TTS
python call_grfal.py --tool text_to_speech --params "{\"text\": \"Welcome to the show\", \"model\": \"xai\", \"voice\": \"rex\", \"language_code\": \"en\"}"

# ElevenLabs single-speaker
python call_grfal.py --tool text_to_speech --params "{\"text\": \"[laughs] You really mean that?\", \"model\": \"elevenlabs\", \"voice\": \"Charlotte\"}"

# Two-speaker dialogue (Gemini, exactly 2 speakers)
python call_grfal.py --tool text_to_speech --params "{\"text\": \"Alice: Hi Bob!\\nBob: Hey Alice, good to see you.\", \"speakers_mapping\": {\"Alice\": \"Kore\", \"Bob\": \"Puck\"}}"

# Fish Audio（预设音色 + 情绪标签；voice 也可填 fish.audio 音色 id）
python call_grfal.py --tool text_to_speech --params "{\"text\": \"[excited] 新版本终于上线了！\", \"model\": \"fish\", \"voice\": \"温柔女声\"}"

# Fish Drama 3（自然语言导演表演）
python call_grfal.py --tool text_to_speech --params "{\"text\": \"（压低声音，越说越急）门外有人……快，把灯关掉！\", \"model\": \"fish_drama\", \"voice\": \"温柔女声\"}"

# Multi-speaker (ElevenLabs → auto-routes to text-to-dialogue)
python call_grfal.py --tool text_to_speech --params "{\"text\": \"Alice: Hi Bob!\\nBob: Hey Alice.\", \"model\": \"elevenlabs\", \"speakers_mapping\": {\"Alice\": \"Aria\", \"Bob\": \"Brian\"}}"
```

### audio_scene
配音剧场（ByteDance Seed-Audio 1.0）—— **不是普通 TTS**：一遍出片即「多角色对白 + 情绪 + 环境音 + 配乐 + 音效」混好的成品。`prompt` 可以是要念的台词，也可以是导演 brief（如「深夜便利店悬疑广播剧」）。long_running（自动后台）。

**声音参考（可选，像生图挂参考图）—— 三者全不传 = 默认，纯 prompt 驱动，模型按脚本里的角色音色描述自造声音（配 `enhance_audio_script` 导演模式最佳）。挂一个则互斥：**
- **预设** — `voice` 传 20 个预设音色之一（名字后缀=擅长语言，如 `cedric_en_zh`；`monkey_king_zh` 是角色音）
- **克隆** — `audio_urls` 传 1~3 段参考音（每段 ≤30s），正文用 `@Audio1/@Audio2/@Audio3` 按序绑定角色（≥2 段即多角色）
- **看脸** — `image_url` 传一张人像推断音色（**与 audio_urls 互斥**）

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| prompt | str | required | 台词或导演 brief。单次合成上限约 1000 字符，**超长脚本服务端自动切段分别合成再拼接**，无需手动拆（分段沿用同一组声音参考）。多角色克隆时逐行 `@Audio1: 台词` |
| voice | str | "" | 预设音色（仅预设声源）：vivi_mixed_en_zh_ja_es_id / cedric_en_zh / sophie_en_zh / monkey_king_zh / felix_zh ... 非法值回退 cedric_en_zh；**留空且无 audio_urls/image_url = 导演/纯描述（不下发 voice）** |
| audio_urls | List[str] | [] | 克隆参考音 ≤3 段，`--file audio_urls=path`（可多次）。正文 @AudioN 按序对应 |
| image_url | str | "" | 看脸人像，`--file image_url=path`。与 audio_urls 互斥 |
| speed | float | 1.0 | 0.5–2.0 |
| volume | float | 1.0 | 0.5–2.0 |
| pitch | int | 0 | -12~+12 半音 |
| output_format | str | "mp3" | mp3 / wav / pcm / ogg_opus |
| sample_rate | int | 24000 | 8000/16000/24000/32000/44100/48000 |

```bash
# 预设音色单人（孙悟空角色音）
python call_grfal.py --tool audio_scene --params "{\"prompt\": \"俺老孙来也！妖怪哪里走！\", \"voice\": \"monkey_king_zh\"}"

# 克隆多角色广播剧（@AudioN 绑定两段参考音）
python call_grfal.py --tool audio_scene --params "{\"prompt\": \"@Audio1: 你听到后面的声音了吗？\\n@Audio2: 别紧张，快关门了。\"}" --file audio_urls=voice_a.mp3 --file audio_urls=voice_b.mp3

# 看脸定音色（人像推断）
python call_grfal.py --tool audio_scene --params "{\"prompt\": \"大家好，欢迎来到我的频道。\"}" --file image_url=portrait.jpg

# 导演 / 纯描述（不传 voice/audio/image — 纯 prompt 驱动；建议先 enhance_audio_script 扩成导演级提示词）
python call_grfal.py --tool audio_scene --params "{\"prompt\": \"做一个 40 秒高能动作高潮：飙车追逐以车祸收场，指挥官与新兵在残骸里持枪对峙。电影感、重低音。\"}"
```

> ⚠️ fal 端点 id = `bytedance/seed-audio-1.0`（裸 partner 命名空间，**别套 `fal-ai/` 前缀**，套了会 404）。配套脚本助手 `enhance_audio_script(brief, cast_count)`=**导演模式（opus-4.8）**，把一句 brief 扩成 `[AESTHETIC]`（音色/环境/palette）+ `[EXECUTION]`（`[EVENT]/[MOVE]/[AMBI]/[TRANS]/[DIAL]` beat 时间线）结构化提示词，英文 tag + brief 语言内容，自约束 ≤1900 字符（fal 上限 2048）；`enhance_audio_script(brief, cast_count, single_voice)`：cast_count≥2 用 @AudioN 绑定克隆音；`single_voice=true`（挂了单个预设/看脸/单段克隆参考）→ 单嗓音单旁白；都不是（未挂参考）→ 多角色 + 音色描述、模型自造声音。脚本助手与声音参考解耦（前端「声音参考可选，默认无」）。undocumented，配音剧场前端用。

### dubbing
翻译配音（ElevenLabs Dubbing）—— 音频/视频一步完成「语音识别 → 翻译 → 按说话人克隆音色重新配音」，**保留原说话人音色、语气、情绪、节奏**。多说话人自动分离各自克隆。视频输入只换音轨不动画面（出 mp4）；音频输入出 mp3。long_running（自动后台；短片十几秒，长视频分钟级）。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| video_path | str | "" | 要配音的视频（本地路径 / URL）。与 audio_path 二选一，都传时视频优先 |
| audio_path | str | "" | 要配音的音频（本地路径 / URL） |
| target_language | str | zh | 目标语言 ISO 639-1 码（zh/en/ja/ko/es/fr/de/pt/it/ru/ar/hi/id/vi/th/tr/pl/nl/uk/sv…），必填 |
| source_language | str | "" | 源语言码，留空自动检测 |
| num_speakers | int | 0 | 说话人数 1-50，0 = 自动检测 |
| highest_resolution | bool | true | 视频输出用最高分辨率（仅视频输入生效） |

```bash
# 英文视频 → 中文配音（保留原音色语气）
python call_grfal.py --tool dubbing --params "{\"target_language\": \"zh\"}" --file video_path=talk.mp4

# 中文播客 → 英文（两个说话人）
python call_grfal.py --tool dubbing --params "{\"target_language\": \"en\", \"source_language\": \"zh\", \"num_speakers\": 2}" --file audio_path=podcast.mp3
```

> 与 `video_redub` 的区别：`video_redub` 是**重新创作**音轨（看懂画面 → Seed-Audio 生成全新配音/音效），不翻译不保留原声；`dubbing` 是**翻译复刻**原音轨（原话翻成目标语言、原嗓音克隆重说）。要「换语言」用 dubbing，要「换内容/风格」用 video_redub。

### generate_music
Music generation. Default Google Lyria3 Pro; switch via `model`.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| prompt | str | required | Music style description (genre, mood, BPM). 10-2000 chars |
| model | str | lyria | lyria (Lyria3 Pro, ≤3min, premium) / cassette (CassetteAI, fast + cheap) / minimax (MiniMax Music 3, vocals + custom lyrics, ≤5min, WAV) |
| negative_prompt | str | "" | lyria only — folded into the prompt as "Avoid: ..." |
| duration | int | 60 | cassette 10-180s; minimax 1-300s (lyria ignores it) |
| lyrics | str | "" | minimax only. Structure tags (`[verse]` `[chorus]` `[bridge]`…) must each sit on their own line |
| is_instrumental | bool | false | minimax only — instrumental track (wins over `lyrics`) |
| lyrics_optimizer | bool | false | minimax only — when true and lyrics empty, an LLM writes the lyrics first |

> minimax with no lyrics and no `lyrics_optimizer` yields an **instrumental** track (the v3 endpoint refuses empty lyrics). Ask for vocals explicitly via `lyrics` or `lyrics_optimizer`.

```bash
python call_grfal.py --tool generate_music --params "{\"prompt\": \"City Pop, 80s retro, groovy synth bass, warm female vocal, 104 BPM\", \"model\": \"minimax\", \"lyrics_optimizer\": true, \"duration\": 120}"
python call_grfal.py --tool generate_music --params "{\"prompt\": \"lo-fi hip hop, chill, rainy night\", \"model\": \"minimax\", \"is_instrumental\": true}"
python call_grfal.py --tool generate_music --params "{\"prompt\": \"uplifting cinematic orchestral, hopeful, 120 BPM\"}"
```

### generate_sound_effect
Sound effect generation. Default model `elevenlabs` uses ElevenLabs Sound Effects V3 (`elevenlabs/sound-effects/v3` on fal); switch via `model`.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| text | str | required | SFX description, e.g. "footsteps in a thunderstorm", "sci-fi laser gun"; ElevenLabs input is capped at 450 characters after prompt enhancement |
| model | str | elevenlabs | elevenlabs (SFX V3) / cassette (≤30s) / mirelo (ambience) / stableaudio (≤120s long SFX) |
| duration_seconds | float | 0 | elevenlabs 0.5–30 (0=auto; >30 clamped to 30); cassette ≤30; mirelo 1-30; stableaudio 1-120 (0=30) |
| prompt_influence | float | 0.3 | 0-1, higher = more faithful to prompt (elevenlabs only) |
| loop | bool | false | Generate a seamlessly looping sound effect (elevenlabs only) |
| enhance_prompt | bool | true | LLM translates the description into English and rewrites it as concrete acoustic cues; false sends the original description (still subject to the model's text limit) |

```bash
python call_grfal.py --tool generate_sound_effect --params "{\"text\": \"sci-fi laser gun firing\", \"duration_seconds\": 3}"

# 30-second looping ambience (ElevenLabs SFX V3)
python call_grfal.py --tool generate_sound_effect --params "{\"text\": \"gentle rain on leaves, distant thunder, no voices or music\", \"model\": \"elevenlabs\", \"duration_seconds\": 30, \"prompt_influence\": 0.5, \"loop\": true}"
```

### voice_clone
克隆一段参考音频成可复用的音色，存入服务端音色库。成功后该音色可在 `text_to_speech` 中通过 `voice=<name>` 直接复用，无需再次克隆。long_running（自动后台，通常 10-30s）。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| audio_paths | List[str] | required | 参考音频列表（本地路径 / URL）。1 段或多段；多段时服务端用 ffmpeg 拼成单 mp3（44.1kHz 单声道）。总时长建议 ≥10s、单说话人、低噪声。Use `--file audio_paths=path`（可多次） |
| name | str | "" | 音色友好名（同 owner 下重名自动加 (2)(3)；为空则取 "model+时间戳"） |
| model | str | "minimax" | "minimax"（返回 custom_voice_id）/ "fish"（Fish Audio 私有音色，秒级可用，handle=reference_id）。**TTS 复用时 model 要与克隆时一致** |

返回音色库 entry：`{name, model, handle, preview_url?, reference_text, created_at, owner}`。

```bash
# 单段参考音频克隆
python call_grfal.py --tool voice_clone --params "{\"name\": \"Alice\"}" --file audio_paths=reference_voice.mp3

# 多段自动拼接
python call_grfal.py --tool voice_clone --params "{\"name\": \"Alice (mixed)\"}" --file audio_paths=clip_01.mp3 --file audio_paths=clip_02.wav --file audio_paths=clip_03.m4a

# 克隆后在 TTS 里复用（voice=克隆时的 name，model 与克隆时一致）
python call_grfal.py --tool text_to_speech --params "{\"text\": \"用克隆的音色说这句话\", \"model\": \"minimax\", \"voice\": \"Alice\"}"

# Fish 克隆 + 复用
python call_grfal.py --tool voice_clone --params "{\"name\": \"Bob\", \"model\": \"fish\"}" --file audio_paths=reference_voice.mp3
python call_grfal.py --tool text_to_speech --params "{\"text\": \"用 Fish 克隆音色说这句话\", \"model\": \"fish\", \"voice\": \"Bob\"}"
```

### separate_stems
把一段音频分离成多条乐器/人声轨（stem），fal-ai/demucs。long_running（整曲分钟级，自动后台）。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| audio_path | str | required | 待分离音频（本地路径 / URL / base64），支持 mp3/wav/m4a/aac/ogg。Use `--file audio_path=path` |
| model | str | "htdemucs_6s" | demucs 模型：`htdemucs_6s`(默认，6 轨含吉他/钢琴) / `htdemucs` / `htdemucs_ft` / `mdx_extra`。只有 `*_6s` 才出 guitar/piano |
| stems | List[str] | null | 想要的 stem 子集，如 `["vocals", "drums"]`；为空 = 全分。stem ∈ vocals/drums/bass/guitar/piano/other |
| output_format | str | "mp3" | mp3(默认) / wav |

返回 `{"stems": {stem_name: url}, "model": model}`——直接给 name→url 映射。

```bash
# 全分（6 轨）
python call_grfal.py --tool separate_stems --file audio_path=song.mp3 --timeout 600

# 只要人声 + 其他（指定子集）
python call_grfal.py --tool separate_stems --params "{\"model\": \"htdemucs\", \"stems\": [\"vocals\", \"other\"]}" --file audio_path=song.mp3 --timeout 600
```

### analyze_audio
本地分析一段音频（不走云后端）：BPM/调性用 librosa，LUFS/true-peak 用 ffmpeg loudnorm。

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| audio_path | str | required | 音频（本地路径 / URL / base64）。Use `--file audio_path=path` |

返回 `{bpm, key, scale, key_confidence, duration, lufs, true_peak_db, lra}`。

```bash
python call_grfal.py --tool analyze_audio --file audio_path=song.mp3
```
