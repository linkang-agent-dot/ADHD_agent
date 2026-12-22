# 双人战斗 CG · 视频生成 prompt 与参数（主题 A · 猎魔人主场）

> 2026-09-16 提交。task `generate_video_9dabc226_1789551211`。
> 要复跑 / 改词 / 出主题 B，直接照抄本文件，别重新编。

## ★ 两支主题的设计（成本不随皮肤数线性涨的第二层）

**同一场战斗拍两支，区别只有两件事：镜头跟谁走 + 结尾特写定格在谁。**

| | 主题 A（已发） | 主题 B（待出） |
|---|---|---|
| 镜头主体 | 猎魔人阿迪娜 | 吸血鬼夜玫瑰 |
| 结尾定格 | 推到猎魔人上半身，镰刀扛肩，看向镜头 | 推到吸血鬼面部/上半身，獠牙微露、眼罩透深红光 |
| 战斗内容 | 同一场（挥镰→俯冲→格挡→交错落地） | 同一场，换成从吸血鬼视角推进 |

⇒ 两款皮各有自己的主场片，但**只设计了一场戏**。这是「一支双人 CG 同时宣传两款皮」那条降本思路的延伸。

## 👤 拍板过程（别退回旧版）

- 09-16 早：宣传 CG＝每款一支单人 10s → 改成**双人一支**
- 09-16 晚：双人**对峙**（静态）→ 👤「**不是纯对峙，上来就战斗就完事了，然后一个战斗画面完了给一个特写定格**」
  ⇒ 动态交锋 + 结尾特写定格。与美需脚本不冲突：脚本自己留了口子「静帧只做对峙，真要交锋放到成片里用视频生成补」。
- 👤「**不要做拼视频，要做就全部生成**」⇒ **禁止**战斗段/特写段分开出再 concat。
  某段演不透＝**整支重跑并砍动作内容**（seedance 不遵守 prompt 里的秒数，写数字没用）。

## 参数（实测可提交）

```json
{
  "model": "seedance",
  "aspect_ratio": "9:16",
  "duration": 10,
  "ref_types": "元素参考,元素参考"
}
```

- 参考图走 `--file reference_images=<猎魔人> --file reference_images=<吸血鬼>`（两次，顺序＝prompt 里 first/second reference）
  - 猎魔人 ref＝`../CG定格帧/03_修鞋腿_推荐_阿迪娜至尊_宣传CG定格帧_细跟版.png`（**修过鞋腿那张**）
  - 吸血鬼 ref＝`../CG定格帧_夜玫瑰/01_推荐_夜玫瑰至尊_宣传CG定格帧.png`
- `ref_types="元素参考,元素参考"` ＝ 只借角色，不当首尾帧驱动 ⇒ 运镜和动作由 seedance 发挥
- ⚠️ 用**在场景里的定格帧**当 ref 而不是白底立绘：一张同时锁住人+配色+画风+世界观调性

## Prompt 全文

```
A fierce Halloween-night duel between two women in a ruined moonlit courtyard. Cinematic vertical game CG, painterly game-art rendering, NOT bright toy-like plastic candy colours.

CHARACTERS - take both women exactly from the reference images, same faces, same outfits, same colours, same proportions:
- THE HUNTRESS (first reference): dark skin, long dark hair in a high ponytail, black-and-gold hunting outfit with a glowing crescent moon at the chest, purple-and-orange feathered cape, a large golden crescent scythe and a glowing pumpkin lantern. Tall and long-limbed, slim stiletto-heeled boots.
- THE VAMPIRE (second reference): pale skin, short black bob hair, silver filigree horn headpiece, a wide black blindfold mask with a crimson glow, black velvet high-collar gown with white lace at the throat and cuffs, a long black coat, and large spread bat wings with glowing deep red veins.

ACTION, one continuous shot, the camera stays with the HUNTRESS throughout:
It opens already mid-fight. The huntress sweeps her golden crescent scythe in a wide arc, its glowing trail cutting through the mist; the vampire sweeps backwards out of reach, her wings beating a storm of dark red petals into the air.
The vampire dives back down at her, wings driving the air; the huntress raises the scythe shaft to block, and her pumpkin lantern strikes off a burst of sparks.
The two cross past each other and land back to back, dust and mist rolling out around them.
The camera then pushes in to a CLOSE SHOT of the huntress, head and shoulders and upper body filling the frame, her scythe resting on her shoulder, her eyes turning to camera, and holds there, still.

LIGHTING: warm orange lantern light rims the huntress, cold silver-blue moonlight rims the vampire, and the warm and the cold collide along a vertical seam down the middle of the frame. Jack-o-lanterns glow low in the background, a full moon hangs above.

KEEP THE TWO DESIGNS STRICTLY SEPARATE: no gold or orange on the vampire, no wings and no horns on the huntress, no scythe or lantern for the vampire.
Do not add any new prop or accessory. Do not add extra people. No text, no letters, no words anywhere.
```

