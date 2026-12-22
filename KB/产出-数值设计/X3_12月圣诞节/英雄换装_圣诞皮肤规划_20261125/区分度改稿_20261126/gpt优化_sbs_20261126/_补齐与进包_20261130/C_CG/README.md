# 圣诞双至尊 获取CG + 宣传CG（C_CG）· 2026-11-30

## 交付（FINAL）
| 文件 | 皮肤 | 类型 | 规格 | 时长 | 体积 | 响度 原值→新值 |
|---|---|---|---|---|---|---|
| `payload/samira_skin07_obtain.mp4` | 101707 | obtain | 1080×1920 24/1 h264 High yuv420p + AAC 48k 双声道 | 12.074s | 5.4MB | -26.4 → -20.1 LUFS（TP -4.0 dBTP） |
| `payload/samira_skin07_promo.mp4` | 101707 | promo | 1080×1920 24/1 h264 High yuv420p + AAC 48k 双声道 | 10.048s | 4.4MB | -22.4 → -20.0 LUFS（TP -3.8 dBTP） |
| `payload/alicia_skin07_obtain.mp4` | 104007 | obtain | 1080×1920 24/1 h264 High yuv420p + AAC 48k 双声道 | 12.074s | 5.3MB | -33.4 → -20.1 LUFS（TP -1.7 dBTP） |
| `payload/alicia_skin07_promo.mp4` | 104007 | promo | 1080×1920 24/1 h264 High yuv420p + AAC 48k 双声道 | 10.048s | 4.4MB | -26.6 → -20.0 LUFS（TP -4.4 dBTP） |

- 进仓位置：`client/Assets/Res/Video/DownloadVideo/HeroSkinCG/`；命名沿用现役 `<前缀>_obtain/_promo.mp4`，前缀取 df 现役写法 `samira` / `alicia`（见 `UIHeroChat.Avatar.cs` 和 `herochat_samira_*`）。
- ⚠️ **只放 mp4 播不出来**：`HeroSkinCGPlayer.SkinCGPrefixes` 是硬编码表，要加 `{ 101707, "samira_skin07" }`、`{ 104007, "alicia_skin07" }` 两行。这是客户端改动，交给进仓 agent。
- 体积和现役在同一量级：现役 obtain 2.8~5.5MB，promo 2.8~6.0MB；本批 4.4~5.4MB，码率约 3.5Mbps（现役 1.4~4.6Mbps）。
- 抽帧总览：`review/总览_<名>.jpg`，每秒一帧。候选对比图：`review/cand_*.jpg`。

## 基准（origin/dev_festival@3a81715aac9 实测）
- 全部是 1080×1920、24fps、h264 High、带 AAC 音轨。obtain：adina 10.0s / elina 12.1s / celeste 12.0s / nightrose 15.1s；promo：adina 15.1s（双人对打，多镜头）/ elina 10.0s / celeste 10.0s / nightrose 10.1s。
- obtain 的叙事是「上一档（传说/传奇）→ 变身 → 至尊定格」，基本是一个连续长镜头，收在全身或近景的定格上；promo 只拍至尊，结构是「建立镜头 → 特写 → 释放技能 → 全身收尾」，镜头里有剪切。
- 本批的对应方式：obtain 12s 单个长镜头（对齐 elina/celeste），promo 10s 三镜头（单人片对齐 elina/celeste；两款至尊之间没有对抗关系，按 SOP 不做双人片）。