## 尺寸管理（交付 1080×1920）

1. 显式传 `aspect_ratio="9:16"`（auto 会抽风）
2. 出片**先 ffprobe 核实际尺寸** —— seedance 有按自己原生比例裁画面的前科（凌霜纪念卡案白跑两版）
3. 比例不对**不自己裁**（裁＝改构图），走官方 `video_reframe` 补
4. 统一 1080×1920 / H.264 / 30fps
5. ☠ **真进包压缩必须用 X3 官方 `client\Tools\VideoTools\compress_video.py`**，不能用 grfal 的 `video_compression`
   —— 它出 H.265，过不了仓库 `.githooks\video_policy.json` 的视频 gate

## 验收（抽帧目检，别只看数值）

- [ ] **结尾特写段的脸有没有糊** ← 这支最可能崩的地方
- [ ] 两套设计没串味：吸血鬼身上没有金橙／猎魔人没长出翼和角／吸血鬼没拿镰刀南瓜灯
- [ ] **没有凭空多出道具**（seedance 有过自作主张给角色加眼镜的前科，数值指标全绿也抓不到）
- [ ] 画面零文字／字母
- [ ] 尺寸正好 1080×1920，没有自己画的黑边（播放器 ScaleToFit 会补）


---

# v2（2026-09-16 重写）· task `generate_video_380e3608_1789552442`

v1 出片后 👤 判「**很生硬，应该更偏电影/游戏 CG 的感觉**」，并给了两条指令：
「**只参考角色就行，要白底的参考**」「**不要对峙当首帧驱动，没意思**」。

## ★ v1 为什么生硬（根因在 prompt，不在模型）

1. **prompt 写成了「发生了什么」，不是「怎么拍」** —— 全是事件描述（她横挥镰刀／她俯冲下来／镜头拉开），
   零景别、零焦段、零景深、零前景、零运动模糊、零光的戏。模型拿不到摄影指令就退回默认值：
   **平视 + 居中 + 全身 + 两人并排** ＝ 角色选择界面的构图，不是 CG。
2. ☠ **把立绘/定格帧的构图铁律错搬进了视频** —— 静帧验收要「全身入画、不裁脚、人物占画高八成」，
   **视频要的恰恰相反**：电影打斗靠裁切制造压迫感。这条不写破，模型就老实拍成舞台合影。

## v2 改了四处

| # | 改动 | 治什么 |
|---|---|---|
| 1 | ref 换**白底正面**两张（阿迪娜用**尾帧正面落定**不是侧后回眸；夜玫瑰用正面大展翼，均 1888×3344） | v1 用的是带场景的定格帧，脸只有 100-150px ⇒ 脸必飘 |
| 2 | prompt 显式写「参考图的白底不是场景，另建一个全新夜景」 | v1 两张 ref 各带一整套场景，被当素材吃进去，混出既不是南瓜田也不是教堂的四不像 |
| 3 | 整段重写成**镜头脚本**（4 个镜，每镜一个动作）：①贴地低角度大特写·镰刀带运动模糊扫过镜头 ②甩镜接过肩中景·吸血鬼逆月俯冲+镜头震 ③贴地横移跟拍·前景枯枝掠过·湿石反暖橙与冷银 ④慢推特写定格·背景全焦外 | 治「生硬」 |
| 4 | 显式解除全身约束：`It is CINEMA - cropping at the waist, shoulders or chest is expected and good. Do not keep them fully in frame.` | 同上第 2 条根因 |

**没做的**：不拿对峙静帧当首帧驱动（👤「没意思」）。所以身份只能靠 ref + prompt 锁，
元素参考是弱锁，v2 若脸仍飘，下一步是**加一张白底脸部特写当第三张 ref**，而不是回去用首帧驱动。

## v2 参数

```json
{
  "model": "seedance",
  "aspect_ratio": "9:16",
  "duration": 10,
  "ref_types": "元素参考,元素参考"
}
```

## v2 Prompt 全文

```
Cinematic game CG of a fierce Halloween-night duel, shot like a film trailer. Anamorphic widescreen feel in a vertical frame, shallow depth of field, volumetric moonlight, heavy atmosphere, painterly game-art rendering, NOT bright toy-like plastic candy colours.

CHARACTERS - the two reference images are CHARACTER SHEETS ONLY. Take the two women exactly as designed - same faces, same hair, same outfits, same props, same colours, same body proportions. THE PLAIN WHITE BACKGROUND OF THE REFERENCES IS NOT PART OF THE SCENE; build a completely new night environment around them.
- THE HUNTRESS (first reference): dark skin, long dark hair in a high ponytail, black-and-gold hunting outfit with a glowing crescent moon at the chest, purple-and-orange feathered cape, a large golden crescent scythe, a glowing pumpkin lantern, slim stiletto-heeled boots.
- THE VAMPIRE (second reference): pale skin, short black bob hair, silver filigree horn headpiece, a WIDE BLACK BLINDFOLD MASK over her eyes with a crimson glow (she must wear this mask in every single frame), black velvet high-collar gown with white lace at throat and cuffs, long black coat, large spread bat wings with glowing deep red veins.

SHOT LIST - one continuous take, it opens already mid-fight. Vary the shot size, never hold a flat full-body two-shot:

SHOT 1 - LOW ANGLE EXTREME CLOSE-UP, camera almost on the ground: the golden crescent scythe blade sweeps across the lens in a heavy motion blur, embers and ash blowing straight at the camera, focus on the blade edge while the pumpkin lanterns behind melt into huge warm orange bokeh.

SHOT 2 - WHIP PAN into an OVER-THE-SHOULDER MEDIUM SHOT: the camera snaps right, past the huntress's shoulder in the foreground, to reveal the vampire diving down from above, wings spread into a silhouette against the full moon, dark red petals torn up by the downdraft and rushing at the lens. The camera shakes on the impact.

SHOT 3 - LOW TRACKING SHOT skimming the wet stone ground as the two cross past each other, a bare black branch sweeping through the foreground, the wet stone reflecting one warm orange streak and one cold silver streak; they land back to back and the dust rolls outward.

SHOT 4 - SLOW PUSH IN to a TIGHT CLOSE-UP on the huntress's face, background completely dissolved into bokeh, the scythe blade half out of frame behind her shoulder, embers floating down in front of her, she turns her eyes to camera and the shot holds there, still.

It is CINEMA - cropping the characters at the waist, the shoulders or the chest is expected and good. Do not keep them fully in frame.

LIGHTING: warm orange firelight rims the huntress, cold silver-blue moonlight rims the vampire, strong rim light and deep shadow, god rays through the mist, a soft anamorphic flare off the lantern.

KEEP THE TWO DESIGNS STRICTLY SEPARATE: no gold or orange on the vampire, no wings and no horns on the huntress, no scythe or lantern for the vampire.
Do not add any new prop or accessory. Do not add extra people. No text, no letters, no words anywhere.
```