## 镜头表（路线按 video-keyframe-router）
| CG | 镜头 / 时间 | 内容 | 路线 | 关键帧 | 风险与验收 |
|---|---|---|---|---|---|
| samira obtain | 单镜 0-12s | 0-2s 霜银传说 101706 立在圣诞雪夜松林，推近 → 2-5s 举剑引月光，冰晶螺旋，灵鹿由雪雾显形 → 5-8s 闪白逆光，换成至尊长裙、剑变冰枪，跃上鹿背 → 8-12s 鹿人立、举枪定格 | SE | `S_obtain_start_1` / `S_obtain_end_1` | 风险在上鹿瞬间的比例和鹿腿数。抽查 3.5/7.6/8.3s 原尺寸，通过 |
| samira promo | 镜1 0-3.5s | 骑鹿沿雪坡冲刺，侧向跟拍 | F | `S_promo_start_1` | — |
| 〃 | 镜2 3.5-6s | 侧脸、冰枪中近景特写 | 〃 | 〃 | 贴脸镜头容易漂成写实。抽查 4.5s，仍是插画风，发箍和额饰都在 |
| 〃 | 镜3 6-10s | 跃过满月放出霜波，点亮星饰，落到崖顶举枪收尾 | 〃 | 〃 | 抽查 6.5/9.8s，鹿四腿双角 |
| alicia obtain | 单镜 0-12s | 0-2s 冬日公主 104006 立在冰晶宫大厅的圣诞树前 → 2-5s 张臂，雪暴螺旋，礼服发光 → 5-8s 闪白，换成至尊红金胸衣、冰晶拖尾、薄纱，冠冕成形，晶球显现 → 8-12s 睁眼托球定格 | SE | `A_obtain_start_1` / `A_obtain_end_1` | 风险是变身中段穿帮。抽查 6.5/8.5s 原尺寸，通过 |
| alicia promo | 镜1 0-3.5s | 冰阶顶端、极光、巨型冰圣诞树，低角度推近 | F | `A_promo_start_2` | — |
| 〃 | 镜2 3.5-6s | 面部和晶球特写 | 〃 | 〃 | 抽查 4.0s，插画风，冠冕和面纱一致 |
| 〃 | 镜3 6-10s | 举球释放霜环，宫殿和圣诞树亮金，拉远到全身收尾 | 〃 | 〃 | 抽查 7.0/9.6s |

## 生产链
1. 关键帧：GRFal `generate_image` model=gpt，portrait 9:16（1152×2048），每帧出 2 张择优。参考图是定稿主画（绿幕），爱莉希雅至尊用旧号文件 `02_104006_*`（= 新号 104007），传说用 `01_104005_*`（= 新号 104006）。obtain 尾帧另外喂已验收的首帧，用来锁同一场景和机位。所有关键帧都按原尺寸看过脸和服装。
2. 视频：GRFal `generate_video` model=seadance25，720p、9:16，`skip_prompt_enhance=true`，带原生音轨。每支同 prompt 发两次，择优理由写在 manifest 的 `select_reason`。8 次调用都在一个进程里顺序跑（`tools/run_jobs.py`）。
3. 成片：`tools/finalize.py` 做 lanczos 放大到 1080×1920，加轻度 unsharp，24fps，x264 CRF23 / maxrate 3.3M；再用 `KB/方法论/tools/x3_video_loudnorm.py` 固定增益加限幅，拉到 -20 LUFS / ≤-1.5 dBTP。
4. 音频验收：GRFal `transcribe_audio` 4 支都只识别出音乐事件（`review/asr/`），没有人声或台词；逐秒 RMS 连续，没有静音段。**没有人工试听**，配乐风格要请用户听审。

## 已知问题 / 待确认
- 赛米拉宣传 CG 特写里瞳色偏紫，关键帧是蓝，属于小偏差。
- 爱莉希雅宣传 CG 的晶球在镜2、镜3 从冰蓝变成了金色发光。
- 放大用的是 ffmpeg lanczos，没走 AI 超分，原生只有 720p，细节比现役 1080 原生片略软。
- 视觉验收是我自己抽帧做的，最终要用户拍板。

## 目录
- `payload/`：FINAL，4 支 mp4
- `keyframes/`：关键帧，每组 2 张候选，`_approved.json` 记录选中的是哪张
- `raw/`：seadance25 原片 8 条（选中 4 条、落选 4 条）和 `*_prenorm_1080.mp4`（放大后、响度对齐前的中间产物），都保留没删
- `review/`：总览、候选对比、ASR 结果
- `jobs/`、`tools/`、`logs/`：任务参数、脚本、运行日志