## 📌 流程订正（v1 的一个越位）

v1 我拿了 `CG定格帧\03_修鞋腿_推荐` 当 ref —— **那张当时还挂在「等制作人拍板」的清单里**（待定②）。
**未获批的图不能当下游锚图**，和「带已知偏差的图不能当锚」是同一条的两面。
v2 改用 `_FINAL_可落库` 里的白底件后，这支视频不再依赖待定② ⇒ 那个决策也就不卡视频了。


---

# 版本总账（接手先看这张，别从头读）

| 版 | task | 👤 的指令 | 结果 |
|---|---|---|---|
| v1 | `generate_video_9dabc226_1789551211` | 「出个10s的看看，不要参考首帧图，让 seedance 先发挥」→ 后改「把皮肤的设计给他参考」 | ❌ **生硬**（平视+居中+全身+并排）＋ 人不像（脸/发型变、眼罩多帧消失） |
| v2 | `generate_video_380e3608_1789552442` | 「很生硬，应该更偏电影/游戏 CG」「只参考角色就行，要白底的参考」「不要对峙当首帧驱动」 | ✅ **电影感成了**、夜玫瑰锁住了 ／ ❌ 没打起来（对手零反应）、后半段 5s 静止 |
| v3 | `generate_video_c456731d_1789553372` | 「可以接一个反应，然后后面切回阿迪娜的时候可以放一个大的远景慢慢拉进，定格」 | ✅ **真打起来了**（刃磕翼同框）、阿迪娜服装武器修好 ／ ❌ **表现力反而不如 v2**、大远景一帧没出现、眼罩退步成红眼 |
| v4 | `generate_video_cafb61cf_1789556124` | 「没前一个表现力强，可以说下重点主角还是猎魔人」 | ✅ 主角感回来、眼罩救回 ／ ❌ 结尾推到吸血鬼脸上 |
| v5 | `generate_video_77b8c048_1789558880` | （按 v4 复盘自改：配角降级剪影 + 结尾主体钉死） | ✅ 结尾抢回猎魔人、配角剪影 ／ ❌ **👤 判「不好」** |

## 🔴 👤 定版方向：**v2**（2026-09-16）
👤 原话：「我觉得不好，感觉是第二版好点」。**v5 出局，视频线的起点回到 v2。**
我按"要求达成度"排 v5 第一是错的 —— **要求逐条满足 ≠ 片子更好看**，详见 `_成片_主题A_v5剪影配角/_清单.md` 末尾。
重开视频线时：在 v2 上只动最小项（对手加反应但**保持完整出镜不要剪影**、尾部静止换成缓慢推进），
**不要**引入剪影化、**不要**改场景。

**四条硬规律已抽成通则**，写进 `~\.claude\skills\x3-media\references\video-model-routing.md` §7
（多角色 CG：表现力来自单人英雄镜／加一个动作就要砍一个动作／不写反应就不反应／prompt 越长识别符越被稀释）。
**做别的多角色 CG 先读那一节**，别只看本文件。

---

# v3 · 接反应 + 大远景收尾