## Prompt 留底（逐字）
### 关键帧（gpt）
**S_obtain_start**（参考图：01_101706_传说_霜银_GPT绿幕.png）

```
STYLE LOCK: exactly the same art style as the reference painting — 2D game illustration, semi-painted anime-influenced rendering, clean outlines, soft painterly shading, vibrant colors. NOT photorealistic, NOT a 3D render, NOT live-action, no realistic skin texture. The character must be IDENTICAL to the reference image: same face, same hair color and hairstyle, same outfit pieces, colors, trims, armor and props, same body proportions. Do NOT redesign, add or remove any costume element. Replace the green screen with a full painted environment. Scene: Christmas Eve night in a deep snowy pine forest, huge full moon and soft green aurora in the sky, heavy snowfall, frosted pine trees lightly decorated with small glowing golden star ornaments and red ribbons, warm lantern lights of a distant snowy village far below, cold blue moonlight with warm gold accents. She (pink wavy long hair, navy-and-silver armored corset outfit, crimson cloth, tall navy armored boots, holding her ice crystal sword) stands alone in a snowy forest clearing, full body visible head to toe, figure about 70% of frame height, centered, slight low camera angle, she looks calmly toward the viewer, snow on the ground at her feet. NO reindeer, NO spear in this image. Absolutely NO text, NO letters, NO words, NO logo, NO watermark, NO UI anywhere. Vertical 9:16 full-screen cinematic game CG keyframe. 
```

**S_promo_start**（参考图：02_101707_至尊默认_霜银狂猎_GPT绿幕.png）

```
STYLE LOCK: exactly the same art style as the reference painting — 2D game illustration, semi-painted anime-influenced rendering, clean outlines, soft painterly shading, vibrant colors. NOT photorealistic, NOT a 3D render, NOT live-action, no realistic skin texture. The character must be IDENTICAL to the reference image: same face, same hair color and hairstyle, same outfit pieces, colors, trims, armor and props, same body proportions. Do NOT redesign, add or remove any costume element. Replace the green screen with a full painted environment. Scene: Christmas Eve night in a deep snowy pine forest, huge full moon and soft green aurora in the sky, heavy snowfall, frosted pine trees lightly decorated with small glowing golden star ornaments and red ribbons, warm lantern lights of a distant snowy village far below, cold blue moonlight with warm gold accents. She rides her white reindeer with crystal ice antlers and navy-silver harness, charging along a snowy forest path toward the camera in three-quarter view, reindeer mid-gallop with snow spraying from its hooves, she holds the ice spear forward, pink hair and navy-crimson skirt streaming in the wind, dynamic low-angle shot, rider and reindeer fully in frame occupying about 75% of frame height, motion and energy. Reindeer has exactly four legs. Absolutely NO text, NO letters, NO words, NO logo, NO watermark, NO UI anywhere. Vertical 9:16 full-screen cinematic game CG keyframe. 
```

**A_obtain_start**（参考图：01_104005_传说_冬日公主_GPT绿幕.png）

```
STYLE LOCK: exactly the same art style as the reference painting — 2D game illustration, semi-painted anime-influenced rendering, clean outlines, soft painterly shading, vibrant colors. NOT photorealistic, NOT a 3D render, NOT live-action, no realistic skin texture. The character must be IDENTICAL to the reference image: same face, same hair color and hairstyle, same outfit pieces, colors, trims, armor and props, same body proportions. Do NOT redesign, add or remove any costume element. Replace the green screen with a full painted environment. Scene: a grand frozen crystal palace hall on Christmas night, an enormous ice Christmas tree glowing with gold ornaments and warm fairy lights behind her, tall arched windows showing aurora and falling snow, ice pillars, snowflakes drifting in the air, cold blue and silver light with warm gold and red Christmas accents. She (silver-white long hair, small tiara, cream-white fur-trimmed ball gown with crimson bodice and gold snowflake embroidery, white gloves) stands alone in the center of the hall, full body visible head to toe, figure about 70% of frame height, gentle elegant pose with one hand at her chest, looking softly at the viewer. NO crystal orb, NO veil, NO tall crown in this image. Absolutely NO text, NO letters, NO words, NO logo, NO watermark, NO UI anywhere. Vertical 9:16 full-screen cinematic game CG keyframe. 
```

**A_promo_start**（参考图：02_104006_至尊默认_永冬霜庭_晶球_GPT绿幕.png）

```
STYLE LOCK: exactly the same art style as the reference painting — 2D game illustration, semi-painted anime-influenced rendering, clean outlines, soft painterly shading, vibrant colors. NOT photorealistic, NOT a 3D render, NOT live-action, no realistic skin texture. The character must be IDENTICAL to the reference image: same face, same hair color and hairstyle, same outfit pieces, colors, trims, armor and props, same body proportions. Do NOT redesign, add or remove any costume element. Replace the green screen with a full painted environment. Scene: on top of a grand ice staircase outside a frozen crystal palace on Christmas night, an enormous glowing ice Christmas tree with gold ornaments beside the palace, sweeping aurora sky, heavy glittering snowfall. She (silver-white very long hair, tall ice crystal crown, sheer flowing veil, crimson and gold bodice, high slit, translucent ice-crystal layered train, holding a glowing golden-framed snowflake crystal orb raised in one hand) stands majestically at the top of the stairs, full body visible, figure about 60% of frame height, low camera angle looking up at her, veil and long hair flowing in the wind. Absolutely NO text, NO letters, NO words, NO logo, NO watermark, NO UI anywhere. Vertical 9:16 full-screen cinematic game CG keyframe. 
```

**S_obtain_end**（参考图：02_101707_至尊默认_霜银狂猎_GPT绿幕.png + S_obtain_start_1.png）

```
STYLE LOCK: exactly the same art style as the reference painting — 2D game illustration, semi-painted anime-influenced rendering, clean outlines, soft painterly shading, vibrant colors. NOT photorealistic, NOT a 3D render, NOT live-action, no realistic skin texture. The FIRST reference image is the character's approved supreme design: she must match it EXACTLY — same face, hair, outfit, colors, trims, props, body proportions. The SECOND reference image is ONLY the background/scene and lighting to reuse: keep the same environment, same camera height and same color mood; do NOT copy the outfit from the second image. Final evolved form after a transformation: she rides her white reindeer with crystal ice antlers and navy-silver star harness, the reindeer rearing up on its hind legs in the same snowy Christmas forest clearing under the full moon and aurora, she raises the ice spear high, pink hair and the long navy-and-crimson layered skirt flowing dramatically, glittering frost particles and swirling snow around them, magical moonlight rim light. Rider and reindeer fully in frame, about 75% of frame height, centered, slightly low camera. Reindeer has exactly four legs and two antlers. Absolutely NO text, NO letters, NO words, NO logo, NO watermark, NO UI anywhere. Vertical 9:16 full-screen cinematic game CG keyframe. 
```

**A_obtain_end**（参考图：02_104006_至尊默认_永冬霜庭_晶球_GPT绿幕.png + A_obtain_start_1.png）

```
STYLE LOCK: exactly the same art style as the reference painting — 2D game illustration, semi-painted anime-influenced rendering, clean outlines, soft painterly shading, vibrant colors. NOT photorealistic, NOT a 3D render, NOT live-action, no realistic skin texture. The FIRST reference image is the character's approved supreme design: she must match it EXACTLY — same face, hair, outfit, colors, trims, props, body proportions. The SECOND reference image is ONLY the background/scene and lighting to reuse: keep the same environment, same camera height and same color mood; do NOT copy the outfit from the second image. Final evolved form after a transformation: in the same frozen crystal palace hall with the giant glowing ice Christmas tree, she stands as the Eternal Winter Goddess, tall ice crystal crown, sheer flowing veil, crimson and gold bodice with high slit, translucent layered ice-crystal train, one hand raising the glowing golden-framed snowflake crystal orb, other hand on hip, long silver-white hair flowing, sparkling snowflakes and frost light swirling around her. Full body visible head to toe, about 72% of frame height, centered. Absolutely NO text, NO letters, NO words, NO logo, NO watermark, NO UI anywhere. Vertical 9:16 full-screen cinematic game CG keyframe. 
```