参数（ref 同 v2，白底两张）：
```json
{
  "model": "seedance",
  "aspect_ratio": "9:16",
  "duration": 10,
  "ref_types": "元素参考,元素参考"
}
```
Prompt：
```
Cinematic game CG of a fierce Halloween-night duel, shot like a film trailer. Anamorphic widescreen feel in a vertical frame, shallow depth of field, volumetric moonlight, heavy atmosphere, painterly game-art rendering, NOT bright toy-like plastic candy colours.

CHARACTERS - the two reference images are CHARACTER SHEETS ONLY. Take the two women exactly as designed - same faces, same hair, same outfits, same props, same colours, same body proportions. THE PLAIN WHITE BACKGROUND OF THE REFERENCES IS NOT PART OF THE SCENE; build a completely new night environment around them.
- THE HUNTRESS (first reference): dark skin, long dark hair in a high ponytail, black-and-gold hunting outfit with a glowing crescent moon at the chest, THE PURPLE-AND-ORANGE FEATHERED SKIRT PANELS AND GOLD CHAINS OVER HER HIPS MUST STAY (she is never in a bare bodysuit), purple-and-orange feathered cape, gold filigree arm guards, a large GOLDEN CRESCENT SCYTHE with a long curved moon-shaped blade (it is a scythe, never a plain staff or club), a glowing pumpkin lantern, slim stiletto-heeled boots.
- THE VAMPIRE (second reference): pale skin, short black bob hair, silver filigree horn headpiece, a WIDE BLACK BLINDFOLD MASK over her eyes with a crimson glow (she wears this mask in every single frame), black velvet high-collar gown with white lace at throat and cuffs, silver fringed epaulettes and chains, long black coat, large spread bat wings with glowing deep red veins.

SHOT LIST - one continuous take, it opens already mid-fight. Vary the shot size, keep something moving at all times, never hold a flat full-body two-shot:

SHOT 1 - LOW ANGLE EXTREME CLOSE-UP, camera almost on the ground: the golden crescent scythe blade sweeps across the lens in a heavy motion blur, embers and ash blowing straight at the camera, focus on the blade edge while the pumpkin lanterns behind melt into huge warm orange bokeh.

SHOT 2 - WHIP PAN into a TWO SHOT that holds BOTH women in frame at once: the huntress drives the scythe in from the left and the vampire SNAPS ONE WING UP TO PARRY IT - the blade rings off the wing membrane in a burst of sparks, her head recoils back, her coat and the petals blown outward by the impact, and the camera shakes hard. This is the one moment both of them share the frame; make the blade and the wing clearly touch.

SHOT 3 - LOW TRACKING SHOT skimming the wet stone ground as the two cross past each other, a bare black branch sweeping through the foreground, the wet stone reflecting one warm orange streak and one cold silver streak.

SHOT 4 - CUT TO A WIDE ESTABLISHING SHOT: the huntress stands small and alone in the middle of a vast misty pumpkin field, bare trees and a huge full moon behind her, hundreds of lanterns glowing away into the distance. The camera then DOLLIES IN SLOWLY AND CONTINUOUSLY toward her across the whole rest of the shot, the mist parting and embers drifting past the lens, until she fills the frame from the waist up, her scythe resting on her shoulder; she lifts her eyes to camera and the movement settles to a stop on that frame.

It is CINEMA - cropping the characters at the waist, the shoulders or the chest is expected and good. Do not keep them fully in frame except in the wide establishing shot.

LIGHTING: warm orange firelight rims the huntress, cold silver-blue moonlight rims the vampire, strong rim light and deep shadow, god rays through the mist, a soft anamorphic flare off the lantern.

KEEP THE TWO DESIGNS STRICTLY SEPARATE: no gold or orange on the vampire, no wings and no horns on the huntress, no scythe or lantern for the vampire.
Do not add any new prop or accessory. Do not add extra people. No text, no letters, no words anywhere.
```
验收详见 `_成片_主题A_v3接反应/_清单.md`。

---

# v4 · 猎魔人是绝对主角（当前版）

改了四处：
1. **开头写死主次**：`THE HUNTRESS IS THE PROTAGONIST … The vampire appears in ONE beat only`，
   并显式禁止均等戏份与并排双人镜 —— 治 v3「表现力不如 v2」
2. **四镜砍成三拍**（删掉贴地横移错身那镜），并写死 `BEAT 3 (THE SECOND HALF OF THE WHOLE TAKE)`
   —— 治 v3 大远景被挤掉
3. **眼罩单拎成 CRITICAL 段** + 否定句 `She does NOT have glowing red eyes` —— 治 v3 眼罩退步
4. 保留 v3 证明有效的两句（裙片金链必须留 / 镰刀不是棍子）