### 视频（seadance25；c1/c2 同 prompt）
**samira_obtain**：ref_types=`首帧图像,尾帧图像`，duration=12，720p，9:16

```
12-second full-screen transformation CG for a game, vertical 9:16, one continuous cinematic take. @Image 1 is the first frame, @Image 2 is the final frame. 0-2s: Christmas Eve snowy pine forest under the full moon and aurora; she stands with her ice sword, camera slowly pushes in from a low angle, wind rises, snow begins to swirl around her. 2-5s: she raises the ice sword toward the moon, moonlight and frost gather into a spiral of glittering ice crystals and snow around her body, the golden star ornaments on the pine trees flare brighter, a white reindeer with crystal ice antlers forms out of the swirling snow behind her. 5-8s: a blinding burst of moonlit frost — backlit silhouette — her outfit flows into the long navy-and-crimson layered armored gown, the sword reforms into a long ice spear, she leaps onto the reindeer's back. 8-12s: the reindeer rears up, she raises the spear high, snow explodes outward, the camera arcs and settles exactly on the final composition of @Image 2 and holds for the last second. Camera: dynamic but smooth, shallow depth of field, foreground snowflakes, motion blur on the burst. STYLE LOCK (whole video, every shot, especially close-ups): keep EXACTLY the 2D game-illustration semi-painted anime-influenced art style of the reference keyframes, clean outlines, painterly shading; NEVER turn photorealistic, NEVER live-action, NEVER 3D-render look, no realistic skin pores. The character's face, hair, outfit, colors and props stay identical to the keyframes in every frame; no costume elements appear or disappear except the described transformation. Absolutely NO text, NO letters, NO subtitles, NO logo, NO watermark, NO UI. Only ONE character (plus her reindeer where described); no extra people, no extra limbs. Audio: epic orchestral Christmas fantasy score with sleigh bells and choir-like pads (no lyrics), magical shimmer, wind and snow whoosh sound effects. NO voice, NO dialogue, NO speech, NO singing words. 
```

**samira_promo**：ref_types=`首帧图像`，duration=10，720p，9:16

```
10-second hero promo trailer for a game skin, vertical 9:16, @Image 1 is the first frame. Three cuts: Shot 1 (0-3.5s): wide tracking shot, she rides the crystal-antlered white reindeer at full gallop down the snowy Christmas forest slope, snow spraying from the hooves, the camera tracks alongside, moon and aurora behind. Shot 2 (3.5-6s): medium close-up from a low side angle of her face and shoulders as she grips the ice spear, pink hair whipping in the wind, a frost glint runs along the spear blade, she gives a confident smile — keep her face exactly as in @Image 1, same illustrated style. Shot 3 (6-10s): the reindeer leaps high across the full moon, she thrusts the spear forward and a sweeping wave of frost light bursts out, lighting up all the golden star ornaments across the snowy forest below; they land on a snowy ridge, reindeer rears, she raises the spear in a heroic final pose, camera pulls back slightly and holds. Reindeer always has four legs and two crystal antlers. STYLE LOCK (whole video, every shot, especially close-ups): keep EXACTLY the 2D game-illustration semi-painted anime-influenced art style of the reference keyframes, clean outlines, painterly shading; NEVER turn photorealistic, NEVER live-action, NEVER 3D-render look, no realistic skin pores. The character's face, hair, outfit, colors and props stay identical to the keyframes in every frame; no costume elements appear or disappear except the described transformation. Absolutely NO text, NO letters, NO subtitles, NO logo, NO watermark, NO UI. Only ONE character (plus her reindeer where described); no extra people, no extra limbs. Audio: epic orchestral Christmas fantasy score with sleigh bells and choir-like pads (no lyrics), magical shimmer, wind and snow whoosh sound effects. NO voice, NO dialogue, NO speech, NO singing words. 
```