参数：
```json
{
  "model": "seedance",
  "aspect_ratio": "9:16",
  "duration": 10,
  "ref_types": "元素参考,元素参考"
}
```
Prompt：
```
Cinematic game CG of a Halloween-night duel, shot like a film trailer. Anamorphic widescreen feel in a vertical frame, shallow depth of field, volumetric moonlight, strong rim light and deep shadow, heavy atmosphere, painterly game-art rendering, NOT bright toy-like plastic candy colours.

THE HUNTRESS IS THE PROTAGONIST. She carries this whole shot. The vampire is the opponent and appears in ONE beat only, to be struck at and to react. Do not give them equal screen time and do not hold flat side-by-side two shots of them standing together.

CHARACTERS - the two reference images are CHARACTER SHEETS ONLY. Take the two women exactly as designed - same faces, same hair, same outfits, same props, same colours, same body proportions. THE PLAIN WHITE BACKGROUND OF THE REFERENCES IS NOT PART OF THE SCENE; build a completely new night environment around them.
- THE HUNTRESS (first reference): dark skin, long dark hair in a high ponytail, black-and-gold hunting outfit with a glowing crescent moon at the chest, THE PURPLE-AND-ORANGE FEATHERED SKIRT PANELS AND GOLD CHAINS OVER HER HIPS MUST STAY, purple-and-orange feathered cape, gold filigree arm guards, a large GOLDEN CRESCENT SCYTHE with a long curved moon-shaped blade (it is a scythe, never a plain staff or club), a glowing pumpkin lantern, slim stiletto-heeled boots.
- THE VAMPIRE (second reference): pale skin, short black bob hair, silver filigree horn headpiece, black velvet high-collar gown with white lace at throat and cuffs, silver fringed epaulettes and chains, long black coat, large spread bat wings with glowing deep red veins.

CRITICAL FOR THE VAMPIRE: she wears a WIDE BLACK CLOTH MASK that covers her eyes like a blindfold, in every single frame. Her eyes are hidden behind that black mask. She does NOT have glowing red eyes. The mask is black fabric with only a faint crimson sheen.

SHOT LIST - one continuous take. Only three beats, so each one has room to play:

BEAT 1 (first quarter) - LOW ANGLE EXTREME CLOSE-UP, camera almost on the ground: the golden crescent scythe blade sweeps across the lens in a heavy motion blur, embers and ash blowing straight at the camera, focus on the blade edge while the pumpkin lanterns behind melt into huge warm orange bokeh. Then the camera tilts up to the huntress alone, low angle, lit from below by her lantern, backlit by the moon, as she drives forward with the scythe - a hero shot, she fills the frame.

BEAT 2 (one short beat only) - the blade lands: the vampire SNAPS ONE WING UP TO PARRY IT, the blade rings off the wing membrane in a burst of sparks, her head recoiling back, her coat blown outward. Keep this impact brief and let the camera shake, then move on. This is the vampire's only appearance.

BEAT 3 (THE SECOND HALF OF THE WHOLE TAKE, give it the most time) - CUT TO A VERY WIDE ESTABLISHING SHOT: the huntress stands small and alone in the middle of a vast misty pumpkin field, bare black trees and a huge full moon behind her, hundreds of lanterns glowing away into the distance, god rays through the fog. The camera DOLLIES IN SLOWLY AND CONTINUOUSLY toward her for the entire rest of the take, mist parting and embers drifting past the lens, gradually going from that tiny distant figure all the way to a close shot of her from the waist up, scythe resting on her shoulder. She lifts her eyes to camera and the movement settles to a stop on that frame. The vampire is NOT in this shot.

It is CINEMA - cropping the huntress at the waist, the shoulders or the chest is expected and good, except in the wide establishing shot where she is small and whole.

LIGHTING: warm orange firelight rims the huntress, cold silver-blue moonlight rims the vampire, god rays through the mist, a soft anamorphic flare off the lantern.

KEEP THE TWO DESIGNS STRICTLY SEPARATE: no gold or orange on the vampire, no wings and no horns on the huntress, no scythe or lantern for the vampire.
Do not add any new prop or accessory. Do not add extra people. No text, no letters, no words anywhere.
```