**alicia_obtain**：ref_types=`首帧图像,尾帧图像`，duration=12，720p，9:16

```
12-second full-screen transformation CG for a game, vertical 9:16, one continuous cinematic take. @Image 1 is the first frame, @Image 2 is the final frame. 0-2s: grand frozen crystal palace hall on Christmas night, giant ice Christmas tree glowing behind her; the winter princess stands with a hand at her chest, camera slowly pushes in, snowflakes begin to drift and swirl. 2-5s: she closes her eyes and opens her arms, the Christmas tree's star flares, ribbons of frost light and snowflakes spiral up around her like a blizzard, ice crystals grow across the floor, her cream ball gown begins to glow and dissolve into light. 5-8s: a blinding burst of white-gold frost light — backlit silhouette — the gown re-forms into the crimson-and-gold bodice with the translucent layered ice-crystal train and sheer veil, a tall ice crystal crown forms on her head, a golden-framed snowflake crystal orb materializes above her palm. 8-12s: she opens her eyes, raises the glowing orb, her long silver-white hair and veil flow, the camera arcs and settles exactly on the final composition of @Image 2 and holds for the last second. Camera: dynamic but smooth, shallow depth of field, foreground snowflakes. STYLE LOCK (whole video, every shot, especially close-ups): keep EXACTLY the 2D game-illustration semi-painted anime-influenced art style of the reference keyframes, clean outlines, painterly shading; NEVER turn photorealistic, NEVER live-action, NEVER 3D-render look, no realistic skin pores. The character's face, hair, outfit, colors and props stay identical to the keyframes in every frame; no costume elements appear or disappear except the described transformation. Absolutely NO text, NO letters, NO subtitles, NO logo, NO watermark, NO UI. Only ONE character (plus her reindeer where described); no extra people, no extra limbs. Audio: epic orchestral Christmas fantasy score with sleigh bells and choir-like pads (no lyrics), magical shimmer, wind and snow whoosh sound effects. NO voice, NO dialogue, NO speech, NO singing words. 
```

**alicia_promo**：ref_types=`首帧图像`，duration=10，720p，9:16

```
10-second hero promo trailer for a game skin, vertical 9:16, @Image 1 is the first frame. Three cuts: Shot 1 (0-3.5s): low-angle slow push-in, she stands at the top of the grand ice staircase of the frozen palace on Christmas night, aurora sky, giant glowing ice Christmas tree beside the palace, heavy glittering snow, veil and hair flowing. Shot 2 (3.5-6s): medium close-up of her face and the golden snowflake crystal orb in her raised hand, the orb glows and snowflake light reflects in her eyes, a serene confident smile — keep her face and crown exactly as in @Image 1, same illustrated style. Shot 3 (6-10s): she lifts the orb high, a ring of frost light and snowflakes bursts outward, the whole palace and the giant Christmas tree light up in gold and icy blue, ice crystals bloom along the staircase; the camera pulls back to a full-body heroic final pose against the aurora and holds. STYLE LOCK (whole video, every shot, especially close-ups): keep EXACTLY the 2D game-illustration semi-painted anime-influenced art style of the reference keyframes, clean outlines, painterly shading; NEVER turn photorealistic, NEVER live-action, NEVER 3D-render look, no realistic skin pores. The character's face, hair, outfit, colors and props stay identical to the keyframes in every frame; no costume elements appear or disappear except the described transformation. Absolutely NO text, NO letters, NO subtitles, NO logo, NO watermark, NO UI. Only ONE character (plus her reindeer where described); no extra people, no extra limbs. Audio: epic orchestral Christmas fantasy score with sleigh bells and choir-like pads (no lyrics), magical shimmer, wind and snow whoosh sound effects. NO voice, NO dialogue, NO speech, NO singing words. 
```
