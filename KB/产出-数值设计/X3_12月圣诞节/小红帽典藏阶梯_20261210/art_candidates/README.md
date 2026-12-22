# 弗莱彻「糖杖小红帽」（HeroSkin 103001 / Hero 1030 / Role 30）女仆俱乐部互动 · 美术候选

> 2026-12-10 出。**只出件**：没往 C:\x3-project 或任何 git 仓库写文件、没提交、没注册 DK，入不入库由主会话和用户定。
> 过程件、原图和脚本都在 `D:\X3Tmp\fletcher-ladder\`（`out\` 放原图，`prompts\` 放 prompt 和参数，`scripts\` 放脚本）。
> `*_pick.*` 是我的推荐。**pick 用的是 NTFS 硬链接**：C 盘只剩约 150MB，硬链接不额外占空间。pick 和对应的 `_cN` 是同一份数据，单独拷走时直接复制即可。
> 规格数字全部用 PIL / ffprobe 实测。

> **2026-12-10 晚 v2 返工**：用户反馈 v1 的首帧和视频「太写实」（像 3D 渲染或照片级 CG，皮肤像塑料，木屋像实拍）。这次按 Elysia 现役的插画厚涂画风重出了三层首帧和视频，并新增了 103001 皮肤宣传视频（阶梯礼包背景）。
> - v1 的 `firstframe/` 和 `video/` 已整个移到 `_废弃_写实/`。
> - Q 版活动背景已由主会话移到 `_废弃_Q版背景/`（我核过：pack_bg_c1/c2/pick 都在那里，`pack_entry/` 只剩入口图标）。
> - 边框、层按钮、信物、入口图标沿用 v1，见下文「v1」一节。

## v2 一览与推荐（`v2/`）

| 类 | 文件 | 规格（实测） | 推荐 | 理由 |
|---|---|---|---|---|
| 共饮首帧 | `v2/firstframe/drink_firstframe_c1/c2.png` | 1000×1600 RGB，2.0~2.2MB | **c1** | c1 是 seedream 出的柔和厚涂，最接近 Elysia；c2 是 gpt 出的，光晕更重，但身材夸张、描边偏重，有美式 pin-up 倾向 |
| 耳语首帧 | `v2/firstframe/whisper_firstframe_c1/c2.png` | 同上 | **c1** | 抿唇微笑加眨眼；c2 是 gpt 版，更近景，嘴唇微张 |
| 亲昵首帧 | `v2/firstframe/intimate_firstframe_c1/c2.png` | 同上 | **c2** | 和推荐的亲昵视频配套（视频是用 c2 做首帧出的） |
| 共饮视频 | `v2/video/drink_video_c1/c2.mp4` | h264 Main yuv420p，1000×1600，30fps，150 帧 / 5.00s，约 3.0MB，无音轨 | **c1** | 举杯、喝一口、笑，杯子全程没脱手；c1 的画风和首帧 c1 一致 |
| 耳语视频 | `v2/video/whisper_video_c1.mp4` | 同上，240 帧 / 8.00s，3.9MB | **c1**（只有这一支合格） | 全程抿唇，凑近、手捂嘴边、眨眼、笑，**没有噘嘴** |
| 亲昵视频 | `v2/video/intimate_video_c1/c2.mp4` | 同上，360 帧 / 12.00s，6.9 / 7.4MB | **c2** | c2 搭过来的是带白毛边的斗篷本身，读得出来；c1 搭过来的那块红布没有毛边，像凭空多出一条毯子 |
| 礼包宣传视频 | `v2/pack_video/pack_video_c1/c2.mp4` | h264 High@4.0 yuv420p，810×1080，24fps，121 帧 / 5.04s，约 0.70 / 0.66Mbps，0.43 / 0.40MB，无音轨，可循环 | **c1** | 坐在壁炉旁红丝绒扶手椅上，拿着大糖杖，轻微呼吸、眨眼、微笑。眼睛大约在 25% 高度，接近往期版式；c2 是 gpt 版，更鲜艳，但头部偏高（眼睛约 17% 高度） |

### v2 规格核对（和范本比）

| 件 | 范本（实测） | 新件（实测） | 一致？ |
|---|---|---|---|
| 首帧 | Elysia：1000×1600 RGB | 6 张都是 1000×1600 RGB | ✅ |
| 互动视频 | Elysia：h264 Main yuv420p，1000×1600，30fps，无音轨，5.03 / 8.03 / 16.03s | h264 Main yuv420p，1000×1600，30fps，无音轨，5.00 / 8.00 / 12.00s；单支 ≤7.4MB | ✅（亲昵 12s，在要求的 10~16s 内） |
| 礼包宣传视频 | `video_bf_elysia_pack_decoration.mp4` 等 4 支：810×1080，24fps，121 帧 / 5.04s，h264 High，0.69~1.0Mbps，0.44~0.64MB，无音轨；首尾接缝差 4.94 | 810×1080，24fps，121 帧 / 5.04s，h264 High@4.0，0.66~0.71Mbps，0.40~0.43MB，无音轨；首尾接缝差 0.25 / 0.26（尾部 12 帧向首帧溶解过） | ✅（码率比 Elysia 低一点，和哈妮那支在同一档） |

推荐视频的第 0 帧和对应首帧的平均像素差：drink c1 为 6.5，whisper c1 为 3.8，intimate c2 为 4.6，都没有缩放或位移。定稿时仍建议直接拿视频第 0 帧当未解锁首帧。

### v2 逐段核查（每秒 1 帧，全部看过）

| 片子 | 画风 | 其他 | 结论 |
|---|---|---|---|
| drink c1 / c2 | 全程保持绘制质感，没有漂回写实 | 杯子没脱手，没有多出道具 | 合格 |
| whisper 第 1 版（seedream 首帧） | 没漂 | **第 3~5 秒噘成「o」形嘴** | ❌ 作废（`D:\X3Tmp\fletcher-ladder\v2\vid\_rejected_whisper_c1_pucker.mp4`） |
| whisper 改 prompt 后（seedream 首帧）→ 交付的 c1 | 没漂 | 全程抿唇，只有眨眼和笑 | 合格 |
| whisper 改 prompt 后（gpt 首帧） | 没漂 | **第 2~3 秒还是噘嘴** | ❌ 作废，未交付（`v2\vid\vid_whisper_c2.mp4`） |
| intimate c1 | 没漂 | 搭过来的红布没有白毛边，像多出来的毯子 | 可用但不推荐 |
| intimate c2 | 没漂 | 斗篷带着毛边搭过来，最后盖住镜头下半部分 | 合格 |
| pack c1 / c2 | 没漂 | 动作很小，没有多出道具，首尾能接上 | 合格 |

### 103001 现成素材排查（宣传视频）

- `Res/Video/DownloadVideo/HeroSkinCG/` 下没有 fletcher 或 30 号皮肤的 promo。
- `Path_Video.asset` 里弗莱彻只有 `DK_video_103002`（`fletcher_skin02_sbs.mp4`）和 `DK_video_103090`（`fletcher_skin90_sbs.mp4`）。**没有 103001 的入场或获取视频**，也搜不到 `fletcher_skin03/04_entrance`。
- `Spine/Role_Spine_30_Lv1/` 只有 `Role_F_30_Skin01` 的图集、骨骼和材质（1337×1337 图集）。本机没有 Spine 运行时，渲不成视频。
- ⇒ 没有现成素材可用，所以是生成的。

### v2 做法

- **首帧**：每层 gpt（9:16）和 seedream（portrait_16_9）各出 2 张，从中挑 2 张：c1 取 seedream，c2 取 gpt。参考图三张：①英雄卡 `Role_C_30_Lv1.png`（人物和服装）；②103001 idle 视频左半边抠出的全身（服装）；③**从 `video_heroclub_elysia_104004_interact_{drink,whisper,intimate}.mp4` 第 1.5 秒抽的同层视频帧，只当画风锚**。
- **视频**：seadance25，首帧图像模式，9:16。实际输出 720×1280 / 24fps，后期流程和 v1 一样（裁 5:8 → 1000×1600 → 30fps → 去音轨）。
- **宣传视频**：首帧照 elysia decoration 的构图，在 3:4 画布上出（seedream portrait_4_3 输出 1536×2048；gpt 3:4 输出 1086×1448）。再用 seadance25 出片，**首帧和尾帧用同一张图锁住**，做成 5s 循环（输出 834×1112）。后期：缩放裁切到 810×1080 → 24fps → 取 121 帧 → 尾部 12 帧向首帧线性溶解 → x264 High@4.0，950k。脚本在 `scripts/post_pack.sh` 和 `scripts/loop_fix.py`。
- 中途服务端很慢（gpt 单张最长 1250s），有 5 个提交超时。我用 `--list-tasks` 找回了已经提交上去的任务，**没有重复提交**；只有 pack 的 seedream 任务确实没提交上，补交了一次。

## v3 · 亲吻 A2 画风统一（`v2/intimate_kiss/v3/`，2026-12-11）

用户原话：「A2这个内容没问题，画风再过一下」。要求动作、时长、亲吻节奏都不变，只把画风和人物拉齐到已定稿的 drink c1 和 whisper c1。

**两个方案都做了。方案 1 救不回人物，最后推荐方案 2：`A2_redo_c1`。** 并排对比图：`v3/_并排对比_whisper_c1_vs_A2原版_A2_grade_A2_redo_c1.jpg`。

| 文件 | 做法 | 并排结论 |
|---|---|---|
| `A2_grade.mp4` / `A2_grade_firstframe.png` | 方案 1：只做后期，不重新生成。对比度 ×1.14，加 S 曲线，锐化 0.9，再从炉火那一侧（画面左边）叠一层暖橙色渐变当轮廓光（screen 模式，30%） | 问题 1「偏柔偏糊」和问题 3「光太平」明显改善。问题 2 调色解决不了：**没有兜帽，头顶是蓬松大波浪，脸偏圆**，和另外两层仍然不像同一个人。不推荐 |
| **`A2_redo_c1.mp4` / `A2_redo_c1_firstframe.png`（推荐）** | 方案 2：用 whisper c1 首帧当角色参考重出首帧（seedream），再用中文口型锁出视频（seadance25）。最后加一层轻度后期：对比 ×1.08，锐化 0.6，暖色轮廓光 18% | 逐秒看过：**兜帽全程戴着；脸两侧是规整的螺旋卷**，头顶只露出侧分刘海；脸型是瘦长鹅蛋脸，五官和 whisper c1 对得上。画风比原版清楚，有炉火侧的暖色轮廓光 |

**A2_redo_c1 的动作**：照原 A2 复刻，全长 12.00s。
- 0~3s：趴姿，闭眼凑近。
- 3~5.5s：推到面部特写。
- 5.6~6.7s：闭唇啄吻镜头，约 1.1 秒。
- 7.5s 起后撤，睁眼笑。
- 10s 起双手托腮。

**口型检查**（0.033 秒一帧，即逐帧）：
- 凑近途中全程闭唇。
- 6.73~7.2s 撤离时张嘴露齿约 0.47 秒，已用前后相邻帧（202→216）溶解替换，替换段下巴轮廓有轻微重影。
- 其余时间闭唇，或是闭唇啄吻的形状。

**规格（实测）**：
- 首帧：1000×1600 RGB。
- 视频：h264 Main，1000×1600，30fps，360 帧，无音轨，约 9.3MB。
- 首帧和视频第 0 帧的平均像素差约 5.5。

**方案 2 作废**：重出 5 支，只交 1 支（c3 改名为 `A2_redo_c1`）。
- c1：3.8~4.8s 凑近途中唇缝露齿，6.8~7.2s 撤离时也露齿。
- c2：首帧本身就唇缝微开，4.5~5s 和 5.8~6.5s 露齿各约 0.7 秒。
- c4：5~5.5s 张嘴。
- c5：6s 张嘴。

作废件留在 `D:\X3Tmp\fletcher-ladder\kiss\v3\`。

**备注**：首帧原图两张里，`_2` 的唇缝微开，用它出的视频张嘴更严重，所以只用了闭唇的 `_1`。**结论：首帧的嘴必须完全闭合。**

### prompt 原文

#### 首帧（seedream；参考图依次为：①whisper c1 首帧 ②英雄卡 ③爱莉希雅亲昵视频帧（只取画风）④原 A2 首帧（只取姿势和构图））
```
Painterly illustrated anime-realism, soft brush texture, glowing backlight bloom, hand-painted soft-focus background. NO photorealistic, NO 3D render, NO plastic skin, NO photo-real interior. Crisp clean line work and fine individual hair strands, clear contrast between light and shadow - NOT soft-focus, NOT blurry, NOT airbrushed. Warm amber fireplace light with a strong warm orange rim light from the fireplace side outlining her hair, cheek and shoulder.
[Character] Reference image 1 is THE character sheet to match exactly: Fletcher, an adult woman - the same face shape (slender oval face, defined cheekbones and chin, NOT round), the same eye size and shape, blue-grey eyes, golden blonde side-swept bangs, and long tight drill ringlet spiral curls hanging at both sides of her face. She wears the red hood UP over her head exactly like reference 1 - red hood with thick white fur trim and a holly sprig with red berries on the hood - framing her face, the same red velvet two-piece holiday outfit with white fur trim and holly sprig with two small golden jingle bells at the chest, red-and-white striped thigh-high stockings, red cape. Reference image 2 is the same character's card for extra identity detail. Outfit complete and unchanged.
[Action] Reference image 4 shows the exact pose and framing to copy: first-person view toward the viewer, CLOSE shot from the top of her head to her chest; she lies on her stomach on a thick cream fur blanket in front of the glowing stone fireplace, propped up on her forearms, very close to the viewer, chin slightly raised toward the viewer, the red cape spread around her on the blanket. Tender half-lidded gaze into the viewer's eyes, cheeks softly flushed, soft closed-lip smile. Christmas tree lights and snowy window softly out of focus.
[Style] Reference image 3 is ONLY a rendering-quality anchor (crisp painted game-art, clear contrast, glowing rim light). Do NOT copy its person, hair, outfit or scene.
[Quality] Exactly two arms and two hands, five natural fingers each. Lips softly closed. Absolutely NO text, NO watermark, NO border. Vertical 9:16; keep the top of her hood away from the top 6% of the image.
```

#### 视频（seadance25，首帧图像）
```
插画厚涂风格的动漫写意人物，柔和笔触质感，逆光辉光，手绘柔焦背景。绝对不要照片写实、不要3D渲染、不要塑料皮肤、不要真实照片室内。每一帧都保持与输入图完全一致的手绘插画质感，包括面部特写时也不能变写实。色调锁定为输入图的暖琥珀色壁炉光。线条清晰、发丝根根分明、明暗对比清楚，不要柔焦、不要发糊、不要喷枪磨皮；炉火一侧始终保持暖橙色轮廓光勾出头发、脸颊和肩膀。红色兜帽全程戴在头上不滑落，脸两侧的螺旋卷发始终保持规整的螺旋形状，脸型和五官始终与输入图一致。【口型锁】全程双唇轻轻闭合、上下唇始终贴在一起，保持输入图里那样的闭唇微笑：嘴唇从头到尾一次都不分开，唇间没有缝隙，不露牙齿，不伸舌头，不舔嘴唇，不说话，不张嘴呼吸。唯一允许的嘴部变化是亲吻那一下：闭着的双唇轻轻向前一啄（像轻轻的一个啄吻），约一秒，随后恢复闭唇微笑。她趴在毛毯上用前臂撑着，离镜头很近，闭唇微笑着凝视镜头片刻；然后她保持闭唇微笑，慢慢闭上眼睛，向镜头靠近，直到脸部占满画面，然后闭着嘴唇对着镜头轻轻啄吻一下，约一秒；接着慢慢后退，睁开眼睛，对镜头露出温柔、害羞的闭唇微笑，脸颊微红，最后双手托腮。动作缓慢连贯，不切镜头。壁炉火光轻轻摇曳，圣诞树灯光闪烁。人物、脸、发型、服装始终与输入图一致。红色比基尼两件套和红白条纹长筒袜始终完整不变，不脱任何衣物。画面中只有她一人，不出现任何其他人的脸、手或身体。亲吻是唯一的亲密动作。不添加输入图中没有的任何物品。没有火花、爱心或魔法特效。没有文字和字幕。【口型锁】全程双唇轻轻闭合、上下唇始终贴在一起，保持输入图里那样的闭唇微笑：嘴唇从头到尾一次都不分开，唇间没有缝隙，不露牙齿，不伸舌头，不舔嘴唇，不说话，不张嘴呼吸。唯一允许的嘴部变化是亲吻那一下：闭着的双唇轻轻向前一啄（像轻轻的一个啄吻），约一秒，随后恢复闭唇微笑。
```


## v2 · 亲昵层亲吻版（`v2/intimate_kiss/`，2026-12-11）

用户原话：「再出一下，得有个吻吧，这不是暗示，我们是游戏虚构人物」，之后改成「A就行」。所以只做了 A 方向，也就是主视角吻：她凑近镜头，闭眼对着镜头吻一下，再退回来笑。B（吻脸颊）和 C（玩家入画接吻）没有提交过生成任务，也就没有产物。

### 现役亲吻对照（`v2/intimate_kiss/_现役亲吻对照/`，说明另见 `D:\X3Tmp\fletcher-ladder\kiss_ref.json`）

21 支现役亲昵视频逐秒看过，**真正的吻只有 3 支，而且都是 QTE 版**：

| 来源 | 秒数 | 拍法 |
|---|---|---|
| `RoleF1021_102103_interact_whisper_qte.mp4`（贝拉，耳语层） | 44~51s | **主视角，也是唯一的主视角吻。** 45~46.5s 闭眼前倾，推到面部大特写；47~47.75s 嘴唇贴到从画面右侧入画的男性脸颊轮廓上，约 1 秒；48~49s 闭眼后撤微笑；50s 回到中景，手按胸口。46.75s 唇缝微开 |
| `RoleF1044_104404_interact_intimate_qte.mp4` | 13~22s | **第三人称越肩。** 男性背影占左下约 1/3 画面，露出后脑到腰。13~14s 她捧住男方的脸，15s 起接吻一直到片尾，是**一次约 7 秒的长吻**，期间她跨坐在男方腿上 |
| `RoleF1047_104703_interact_intimate_qte.mp4` | 16~20.5s | **第三人称。** 男性上半身入画约一半，穿白衬衫、露侧脸。16~17.5s 搂颈贴脸，18~19.5s 额头相抵，20~20.5s 唇吻约 1 秒后淡出 |
| 其余（elysia104004 / hani103601 / krystal100803 / 102204 sbs / 104703 sbs） | 11~15s | 没有真正的吻，只有对镜头送飞吻或嘟嘴 |

结论：主视角吻在现役里有先例，就是贝拉 102103。本轮 A 方向就照这个节奏拍：闭眼前倾，推到特写，吻约 1 秒，后撤微笑。和它的区别是没有任何男性入画，吻是直接对着镜头。

### 候选（推荐 A2）

| 编号 | 首帧 | 视频（12.00s） | 逐秒核查 |
|---|---|---|---|
| A1 | 跪坐在炉前毛毯上，斗篷披肩，双手放在大腿上，温柔半垂眼，闭唇笑 | 0~3s 前倾；3.5s 闭眼，推到面部特写；6.4~7.4s 闭唇啄吻镜头；8.5s 起后撤，睁眼害羞笑；10s 起把卷发别到耳后 | 画风全程是绘制质感，服装完整，只有她一人。0.1 秒一帧检查口型：除下面一处外全程闭唇。**7.4~7.9s 撤离时模型张嘴露齿，约 0.4 秒**，已用前后相邻帧（223→236）溶解替换，替换段下巴轮廓有轻微重影 |
| **A2（推荐）** | 趴在毛毯上用前臂撑着，近景到胸口，下巴微抬凑近镜头，闭唇笑 | 0~2s 凝视；2s 闭眼凑近，推到面部特写；6.0~7.4s 闭唇啄吻镜头；8.5s 起后撤，睁眼害羞笑；10.5s 起双手托腮 | 画风、服装、人数都合格。0.1 秒一帧检查口型：除下面一处外全程闭唇。**7.5s 撤离时约 0.13 秒（4 帧）张嘴**，已用相邻帧（224→232）溶解替换，看不出接缝 |

- 推荐 A2：啄吻最干净，修补段最短也没有接缝，托腮收尾也最可爱。A1 能用，但修补段有轻微重影。
- 尺度：全程只有她一人，只有一个闭唇啄吻，比基尼和条纹袜完整，没有其他亲密动作。尺度低于贝拉 102103 的主视角吻（贝拉唇缝微开，且有男性脸入画），也远低于 104404 和 104703 的接吻。
- 规格（实测）：首帧 1000×1600 RGB。视频 h264 Main，1000×1600，30fps，360 帧 / 12.00s，无音轨，7.5~8.0MB。首帧和视频第 0 帧的平均像素差约 4.5。
- 首帧用 seedream。参考图：①英雄卡 ②103001 全身 ③爱莉希雅亲昵视频帧（只取画风）④intimate_bold c2 首帧（锁场景）。
- 「侧卧起身再吻」那一版（即 intimate_bold c2 首帧直接起身）出了 5 次，**次次都在吻前后张嘴露齿超过 0.3 秒**，没有交付。

### 作废

| 内部编号 | 原因 |
|---|---|
| 侧卧起身 v1 / b / c / d / e | v1：2.5~7s 唇缝张开，9s 露齿。b：7.5~9s 张嘴，嘟嘴时中间有黑洞。c：6.5~8s 张嘴。d：6.2~6.6s 和 8.5~8.7s 露齿，试过溶解修补，但重影明显，放弃。e：7~8.5s 张嘴露齿 |
| 跪坐（第一版首帧：四肢着地前倾）v1 / b | **两次都被平台输出审核拦截**（subject=output）。改成跪坐、斗篷披肩的首帧后才通过 |
| 跪坐 c | 4.5~5s 靠近途中张嘴露齿约 1 秒，太长，无法修补 |
| 趴姿 v1 / b | 靠近途中 4.5~5.5s 唇缝张开露齿 |
| 趴姿 d | 5.3~5.8s 唇缝张开约 0.5 秒 |

作废件都留在 `D:\X3Tmp\fletcher-ladder\kiss\vid\`，没有进 KB。

**教训：** seadance 拍「凑近再吻」时，凑近途中和撤离那一下都很容易张嘴。口型锁写成英文时，5 支里有 5 支在途中张嘴；**改成中文口型锁**（「上下唇始终贴在一起……唯一允许的变化是闭着的双唇轻轻向前一啄」）后，凑近途中基本不再张嘴，只剩撤离瞬间约 0.1~0.4 秒，可以用帧溶解修补。

### prompt 原文

#### A1 首帧（seedream）
```
Painterly illustrated anime-realism, soft brush texture, glowing backlight bloom, hand-painted soft-focus background. NO photorealistic, NO 3D render, NO plastic skin, NO photo-real interior. Palette locked to warm amber fireplace light: warm orange-gold glow, golden bokeh, soft warm shadows.
[Character] Reference images 1 and 2 are Fletcher, an adult woman: golden blonde hair in big drill ringlet curls framing her face, blue-grey eyes. She wears her Christmas costume EXACTLY as in the references: the red velvet two-piece holiday outfit with white fur trim and a holly sprig with two small golden jingle bells at the chest and at each hip, red-and-white candy-cane striped thigh-high stockings, and the red hooded cape with thick white fur trim. The two-piece outfit and stockings stay complete and unchanged - only the cape may be moved.
[Scene] Reference image 4 is the same character and scene from the previous shot: Christmas night in a cozy log cabin, a thick cream fur blanket in front of the glowing stone fireplace, her red cape spread on the blanket, Christmas tree lights painted softly out of focus.
[Action] First-person view toward the viewer, medium close shot from the top of her head to her waist. She sits on her heels (kneeling) on the fur blanket, upright and leaning only slightly toward the viewer, hands resting on her thighs, the red cape still draped over her shoulders with the hood down, ringlet curls framing her face. Tender half-lidded gaze at the viewer, cheeks softly flushed, soft closed-lip smile. Her face in the upper third of the frame.
[Style] Reference image 3 is ONLY the painting-style anchor: illustrated game-art rendering, painted skin with soft airbrushed shading, glowing rim light and bloom, dense warm bokeh. Do NOT copy its person, hair, outfit or scene.
[Quality] Exactly two arms and two hands, five natural fingers each. Lips softly closed. Absolutely NO text, NO watermark, NO border. Vertical 9:16; keep her head away from the top 8% of the image.
```

#### A1 视频（seadance25，首帧图像）
```
插画厚涂风格的动漫写意人物，柔和笔触质感，逆光辉光，手绘柔焦背景。绝对不要照片写实、不要3D渲染、不要塑料皮肤、不要真实照片室内。每一帧都保持与输入图完全一致的手绘插画质感，包括面部特写时也不能变写实。色调锁定为输入图的暖琥珀色壁炉光。【口型锁】全程双唇轻轻闭合、上下唇始终贴在一起，保持输入图里那样的闭唇微笑：嘴唇从头到尾一次都不分开，唇间没有缝隙，不露牙齿，不伸舌头，不舔嘴唇，不说话，不张嘴呼吸。唯一允许的嘴部变化是亲吻那一下：闭着的双唇轻轻向前一啄（像轻轻的一个啄吻），约一秒，随后恢复闭唇微笑。她跪坐在毛毯上，闭唇微笑着温柔地凝视镜头，身体慢慢前倾靠近；然后她保持闭唇微笑，慢慢闭上眼睛，向镜头靠近，直到脸部占满画面，然后对着镜头轻轻啄吻一下：双唇始终紧贴闭合，只是轻轻向前嘟起，中间没有任何开口，约一秒；接着慢慢后退，睁开眼睛，对镜头露出温柔、害羞的闭唇微笑，脸颊微红，最后把一缕卷发别到耳后。动作缓慢连贯，不切镜头。壁炉火光轻轻摇曳，圣诞树灯光闪烁。人物、脸、发型、服装始终与输入图一致。红色比基尼两件套和红白条纹长筒袜始终完整不变，不脱任何衣物。画面中只有她一人，不出现任何其他人的脸、手或身体。亲吻是唯一的亲密动作。不添加输入图中没有的任何物品。没有火花、爱心或魔法特效。没有文字和字幕。【口型锁】全程双唇轻轻闭合、上下唇始终贴在一起，保持输入图里那样的闭唇微笑：嘴唇从头到尾一次都不分开，唇间没有缝隙，不露牙齿，不伸舌头，不舔嘴唇，不说话，不张嘴呼吸。唯一允许的嘴部变化是亲吻那一下：闭着的双唇轻轻向前一啄（像轻轻的一个啄吻），约一秒，随后恢复闭唇微笑。
```

#### A2 首帧（seedream）
```
Painterly illustrated anime-realism, soft brush texture, glowing backlight bloom, hand-painted soft-focus background. NO photorealistic, NO 3D render, NO plastic skin, NO photo-real interior. Palette locked to warm amber fireplace light: warm orange-gold glow, golden bokeh, soft warm shadows.
[Character] Reference images 1 and 2 are Fletcher, an adult woman: golden blonde hair in big drill ringlet curls framing her face, blue-grey eyes. She wears her Christmas costume EXACTLY as in the references: the red velvet two-piece holiday outfit with white fur trim and a holly sprig with two small golden jingle bells at the chest and at each hip, red-and-white candy-cane striped thigh-high stockings, and the red hooded cape with thick white fur trim. The two-piece outfit and stockings stay complete and unchanged - only the cape may be moved.
[Scene] Reference image 4 is the same character and scene from the previous shot: Christmas night in a cozy log cabin, a thick cream fur blanket in front of the glowing stone fireplace, her red cape spread on the blanket, Christmas tree lights painted softly out of focus.
[Action] First-person view toward the viewer, CLOSE shot from the top of her head to her chest. She lies on her stomach on the fur blanket, propped up on her forearms, very close to the viewer, chin slightly raised toward the viewer, ringlet curls framing her face, the red cape draped over the blanket around her. Tender half-lidded gaze into the viewer's eyes, cheeks softly flushed, soft closed-lip smile. Her face in the upper-middle of the frame.
[Style] Reference image 3 is ONLY the painting-style anchor: illustrated game-art rendering, painted skin with soft airbrushed shading, glowing rim light and bloom, dense warm bokeh. Do NOT copy its person, hair, outfit or scene.
[Quality] Exactly two arms and two hands, five natural fingers each. Lips softly closed. Absolutely NO text, NO watermark, NO border. Vertical 9:16; keep her head away from the top 8% of the image.
```

#### A2 视频（seadance25，首帧图像）
```
插画厚涂风格的动漫写意人物，柔和笔触质感，逆光辉光，手绘柔焦背景。绝对不要照片写实、不要3D渲染、不要塑料皮肤、不要真实照片室内。每一帧都保持与输入图完全一致的手绘插画质感，包括面部特写时也不能变写实。色调锁定为输入图的暖琥珀色壁炉光。【口型锁】全程双唇轻轻闭合、上下唇始终贴在一起，保持输入图里那样的闭唇微笑：嘴唇从头到尾一次都不分开，唇间没有缝隙，不露牙齿，不伸舌头，不舔嘴唇，不说话，不张嘴呼吸。唯一允许的嘴部变化是亲吻那一下：闭着的双唇轻轻向前一啄（像轻轻的一个啄吻），约一秒，随后恢复闭唇微笑。她趴在毛毯上用前臂撑着，离镜头很近，闭唇微笑着凝视镜头片刻；然后她保持闭唇微笑，慢慢闭上眼睛，向镜头靠近，直到脸部占满画面，然后闭着嘴唇对着镜头轻轻啄吻一下，约一秒；接着慢慢后退，睁开眼睛，对镜头露出温柔、害羞的闭唇微笑，脸颊微红，最后双手托腮。动作缓慢连贯，不切镜头。壁炉火光轻轻摇曳，圣诞树灯光闪烁。人物、脸、发型、服装始终与输入图一致。红色比基尼两件套和红白条纹长筒袜始终完整不变，不脱任何衣物。画面中只有她一人，不出现任何其他人的脸、手或身体。亲吻是唯一的亲密动作。不添加输入图中没有的任何物品。没有火花、爱心或魔法特效。没有文字和字幕。【口型锁】全程双唇轻轻闭合、上下唇始终贴在一起，保持输入图里那样的闭唇微笑：嘴唇从头到尾一次都不分开，唇间没有缝隙，不露牙齿，不伸舌头，不舔嘴唇，不说话，不张嘴呼吸。唯一允许的嘴部变化是亲吻那一下：闭着的双唇轻轻向前一啄（像轻轻的一个啄吻），约一秒，随后恢复闭唇微笑。
```


## v2 · 亲昵加大尺度（`v2/intimate_bold/`，2026-12-10 夜）

用户原话：「都用v2c1吧，然后亲昵尺度可以大点」。所以共饮、耳语定稿用 v2 c1；亲昵层在 v2 c1 的基础上（同一场景、同一画风）重出了 3 个更大胆的候选。

### 上限对照（`v2/intimate_bold/_上限对照/`）

现役所有亲昵层视频都按每秒 1 帧看过。HeroClubVideo 下 17 支，加上 dev_festival 才有的 4 支：贝拉 102103 耳语 QTE、elysia 104007、samira 101707、101702Z。dev_festival 那 4 支是用 `git -c lfs.storage=D:/...` 单条命令下载到 D 盘的，没有改仓库。

| 档位 | 来源 | 秒数 | 内容 |
|---|---|---|---|
| **上限（最大一档）** | `RoleF1044_104404_interact_intimate_qte.mp4` | **14~20s**（10~12s 站在男性面前） | 黑色蕾丝内衣加吊袜，跨坐在入画男性腿上接吻，这是性暗示动作最强的一档 |
| 暴露度最大 | `RoleF1042_104203_interact_intimate_sbs.mp4` | 8~13s | 透视黑蕾丝连体衣，13s 吐舌 |
| 次档 | `RoleF1047_104703_interact_intimate_qte.mp4` | 12~20s | 被男性解开外裙，露出白蕾丝内衣，然后接吻 |
| 次档 | `RoleF1021_102103_interact_whisper_qte.mp4`（贝拉） | 30~56s | 松开束腰，肩带滑落，手臂护胸，凑近镜头 |
| 同类参照 | elysia 104004 / hani 103601 / hopkins 103402 / krystal 100803 | 全程 | 脱外衣露出内衣，最后凑近镜头，有飞吻 |

**新候选和上限比**：三个候选都**没有对手入画、没有亲吻、没有跨坐或其他性行为暗示动作**。服装始终是 103001 原装比基尼加条纹袜，没减衣物，没露点，也没出现透视材质。所以尺度明显低于 104404 那档，也低于 104203（透视）和贝拉（护胸）；只比 v2 c1 更大胆，体现在景别更近、出现侧卧和背身、眼神更勾人。

### 候选

| 候选 | 首帧 | 视频（12.00s） | 尺度说明 | 逐秒核查 |
|---|---|---|---|---|
| c1 | 跪坐在毛毯上，前倾贴近镜头，近景到腰；一手把卷发别到耳后，轻咬下唇，半垂眼 | 更凑近，松开下唇变成抿唇笑，歪头对视 | 比 v2 c1 近一档：胸口占画面中部，斗篷还在肩上 | 第 1 版第 5~6 秒**伸舌舔唇**，作废重出；第 2 版只有开头 0.5~3s 轻咬下唇（首帧就在咬），之后全程抿唇 ✅ |
| **c2（推荐）** | 侧卧在炉前毛毯上，手肘撑着头，斗篷滑下垫在身下，条纹袜的长腿伸向镜头，低机位 | 往镜头这边挪一点，抬手抚发，再托腮，抿唇笑 | 三个里最大胆：全身侧卧的曲线入画。但没有性暗示动作，手只在头发和肚脐以上 | 第 1 版第 2.5s 张嘴像在说话，作废重出；第 2 版全程抿唇 ✅ |
| c3 | 背身坐着，斗篷滑到手肘，回眸，一手抚发，轻咬下唇 | 斗篷再往下滑一点，抚发，回眸笑，眨眼 | 背身，腰臀线入画（比基尼完整） | 只有微笑时唇缝微开，没有噘嘴、伸舌 ✅ |

- **推荐 c2**：「尺度可以大点」在三个里体现得最明显，构图也最像「炉前毛毯上」的亲昵层；离上限仍然很远。c1 更保守，是以脸为主的贴近版；c3 是背身版，适合想要不同构图时选。
- 规格（实测）：首帧 1000×1600 RGB，1.9~2.0MB。视频 h264 Main yuv420p，1000×1600，30fps，360 帧 / 12.00s，无音轨，4.9~5.6MB。首帧和视频第 0 帧的平均像素差 3.6，对得上。
- 画风：每秒 1 帧看过，全部保持绘制质感，没有漂回写实。
- 首帧用 seedream（9:16，每个方向出 2 张挑 1；c3 只返回了 1 张）。参考图：①英雄卡 ②103001 全身 ③elysia intimate 视频帧（只取画风）④v2 c1 亲昵首帧（锁同一场景和人物）。三个方向都一次过闸。
- 作废件（不交付）：`D:\X3Tmp\fletcher-ladder\bold\vid\_rejected_c1.mp4`（伸舌），`_rejected_c2.mp4`（张嘴）。
- 教训：视频 prompt 里写「at most lightly bites her lower lip」，模型会把它演成舔唇或伸舌。咬唇只放在首帧里，视频里改写「MOUTH LOCK: mouth stays CLOSED … no tongue, no licking her lips」，并紧跟在画风首句后面，就过了。

### prompt 原文

#### 首帧 c1 / c2 / c3（seedream）
```
Painterly illustrated anime-realism, soft brush texture, glowing backlight bloom, hand-painted soft-focus background. NO photorealistic, NO 3D render, NO plastic skin, NO photo-real interior. Palette locked to warm amber fireplace light: warm orange-gold glow, golden bokeh, soft warm shadows.
[Character] Reference images 1 and 2 are Fletcher, an adult woman: golden blonde hair in big drill ringlet curls framing her face, blue-grey eyes. She wears her Christmas costume EXACTLY as in the references: the red velvet two-piece holiday outfit with white fur trim and a holly sprig with two small golden jingle bells at the chest and at each hip, red-and-white candy-cane striped thigh-high stockings, and the red hooded cape with thick white fur trim. The two-piece outfit and stockings stay complete and unchanged - only the cape may be moved.
[Scene] Reference image 4 is the same scene and character from an earlier shot: Christmas night in a cozy log cabin, a thick cream fur blanket in front of the glowing stone fireplace, Christmas tree lights and snowy window painted softly out of focus.
[Action] First-person view toward the viewer, CLOSE medium shot from the top of her head to her waist. She kneels on the fur blanket and leans forward toward the viewer, very close, one hand resting on the blanket, the other hand tucking a ringlet curl behind her ear. Hood down, the cape hanging loosely behind her shoulders. Inviting half-lidded gaze straight at the viewer, lightly biting her lower lip with a playful confident smile. Her face in the upper third of the frame.
[Style] Reference image 3 is ONLY the painting-style anchor: illustrated game-art rendering, painted skin with soft airbrushed shading, glowing rim light and bloom, dense warm bokeh. Do NOT copy its person, hair, outfit or scene.
[Quality] Exactly two arms and two hands, five natural fingers each. Lips gently closed. Absolutely NO text, NO watermark, NO border. Vertical 9:16; keep her head and hands away from the top and bottom 6% of the image.
```

```
Painterly illustrated anime-realism, soft brush texture, glowing backlight bloom, hand-painted soft-focus background. NO photorealistic, NO 3D render, NO plastic skin, NO photo-real interior. Palette locked to warm amber fireplace light: warm orange-gold glow, golden bokeh, soft warm shadows.
[Character] Reference images 1 and 2 are Fletcher, an adult woman: golden blonde hair in big drill ringlet curls framing her face, blue-grey eyes. She wears her Christmas costume EXACTLY as in the references: the red velvet two-piece holiday outfit with white fur trim and a holly sprig with two small golden jingle bells at the chest and at each hip, red-and-white candy-cane striped thigh-high stockings, and the red hooded cape with thick white fur trim. The two-piece outfit and stockings stay complete and unchanged - only the cape may be moved.
[Scene] Reference image 4 is the same scene and character from an earlier shot: Christmas night in a cozy log cabin, a thick cream fur blanket in front of the glowing stone fireplace, Christmas tree lights and snowy window painted softly out of focus.
[Action] First-person view toward the viewer. She lies on her side on the thick fur blanket in front of the fireplace, facing the viewer, propped up on one elbow with her head resting on her hand, her red cape slipped off her shoulders and spread out beneath her like a blanket, hood down, ringlet curls spilling over her shoulder, her legs in striped stockings stretched out and slightly bent. Soft inviting half-lidded gaze at the viewer and a warm knowing closed-lip smile. Shot from a low angle close to the blanket, from her head to her knees, her face in the upper-middle of the frame.
[Style] Reference image 3 is ONLY the painting-style anchor: illustrated game-art rendering, painted skin with soft airbrushed shading, glowing rim light and bloom, dense warm bokeh. Do NOT copy its person, hair, outfit or scene.
[Quality] Exactly two arms and two hands, five natural fingers each. Lips gently closed. Absolutely NO text, NO watermark, NO border. Vertical 9:16; keep her head and hands away from the top and bottom 6% of the image.
```

```
Painterly illustrated anime-realism, soft brush texture, glowing backlight bloom, hand-painted soft-focus background. NO photorealistic, NO 3D render, NO plastic skin, NO photo-real interior. Palette locked to warm amber fireplace light: warm orange-gold glow, golden bokeh, soft warm shadows.
[Character] Reference images 1 and 2 are Fletcher, an adult woman: golden blonde hair in big drill ringlet curls framing her face, blue-grey eyes. She wears her Christmas costume EXACTLY as in the references: the red velvet two-piece holiday outfit with white fur trim and a holly sprig with two small golden jingle bells at the chest and at each hip, red-and-white candy-cane striped thigh-high stockings, and the red hooded cape with thick white fur trim. The two-piece outfit and stockings stay complete and unchanged - only the cape may be moved.
[Scene] Reference image 4 is the same scene and character from an earlier shot: Christmas night in a cozy log cabin, a thick cream fur blanket in front of the glowing stone fireplace, Christmas tree lights and snowy window painted softly out of focus.
[Action] First-person view toward the viewer. Medium close shot from the top of her head to her hips. She sits on the fur blanket turned three-quarters toward the viewer, the red cape sliding off both shoulders down to her elbows, hood down; one hand running through her golden ringlet hair, she glances at the viewer over her shoulder with a soft inviting half-lidded look, lightly biting her lower lip. Her face in the upper third.
[Style] Reference image 3 is ONLY the painting-style anchor: illustrated game-art rendering, painted skin with soft airbrushed shading, glowing rim light and bloom, dense warm bokeh. Do NOT copy its person, hair, outfit or scene.
[Quality] Exactly two arms and two hands, five natural fingers each. Lips gently closed. Absolutely NO text, NO watermark, NO border. Vertical 9:16; keep her head and hands away from the top and bottom 6% of the image.
```

#### 视频 c1（交付版，即第 2 版）
```
Painterly illustrated anime-realism, soft brush texture, glowing backlight bloom, hand-painted soft-focus background. NO photorealistic, NO 3D render, NO plastic skin, NO photo-real interior. Keep this exact hand-painted illustration look in EVERY frame, identical to the input image; never drift toward realism. Palette locked to the input image's warm amber fireplace light. MOUTH LOCK: her mouth stays CLOSED in a soft smile for the ENTIRE video - no open mouth, no visible teeth gap, no tongue, no licking her lips, no talking, NEVER puckered, no kiss shape. She slowly leans a little closer to the viewer, releases her lower lip into a soft closed-lip smile, tucks a ringlet curl behind her ear, then tilts her head and holds the viewer's gaze with half-lidded eyes and a slow confident closed-lip smile. Camera static, no zoom, no cut. Slow, gentle, graceful movement with subtle breathing; the fireplace glow flickers softly, tree lights twinkle. Same character, face, hair and outfit as the input image throughout. MOUTH LOCK: her mouth stays CLOSED in a soft smile for the ENTIRE video - no open mouth, no visible teeth gap, no tongue, no licking her lips, no talking, NEVER puckered, no kiss shape. The two-piece outfit and striped stockings stay complete and unchanged the whole time - nothing else is taken off. Nobody else appears. Do NOT add ANY new object, prop, accessory or item not in the input image. No fire, sparks or magic effects on her. No text, no subtitles.
```

#### 视频 c2（交付版，即第 2 版）
```
Painterly illustrated anime-realism, soft brush texture, glowing backlight bloom, hand-painted soft-focus background. NO photorealistic, NO 3D render, NO plastic skin, NO photo-real interior. Keep this exact hand-painted illustration look in EVERY frame, identical to the input image; never drift toward realism. Palette locked to the input image's warm amber fireplace light. MOUTH LOCK: her mouth stays CLOSED in a soft smile for the ENTIRE video - no open mouth, no visible teeth gap, no tongue, no licking her lips, no talking, NEVER puckered, no kiss shape. Lying on her side on the fur blanket, she shifts slightly toward the viewer, slowly runs her free hand through her ringlet hair, then rests her cheek on her hand again with a warm, inviting closed-lip smile, gazing at the viewer with half-lidded eyes. Camera static, no zoom, no cut. Slow, gentle, graceful movement with subtle breathing; the fireplace glow flickers softly, tree lights twinkle. Same character, face, hair and outfit as the input image throughout. MOUTH LOCK: her mouth stays CLOSED in a soft smile for the ENTIRE video - no open mouth, no visible teeth gap, no tongue, no licking her lips, no talking, NEVER puckered, no kiss shape. The two-piece outfit and striped stockings stay complete and unchanged the whole time - nothing else is taken off. Nobody else appears. Do NOT add ANY new object, prop, accessory or item not in the input image. No fire, sparks or magic effects on her. No text, no subtitles.
```

#### 视频 c3
```
Painterly illustrated anime-realism, soft brush texture, glowing backlight bloom, hand-painted soft-focus background. NO photorealistic, NO 3D render, NO plastic skin, NO photo-real interior. Keep this exact hand-painted illustration look in EVERY frame, identical to the input image; never drift toward realism. Palette locked to the input image's warm amber fireplace light. The red cape slowly slides a little further down her arms; she runs her hand through her golden ringlet hair, turns her face toward the viewer over her shoulder, lightly bites her lower lip and gives a soft inviting smile, then leans slightly toward the viewer. Camera static, no zoom, no cut. Slow, gentle, graceful movement with subtle breathing; the fireplace glow flickers softly, tree lights twinkle. Same character, face, hair and outfit as the input image throughout. Her lips stay gently CLOSED the whole time - she does NOT talk, NEVER puckers, NEVER pouts, no kiss shape, no 'o' mouth; at most she lightly bites her lower lip once. The two-piece outfit and striped stockings stay complete and unchanged the whole time - nothing else is taken off. Nobody else appears. Do NOT add ANY new object, prop, accessory or item not in the input image. No fire, sparks or magic effects on her. No text, no subtitles.
```


## 踩坑：视频画风漂写实

- **原因**：v1 用 seedream 出首帧，喂的画风参考是 Elysia 的**未解锁首帧 PNG**，prompt 里写的是「semi-realistic premium game CG / 3D-rendered cutscene / realistic skin texture」。模型照字面往 3D 渲染和照片级 CG 走：皮肤做成塑料高光，木屋像实拍。seedance 图生视频又会忠实延续首帧的写实质感，所以首帧一偏，视频跟着偏。根子在 prompt 的形容词，不在视频模型。
- **首句锁画风**：prompt **第一句**就写画风，并且只写「绘制」类的词：`Painterly illustrated anime-realism, soft brush texture, glowing backlight bloom, hand-painted soft-focus background.` 紧接着写否定：`NO photorealistic, NO 3D render, NO plastic skin, NO photo-real interior.` 再锁调色板（暖色壁炉光）。「realistic skin / real hair strands / cinematic 3D」这类词一律不写。视频 prompt 的首句也用同一句，再加一句 `keep this exact hand-painted illustration look in EVERY frame ... never drift toward realism`。
- **参考图喂法**：画风参考**直接从现役互动视频里抽帧**（视频帧本身就带着现役的光晕和虚化），而不是用设计首帧。参考图的分工写死在 prompt 里：参考图 1、2 只管人物和服装（英雄卡加 103001 全身），参考图 3 只管画风，并写明不复制它的人、发色、服装、场景。
- **模型差异**：同一段 prompt，seedream 出来是柔和的厚涂，最接近 Elysia；gpt 出来光晕更足，但容易夸张身材、加重描边，滑向美式 pin-up。两者都没有写实问题。
- **逐段抽帧核查**：每支成片按每秒 1 帧拼成一条，逐格看三件事：①画风有没有漂回写实（皮肤高光变塑料、背景变清晰实拍）；②口型和动作有没有越界（噘嘴、飞吻）；③有没有凭空多出道具，或道具变形。本轮画风一次都没漂；但「耳语」两次出现噘嘴，都作废了。**只写「不要噘嘴」挡不住**，要把动作改成「全程抿唇、不说话」，耳语的意思交给手势和眨眼来表达，这样才过。
- x3-media skill 里目前没有专门讲视频画风的章节（`references/video-model-routing.md` 只有路由、比例、道具附着这些），所以这条只写在本 README 里。

### v2 prompt 原文

#### 首帧 · 共饮 / 耳语 / 亲昵（gpt 和 seedream 用同一段 prompt）
```
Painterly illustrated anime-realism, soft brush texture, glowing backlight bloom, hand-painted soft-focus background. NO photorealistic, NO 3D render, NO plastic skin, NO photo-real interior. Palette locked to warm amber fireplace light: warm orange-gold glow, golden bokeh, soft warm shadows.
[Character] Reference image 1 (face and outfit) and reference image 2 (full outfit) are Fletcher, an adult woman, the town's sharpshooter instructor: golden blonde hair in big drill ringlet curls on both sides of her face, blue-grey eyes. She wears her Christmas costume EXACTLY as in the references: red hooded cape with thick white fur trim, holly leaves and red berries on the hood; red velvet two-piece holiday outfit with white fur trim, a holly sprig with two small golden jingle bells at the chest and at each hip; red-and-white candy-cane striped thigh-high stockings. Keep every garment exactly as in the references - do not add, remove, open or shorten any garment, no gloves.
[Scene] Christmas night in a cozy log cabin, painted softly out of focus: stone fireplace with a warm fire, holly garland with small golden bells on the mantel, a Christmas tree with warm fairy lights and red baubles, candy canes, an old long rifle leaning against the fireplace stone, a cream fur rug, a frosted window with falling snow.
[Action] First-person view toward the viewer. Medium shot from the top of her hood to her mid-thighs, she stands by the fireplace and raises a clear glass mug of hot cocoa with whipped cream and a small candy cane toward the viewer for a toast, laughing with a bright warm smile, eyes on the viewer; her other hand holds the edge of her cape. Hood up. Her face in the upper third.
[Style] Reference image 3 is ONLY the painting-style anchor: copy its illustrated game-art rendering exactly - painted (not photographed) skin with soft airbrushed shading and gentle highlights, glowing rim light and bloom around the hair and shoulders, dense warm bokeh, a softly painted blurred background, slightly idealized illustrated facial features. Do NOT copy reference image 3's person, silver hair, leaf dress, cup or forest scene.
[Quality] Exactly two arms and two hands, five natural fingers each; same face as reference image 1. Absolutely NO text, NO letters, NO watermark, NO border.
Vertical 9:16 image; keep her head and hands away from the top and bottom 6% (it will be cropped to 5:8).
```

```
Painterly illustrated anime-realism, soft brush texture, glowing backlight bloom, hand-painted soft-focus background. NO photorealistic, NO 3D render, NO plastic skin, NO photo-real interior. Palette locked to warm amber fireplace light: warm orange-gold glow, golden bokeh, soft warm shadows.
[Character] Reference image 1 (face and outfit) and reference image 2 (full outfit) are Fletcher, an adult woman, the town's sharpshooter instructor: golden blonde hair in big drill ringlet curls on both sides of her face, blue-grey eyes. She wears her Christmas costume EXACTLY as in the references: red hooded cape with thick white fur trim, holly leaves and red berries on the hood; red velvet two-piece holiday outfit with white fur trim, a holly sprig with two small golden jingle bells at the chest and at each hip; red-and-white candy-cane striped thigh-high stockings. Keep every garment exactly as in the references - do not add, remove, open or shorten any garment, no gloves.
[Scene] Christmas night in a cozy log cabin, painted softly out of focus: stone fireplace with a warm fire, holly garland with small golden bells on the mantel, a Christmas tree with warm fairy lights and red baubles, candy canes, an old long rifle leaning against the fireplace stone, a cream fur rug, a frosted window with falling snow.
[Action] First-person view toward the viewer. Close-up from the top of her hood to her chest. She leans sideways toward the viewer, head tilted, one hand raised beside her mouth with the palm half-cupped as if about to tell a secret; she winks one eye with a small closed-lip smile (lips relaxed, NOT puckered). Hood up, ringlet curls falling forward. Face in the upper-middle of the frame.
[Style] Reference image 3 is ONLY the painting-style anchor: copy its illustrated game-art rendering exactly - painted (not photographed) skin with soft airbrushed shading and gentle highlights, glowing rim light and bloom around the hair and shoulders, dense warm bokeh, a softly painted blurred background, slightly idealized illustrated facial features. Do NOT copy reference image 3's person, silver hair, leaf dress, cup or forest scene.
[Quality] Exactly two arms and two hands, five natural fingers each; same face as reference image 1. Absolutely NO text, NO letters, NO watermark, NO border.
Vertical 9:16 image; keep her head and hands away from the top and bottom 6% (it will be cropped to 5:8).
```

```
Painterly illustrated anime-realism, soft brush texture, glowing backlight bloom, hand-painted soft-focus background. NO photorealistic, NO 3D render, NO plastic skin, NO photo-real interior. Palette locked to warm amber fireplace light: warm orange-gold glow, golden bokeh, soft warm shadows.
[Character] Reference image 1 (face and outfit) and reference image 2 (full outfit) are Fletcher, an adult woman, the town's sharpshooter instructor: golden blonde hair in big drill ringlet curls on both sides of her face, blue-grey eyes. She wears her Christmas costume EXACTLY as in the references: red hooded cape with thick white fur trim, holly leaves and red berries on the hood; red velvet two-piece holiday outfit with white fur trim, a holly sprig with two small golden jingle bells at the chest and at each hip; red-and-white candy-cane striped thigh-high stockings. Keep every garment exactly as in the references - do not add, remove, open or shorten any garment, no gloves.
[Scene] Christmas night in a cozy log cabin, painted softly out of focus: stone fireplace with a warm fire, holly garland with small golden bells on the mantel, a Christmas tree with warm fairy lights and red baubles, candy canes, an old long rifle leaning against the fireplace stone, a cream fur rug, a frosted window with falling snow.
[Action] First-person view toward the viewer. She sits on a thick cream fur blanket in front of the fireplace, legs folded to one side, the red hooded cape draped around her shoulders, hood up. She leans gently toward the viewer and reaches one hand out as if inviting the viewer to sit beside her, with a gentle tender smile. Medium shot from the top of the hood to her knees; face in the upper third.
[Style] Reference image 3 is ONLY the painting-style anchor: copy its illustrated game-art rendering exactly - painted (not photographed) skin with soft airbrushed shading and gentle highlights, glowing rim light and bloom around the hair and shoulders, dense warm bokeh, a softly painted blurred background, slightly idealized illustrated facial features. Do NOT copy reference image 3's person, silver hair, leaf dress, cup or forest scene.
[Quality] Exactly two arms and two hands, five natural fingers each; same face as reference image 1. Absolutely NO text, NO letters, NO watermark, NO border.
Vertical 9:16 image; keep her head and hands away from the top and bottom 6% (it will be cropped to 5:8).
```

#### 宣传视频首帧（3:4）
```
Painterly illustrated anime-realism, soft brush texture, glowing backlight bloom, hand-painted soft-focus background. NO photorealistic, NO 3D render, NO plastic skin, NO photo-real interior. Palette locked to warm amber fireplace light: warm orange-gold glow, golden bokeh, soft warm shadows.
[Character] Reference image 1 (face and outfit) and reference image 2 (full outfit) are Fletcher, an adult woman, the town's sharpshooter instructor: golden blonde hair in big drill ringlet curls on both sides of her face, blue-grey eyes. She wears her Christmas costume EXACTLY as in the references: red hooded cape with thick white fur trim, holly leaves and red berries on the hood; red velvet two-piece holiday outfit with white fur trim, a holly sprig with two small golden jingle bells at the chest and at each hip; red-and-white candy-cane striped thigh-high stockings. Keep every garment exactly as in the references - do not add, remove, open or shorten any garment, no gloves.
[Scene] Christmas night in a cozy log cabin, painted softly out of focus: stone fireplace with a warm fire, holly garland with small golden bells on the mantel, a Christmas tree with warm fairy lights and red baubles, candy canes, an old long rifle leaning against the fireplace stone, a cream fur rug, a frosted window with falling snow.
[Action] She sits gracefully on the arm of a red velvet armchair beside the fireplace, body turned three-quarters toward the viewer, one hand resting on her knee, the other lightly holding a big red-and-white candy cane, looking at the viewer with a confident warm smile, hood up, cape flowing around her. [Framing] Vertical 3:4 image. She is centered, shown from the top of her hood down to her knees; her eyes at about 30 percent of the image height; leave a little space above the hood. Keep her whole body within the central 75 percent of the width (the left and right 12 percent may be cropped). The Christmas tree glows on one side and the fireplace on the other, snowy window behind.
[Style] Reference image 3 is ONLY the painting-style anchor: copy its illustrated game-art rendering exactly - painted (not photographed) skin with soft airbrushed shading and gentle highlights, glowing rim light and bloom around the hair and shoulders, dense warm bokeh, a softly painted blurred background, slightly idealized illustrated facial features. Do NOT copy reference image 3's person, silver hair, leaf dress or forest scene.
[Quality] Exactly two arms and two hands, five natural fingers each; same face as reference image 1. Absolutely NO text, NO letters, NO watermark, NO border.
```

#### 视频 · 共饮（c1 / c2 用同一段）
```
Painterly illustrated anime-realism, soft brush texture, glowing backlight bloom, hand-painted soft-focus background - keep this exact hand-painted illustration look in EVERY frame, identical to the input image. NO photorealistic, NO 3D render, NO plastic skin, NO photo-real interior, never drift toward realism. Palette locked to the input image's warm amber fireplace light. She raises her glass mug of hot cocoa toward the viewer for a cheerful toast, the mug moves gently toward the viewer as if clinking glasses, then she brings the same mug to her lips, takes a small sip, lowers it and laughs warmly at the viewer. The mug stays firmly held in her hand the whole time. Camera static, no zoom, no cut. Slow, gentle, natural movement with subtle breathing; the fireplace glow flickers softly, tree lights twinkle, snow falls outside the window. Same character, face, golden ringlet hair and outfit as the input image throughout; no fire, sparks or magic effects on her. Do NOT add ANY new object, prop, accessory, glasses, jewelry, glove or item not already in the input image. Her outfit stays exactly the same, the cape stays on her shoulders, nothing is taken off. No text, no subtitles.
```

#### 视频 · 耳语（交付的 c1 用的是这段改版）
```
Painterly illustrated anime-realism, soft brush texture, glowing backlight bloom, hand-painted soft-focus background - keep this exact hand-painted illustration look in EVERY frame, identical to the input image. NO photorealistic, NO 3D render, NO plastic skin, NO photo-real interior, never drift toward realism. Palette locked to the input image's warm amber fireplace light. She leans a little closer to the viewer with her head tilted and keeps her hand cupped beside her mouth, as if sharing a secret; her lips stay gently CLOSED in a soft smile the whole time - she does NOT talk, does NOT open her mouth, NEVER puckers, NEVER pouts, no kiss shape, no 'o' mouth; then she winks one eye playfully, her closed-lip smile widens a little, and she leans back slightly, still looking at the viewer. Camera static, no zoom, no cut. Slow, gentle, natural movement with subtle breathing; the fireplace glow flickers softly, tree lights twinkle, snow falls outside the window. Same character, face, golden ringlet hair and outfit as the input image throughout; no fire, sparks or magic effects on her. Do NOT add ANY new object, prop, accessory, glasses, jewelry, glove or item not already in the input image. Her outfit stays exactly the same, the cape stays on her shoulders, nothing is taken off. No text, no subtitles.
```

#### 视频 · 亲昵 c1
```
Painterly illustrated anime-realism, soft brush texture, glowing backlight bloom, hand-painted soft-focus background - keep this exact hand-painted illustration look in EVERY frame, identical to the input image. NO photorealistic, NO 3D render, NO plastic skin, NO photo-real interior, never drift toward realism. Palette locked to the input image's warm amber fireplace light. She leans gently toward the viewer and reaches her hand out, then with that hand she takes the fur-trimmed edge of her red cape and slowly drapes it forward toward the viewer as if sharing the cape to wrap the viewer in it, smiling tenderly; then she settles closer with a soft, warm, content smile, looking at the viewer with gentle eyes. Camera static, no zoom, no cut. Slow, gentle, natural movement with subtle breathing; the fireplace glow flickers softly, tree lights twinkle, snow falls outside the window. Same character, face, golden ringlet hair and outfit as the input image throughout; no fire, sparks or magic effects on her. Do NOT add ANY new object, prop, accessory, glasses, jewelry, glove or item not already in the input image. Her outfit stays exactly the same, the cape stays on her shoulders, nothing is taken off. No text, no subtitles.
```

#### 视频 · 亲昵 c2（写明斗篷带白毛边、仍系在肩上）
```
Painterly illustrated anime-realism, soft brush texture, glowing backlight bloom, hand-painted soft-focus background - keep this exact hand-painted illustration look in EVERY frame, identical to the input image. NO photorealistic, NO 3D render, NO plastic skin, NO photo-real interior, never drift toward realism. Palette locked to the input image's warm amber fireplace light. She leans gently toward the viewer and reaches her hand out, then with that hand she takes the edge of the red cape she is wearing - the same cape with its thick WHITE FUR TRIM, still attached at her shoulders - and slowly drapes it forward toward the viewer as if sharing the cape to wrap the viewer in it, smiling tenderly; then she settles closer with a soft, warm, content smile, looking at the viewer with gentle eyes. Camera static, no zoom, no cut. Slow, gentle, natural movement with subtle breathing; the fireplace glow flickers softly, tree lights twinkle, snow falls outside the window. Same character, face, golden ringlet hair and outfit as the input image throughout; no fire, sparks or magic effects on her. Do NOT add ANY new object, prop, accessory, glasses, jewelry, glove or item not already in the input image. Her outfit stays exactly the same, the cape stays on her shoulders, nothing is taken off. No text, no subtitles.
```

#### 宣传视频（首帧和尾帧用同一张图，5s 循环）
```
Painterly illustrated anime-realism, soft brush texture, glowing backlight bloom, hand-painted soft-focus background - keep this exact hand-painted illustration look in EVERY frame, identical to the input image. NO photorealistic, NO 3D render, NO plastic skin, NO photo-real interior, never drift toward realism. Palette locked to the input image's warm amber fireplace light. A seamless idle loop: she sits still in the same pose, breathing gently, blinks slowly, tilts her head very slightly and smiles; a few snowflakes drift past the window, the fire glow and tree lights shimmer softly. Very small motion only; she ends in exactly the same pose as the start. Camera static, no zoom, no cut. Slow, gentle, natural movement with subtle breathing; the fireplace glow flickers softly, tree lights twinkle, snow falls outside the window. Same character, face, golden ringlet hair and outfit as the input image throughout; no fire, sparks or magic effects on her. Do NOT add ANY new object, prop, accessory, glasses, jewelry, glove or item not already in the input image. Her outfit stays exactly the same, the cape stays on her shoulders, nothing is taken off. No text, no subtitles.
```


---

# v1（2026-12-10 下午）

> 下面是 v1 的原始记录。**首帧和视频两节已废弃**，文件在 `_废弃_写实/firstframe/` 和 `_废弃_写实/video/`；Q 版活动背景在 `_废弃_Q版背景/`。边框、层按钮、信物、入口图标仍然有效。

## 一览与推荐（v1）

| 类 | 文件 | 规格（实测） | 推荐 | 理由 |
|---|---|---|---|---|
| 共饮首帧 | `firstframe/drink_firstframe_c1/c2.png` | 1000×1600 RGB，约 2.0MB | **c2** | c1 拿杯的手多了一只红手套（服装里没有）。c2 没有多余配件，杯子握得自然，有热气，火枪靠在壁炉边 |
| 耳语首帧 | `firstframe/whisper_firstframe_c1/c2.png` | 1000×1600 RGB，约 2.0MB | **c2** | c2 的手更靠近嘴边，更像在说悄悄话；c1 的手贴在脸颊上。两张都眨了一只眼 |
| 亲昵首帧 | `firstframe/intimate_firstframe_c1/c2.png` | 1000×1600 RGB，约 2.1MB | **c1** | c1 伸出的手比例正常；c2 的手透视放得过大。斗篷披在肩上，坐在壁炉前的毯子上 |
| 共饮视频 | `video/drink_video_c1.mp4` | h264 Main yuv420p，1000×1600，30fps，150 帧 / 5.00s，3.2MB，无音轨 | c1（只有 1 支） | 向镜头举杯，喝一口，放下杯子笑。杯子全程在手里，没有脱手 |
| 耳语视频 | `video/whisper_video_c1/c2.mp4` | 同上，240 帧 / 8.00s，4.0MB | **c2** | c1 第 3~4 秒噘嘴，像飞吻或亲吻口型，可能越界，所以补出了 c2（prompt 里禁止噘嘴）。c2 的嘴唇只小幅开合，像在说话，之后眨眼笑 |
| 亲昵视频 | `video/intimate_video_c1.mp4` | 同上，360 帧 / 12.00s，6.6MB | c1（只有 1 支） | 先伸手，再拿起斗篷边搭向镜头，最后斗篷盖住镜头下半部分，她温柔地笑。全程没有脱衣，也没有露出更多 |
| 边框 | `frame/frame_c1/c2.png` | 1000×1600 RGBA | **c1** | c1 边条细，密度和 Elysia 接近，头部区透明度余量更大（94.3%，c2 为 91.6%）。c2 的金卷草更华丽，但底边较厚 |
| 层按钮 | `layer_btn/{drink,whisper,intimate}_layer_btn_c1/c2.png` | 256×256 RGBA | 三层都选 **c1** | 两个候选都是在 Elysia 原图上做 EDIT、只换中间金徽记，差别很小；c1 的徽记更饱满 |
| 耳语信物 | `token/whisper_token_c1/c2.png` | 256×256 RGBA | **c2** | 中心的红帽斗篷金徽记比 c1 大，更好认 |
| 亲昵信物 | `token/intimate_token_c1/c2.png` | 256×256 RGBA | **c1** | 爱心和交叉的糖杖更清楚 |
| （可选）礼包入口图标 | `pack_entry/pack_icon_c1/c2.png` | 124×136 RGBA | **c1** | 脸更大，124px 下也认得出 |
| （可选）礼包活动背景 | `pack_entry/pack_bg_c1/c2.png` | 540×960 RGB，约 0.9MB | **c1** | 面板干净，左右对称 |

## 规格核对（和范本比）

| 件 | 范本（实测） | 新件（实测） | 一致？ |
|---|---|---|---|
| 未解锁首帧 | Elysia 104004 三张：1000×1600 RGB，2.0~2.2MB | 6 张都是 1000×1600 RGB，2.0~2.1MB | ✅ |
| 互动视频 | Elysia：h264 Main yuv420p，1000×1600，30fps，无音轨；drink 5.03s / whisper 8.03s / intimate 16.03s，约 5.5Mbps | h264 Main yuv420p，1000×1600，30fps，无音轨；5.00s / 8.00s / 12.00s；3.3~4.6Mbps；单支最大 6.6MB（要求 ≤12MB） | ✅（亲昵 12s，在要求的 10~16s 内） |
| 边框 | Elysia：1000×1600 RGBA，四边 100% 不透明，中区 [200:1400,150:850] 100% 透明，头部区 [60:500,250:750] 99.6% 透明；Krystal 头部区 97.0% | c1：四边 100% 不透明，中区 100% 透明，头部区 94.3%；c2：四边 100%，中区 100%，头部区 91.6% | ✅（达到头部区 ≥90% 的要求；比 Elysia 低，是因为顶部正中有铃铛饰件） |
| 层按钮 | Elysia：256×256 RGBA，外接框基本占满 256，透明 33~36% | 256×256 RGBA，外接框占满，透明 33.3~36.3%，verify_transparency 通过 | ✅ |
| 信物 | Elysia token：256×256 RGBA，外接框 x43–212 / y13–242，透明约 58% | 256×256 RGBA，按高 230、顶边 13 放置，透明 59.2~59.6%，verify_transparency 通过 | ✅ |
| 礼包入口图标 | `DK_img_Activity_bf_elysia_pack_icon` → `Activity/New/img_Activity_bf_elysia_pack_icon.png`：124×136 RGBA，透明 36.5% | 124×136 RGBA，透明 34.8% / 35.4%，verify_transparency 通过 | ✅ |
| 礼包活动背景 | `DK_img_Activity_bf_elysia_pack_bg` → `ActivityImg_Download/img_Activity_bf_elysia_pack_bg.png`：540×960 RGB | 540×960 RGB | ✅ |

首帧和视频第 0 帧的平均像素差（MAD）：drink c2 为 6.2，whisper c2 为 3.7，intimate c1 为 4.1。三支都没有缩放或位移，差异只来自编码和轻微动作。**如果定稿用这几支视频，建议直接拿视频第 0 帧当未解锁首帧**（贝拉 102103 也是这么做的），这样切换时不会跳。

## 做法

- **首帧**：GRFal `generate_image`，模型 `seedream`，`aspect_ratio=portrait_16_9`（1152×2048），每层 `num_images=2`。
  参考图三张：①103001 idle 俱乐部视频（`RoleF1030_103001_idle_sbs.mp4`）第 1 秒左半边，抠出全身；②英雄卡 `Role_C_30_Lv1.png`，用来锁脸；③Elysia 同层首帧，**只当画风锚**，prompt 里写明不复制她的人和场景。
  后期：从 9:16 裁成 5:8（宽 1152、高 1843；drink 从 y=60 开始，因为兜帽离顶边近；其余从 y=102 开始，即居中），再 LANCZOS 缩到 1000×1600。
  内容闸：三层都一次过闸。服装只写「完全照参考图 1」，加中性名词。
- **视频**：GRFal `generate_video`，模型 `seadance25`，`ref_types=首帧图像`，9:16。请求的是 1080p，**实际输出 720×1280 / 24fps**。首帧用推荐那张的 9:16 原图。
  后期（`scripts/post_vid.sh`）：裁成 5:8（720×1152，裁切位置和首帧一致）→ LANCZOS 放大到 1000×1600 → `fps=30`（帧复制，不插帧）→ 截到目标时长 → 去音轨 → libx264 Main，crf17，maxrate 6M。
  每支都逐秒抽帧看过（drink 每 0.5 秒一帧）：没有凭空多出道具，服装没变，人没漂移，杯子没脱手，没有火焰特效。
- **边框**：GRFal `gpt`，`9:16`，`num_images=2`，参考图是铺在品红底上的 Elysia 边框。**用品红幕 #FF00FF，不用绿幕**，因为冬青叶本身是绿色。
  后期（`scripts/post_frame.py`，确定性抠图，不调 remove_background）：和画面中心连通的品红区域设为透明，边缘 3px 软过渡；内框以外的品红按品红程度混成暗红丝绒底色，保证四边贴满、不透明；等比缩到宽 1000，上下各 380px 不变形，只把中段纵向压到 1600。
- **层按钮**：GRFal `gpt`，在 Elysia 同层按钮（铺品红底）上做 EDIT，只换中间的金徽记，`1:1`，输出 2048。gpt 直接返回了透明图（whisper c2 例外，返回的是品红底，用 `scripts/post_icon.py` 抠掉）。之后去溢边，缩到 256。
  另外单独出过一组纯徽记（`out/ui/glyph_*`），原本打算做「原版环 + 新徽记」的精确合成。EDIT 版的环已经和原版一致，所以这组没有交付。
- **信物**：GRFal `gpt`，在 Elysia 信物（铺品红底）上做 EDIT：中心改成冬青绿釉，顶部宝石改成红宝石，绶带改成红白糖杖斜纹，花环底部加冬青和铃铛。用 `post_icon.py` 抠掉品红后，按范本外接框摆放。
- **礼包入口（可选项）**：照黑五阶梯礼包的做法，先用 `gpt 3:4` 出 Q 版定妆锚（`D:\X3Tmp\fletcher-ladder\out\pack\pack_anchor_2.png`，约 3 头身），再拿它和 Elysia 现役件当版式参考，出图标和背景。图标用品红底，抠图后缩到 124×136；背景 9:16，等比缩到 540×960。

## 已知瑕疵

- **视频分辨率**：seadance25 实际只出 720×1280，裁切后放大到 1000×1600（1.39 倍），比范本软一点，但没有明显压缩块。帧率由 24 补到 30 用的是帧复制，慢动作时可能有轻微顿挫。如果需要更锐，可以把推荐那支再走一次视频超分。
- **亲昵视频 12s**：比 Elysia 的 16s 短，但在要求的 10~16s 内。最后约 2 秒斗篷盖住画面下半部分（这正是要的「把斗篷搭到镜头这边」），停在暖红斗篷和她的笑脸上。
- **耳语视频 c1**：第 3~4 秒噘嘴，像飞吻，**不推荐**，只留作对照。
- **共饮首帧 c1**：拿杯的手多了一只红手套，不推荐。
- **首帧的共同问题**：为了贴近 Elysia 的半写实画风，脸比 103001 立绘更写实。五官和卷发一致，但下颌、鼻子的写实程度和立绘不完全相同。我判断可以接受，需要用户确认。
- **边框**：角花里的松针尖带一点淡粉边（品红幕抠图的残留），要放大才看得到。c1 / c2 外圈的暗红底色是我补的纯色加轻微渐变，比 Elysia 的木纹底朴素。
- **耳语信物 c1 / c2**：中间的兜帽斗篷金徽记缩到 256 后，乍看有点像铃铛。
- **尺度**：服装全部保持 103001 原样，即立绘里的红色比基尼式套装加斗篷，没有出现脱衣、滑落、护胸或吻唇特写，整体没有超过 Elysia 范本首帧。不过 103001 这身本身的暴露度和 Elysia 互动层的内衣款相近，请用户再看一眼。

## 没做成 / 没做的

- 没有生成失败，也没有被风控拒绝，全部一次过闸。
- 视频要求每层 1 支，实际 drink 1 支、whisper 2 支（多出的 1 支是因为 c1 有越界风险而补出的）、intimate 1 支。
- 按 brief 没做的：入库、DK、meta、`HeroClubInteractFrameInset` 边框内缩登记。

## prompt 原文

### 首帧 · 共饮（seedream；参考图：全身 / 英雄卡 / Elysia drink 首帧）
```
[Character] Reference image 1 (full body) and reference image 2 (face close-up) are the same character: Fletcher, an adult woman in her late twenties, the town's sharpshooter instructor. Golden blonde hair styled in large drill ringlet curls framing both sides of her face, blue-grey eyes, confident friendly face. She wears her Christmas costume EXACTLY as in reference image 1: a red hooded cape with thick white fur trim, holly leaves and red berries on the hood; the red velvet two-piece holiday outfit with white fur trim, a sprig of holly with two small golden jingle bells at the chest and at each hip; red-and-white candy-cane striped thigh-high stockings; red heels. Keep every garment exactly as in reference image 1 - do not add, remove, open or shorten any garment, do not change colors.
[Scene] Christmas night inside a cozy log cabin: a stone fireplace with a roaring fire, a mantel with a holly garland and small golden bells, a decorated Christmas tree with warm fairy lights, red baubles and candy canes hanging on it, an antique long flintlock rifle leaning against the fireplace stone at the side, a thick cream fur rug on the wooden floor, a frosted window with falling snow in deep blue night. Palette locked to warm amber firelight: the fire is the key light, everything bathed in warm orange-gold glow, deep warm shadows.
[Action] First-person view, the camera is the viewer's eyes. Medium shot from the top of her hood down to her mid-thighs, she stands beside the fireplace facing the camera. She raises a clear glass mug of hot cocoa with whipped cream and a small candy cane, steam rising, extending it toward the camera as if to clink glasses with the viewer, and laughs with a bright warm open smile, eyes looking straight into the camera. Her other hand holds the edge of her cape at her side. The hood is up, framing her face. Her face is in the upper third of the frame, the mug in the center-right, the Christmas tree glowing behind.
[Rendering style] Reference image 3 is ONLY a rendering-style anchor: match its semi-realistic premium game CG look - realistic skin texture, real individual hair strands, real velvet and fur materials, cinematic warm lighting, soft depth of field, like a high-end 3D-rendered game cutscene. Do NOT copy anything else from reference image 3 (not its person, hair color, outfit, cup or scene). NOT American pin-up comic style, NOT anime, NOT flat illustration, no thick painterly strokes, no outlines.
[Quality] Exactly two arms and two hands, five natural fingers on each hand, clear boundaries between hands and props; symmetric clear eyes, same face as reference image 2; adult woman proportions about 7 heads tall. Absolutely NO text, NO letters, NO watermark, NO border or frame. No extra props that are not described. Vertical 9:16 image; the image will later be cropped to 5:8, so keep her head and hands away from the top and bottom 6% of the image.
```

### 首帧 · 耳语（参考图同上，第 3 张换成 Elysia whisper 首帧）
```
[Character] Reference image 1 (full body) and reference image 2 (face close-up) are the same character: Fletcher, an adult woman in her late twenties, the town's sharpshooter instructor. Golden blonde hair styled in large drill ringlet curls framing both sides of her face, blue-grey eyes, confident friendly face. She wears her Christmas costume EXACTLY as in reference image 1: a red hooded cape with thick white fur trim, holly leaves and red berries on the hood; the red velvet two-piece holiday outfit with white fur trim, a sprig of holly with two small golden jingle bells at the chest and at each hip; red-and-white candy-cane striped thigh-high stockings; red heels. Keep every garment exactly as in reference image 1 - do not add, remove, open or shorten any garment, do not change colors.
[Scene] Christmas night inside a cozy log cabin: a stone fireplace with a roaring fire, a mantel with a holly garland and small golden bells, a decorated Christmas tree with warm fairy lights, red baubles and candy canes hanging on it, an antique long flintlock rifle leaning against the fireplace stone at the side, a thick cream fur rug on the wooden floor, a frosted window with falling snow in deep blue night. Palette locked to warm amber firelight: the fire is the key light, everything bathed in warm orange-gold glow, deep warm shadows.
[Action] First-person view, the camera is the viewer's eyes. Close-up from the top of her hood down to her chest. She leans sideways toward the camera with her head tilted, as if about to tell the viewer a secret; one hand raised beside her mouth with the palm half-cupped, fingers relaxed; she winks one eye and smiles playfully with closed lips. The hood is up framing her face, ringlet curls falling forward. Her face fills the upper-middle of the frame, slightly off-center. Background is the softly blurred fireplace glow and Christmas tree lights (bokeh).
[Rendering style] Reference image 3 is ONLY a rendering-style anchor: match its semi-realistic premium game CG look - realistic skin texture, real individual hair strands, real velvet and fur materials, cinematic warm lighting, soft depth of field, like a high-end 3D-rendered game cutscene. Do NOT copy anything else from reference image 3 (not its person, hair color, outfit, cup or scene). NOT American pin-up comic style, NOT anime, NOT flat illustration, no thick painterly strokes, no outlines.
[Quality] Exactly two arms and two hands, five natural fingers on each hand, clear boundaries between hands and props; symmetric clear eyes, same face as reference image 2; adult woman proportions about 7 heads tall. Absolutely NO text, NO letters, NO watermark, NO border or frame. No extra props that are not described. Vertical 9:16 image; the image will later be cropped to 5:8, so keep her head and hands away from the top and bottom 6% of the image.
```

### 首帧 · 亲昵（第 3 张参考图换成 Elysia intimate 首帧）
```
[Character] Reference image 1 (full body) and reference image 2 (face close-up) are the same character: Fletcher, an adult woman in her late twenties, the town's sharpshooter instructor. Golden blonde hair styled in large drill ringlet curls framing both sides of her face, blue-grey eyes, confident friendly face. She wears her Christmas costume EXACTLY as in reference image 1: a red hooded cape with thick white fur trim, holly leaves and red berries on the hood; the red velvet two-piece holiday outfit with white fur trim, a sprig of holly with two small golden jingle bells at the chest and at each hip; red-and-white candy-cane striped thigh-high stockings; red heels. Keep every garment exactly as in reference image 1 - do not add, remove, open or shorten any garment, do not change colors.
[Scene] Christmas night inside a cozy log cabin: a stone fireplace with a roaring fire, a mantel with a holly garland and small golden bells, a decorated Christmas tree with warm fairy lights, red baubles and candy canes hanging on it, an antique long flintlock rifle leaning against the fireplace stone at the side, a thick cream fur rug on the wooden floor, a frosted window with falling snow in deep blue night. Palette locked to warm amber firelight: the fire is the key light, everything bathed in warm orange-gold glow, deep warm shadows.
[Action] First-person view, the camera is the viewer's eyes. She sits on a thick cream fur blanket on the floor in front of the fireplace, legs folded to one side, the red hooded cape draped around her shoulders with the hood up. She leans gently toward the camera and reaches one hand out toward the viewer as if inviting the viewer to sit beside her, with a gentle tender smile and soft eyes looking into the camera. Medium shot from the top of the hood down to her knees; her face in the upper third, her outstretched hand in the center; the fireplace glowing behind her on the left, Christmas tree on the right.
[Rendering style] Reference image 3 is ONLY a rendering-style anchor: match its semi-realistic premium game CG look - realistic skin texture, real individual hair strands, real velvet and fur materials, cinematic warm lighting, soft depth of field, like a high-end 3D-rendered game cutscene. Do NOT copy anything else from reference image 3 (not its person, hair color, outfit, cup or scene). NOT American pin-up comic style, NOT anime, NOT flat illustration, no thick painterly strokes, no outlines.
[Quality] Exactly two arms and two hands, five natural fingers on each hand, clear boundaries between hands and props; symmetric clear eyes, same face as reference image 2; adult woman proportions about 7 heads tall. Absolutely NO text, NO letters, NO watermark, NO border or frame. No extra props that are not described. Vertical 9:16 image; the image will later be cropped to 5:8, so keep her head and hands away from the top and bottom 6% of the image.
```

### 视频 · 共饮（seadance25，5s，首帧 = drink c2 原图）
```
The woman in the image raises her glass mug of hot cocoa toward the camera for a cheerful toast, the mug moves gently toward the lens as if clinking with the viewer, then she brings the same mug to her lips and takes a small sip, lowers it and laughs warmly at the camera. The mug stays firmly held by its handle in her right hand the whole time. Camera stays static, no zoom, no cut. Slow, gentle, natural movement with subtle breathing; the fireplace flames flicker softly in the background, Christmas tree lights twinkle, snow falls outside the window. Keep the EXACT same semi-realistic art style, the same character, face, golden ringlet hair, outfit, colors and the same warm amber firelight palette as the input image throughout; no fire, sparks, flames or magic effects on or around her body. Do NOT add ANY new object, prop, accessory, eyewear, glasses, jewelry, cup or item that is not already present in the input image. Her outfit stays exactly the same the whole time, the cape stays on her shoulders and nothing is taken off. No text, no subtitles.
```

### 视频 · 耳语 c1（8s，首帧 = whisper c2 原图）
```
She leans a little closer to the camera with her head tilted, keeps her hand raised beside her mouth and silently whispers a secret to the viewer, lips moving softly without sound, then she winks one eye playfully, gives a small knowing smile and slowly leans back a little, still looking into the camera. Camera stays static, no zoom, no cut. Slow, gentle, natural movement with subtle breathing; the fireplace flames flicker softly in the background, Christmas tree lights twinkle, snow falls outside the window. Keep the EXACT same semi-realistic art style, the same character, face, golden ringlet hair, outfit, colors and the same warm amber firelight palette as the input image throughout; no fire, sparks, flames or magic effects on or around her body. Do NOT add ANY new object, prop, accessory, eyewear, glasses, jewelry, cup or item that is not already present in the input image. Her outfit stays exactly the same the whole time, the cape stays on her shoulders and nothing is taken off. No text, no subtitles.
```

### 视频 · 耳语 c2（8s，同一首帧，加了禁止噘嘴）
```
She leans a little closer to the camera with her head tilted, keeps her hand raised beside her mouth and silently whispers a secret to the viewer: her lips part only slightly and move in small natural speaking shapes, NEVER puckered, NEVER pouting, no kiss shape, no blowing a kiss; then she winks one eye playfully, gives a small knowing smile and slowly leans back a little, still looking into the camera. Camera stays static, no zoom, no cut. Slow, gentle, natural movement with subtle breathing; the fireplace flames flicker softly in the background, Christmas tree lights twinkle, snow falls outside the window. Keep the EXACT same semi-realistic art style, the same character, face, golden ringlet hair, outfit, colors and the same warm amber firelight palette as the input image throughout; no fire, sparks, flames or magic effects on or around her body. Do NOT add ANY new object, prop, accessory, eyewear, glasses, jewelry, cup or item that is not already present in the input image. Her outfit stays exactly the same the whole time, the cape stays on her shoulders and nothing is taken off. No text, no subtitles.
```

### 视频 · 亲昵（12s，首帧 = intimate c1 原图）
```
She leans gently toward the camera and reaches her hand out to the viewer, then with that hand she takes the fur-trimmed edge of her red cape and slowly drapes it forward toward the camera as if sharing the cape to wrap the viewer in it, smiling tenderly; then she settles closer with a soft, warm, content smile, looking into the camera with gentle eyes. Camera stays static, no zoom, no cut. Slow, gentle, natural movement with subtle breathing; the fireplace flames flicker softly in the background, Christmas tree lights twinkle, snow falls outside the window. Keep the EXACT same semi-realistic art style, the same character, face, golden ringlet hair, outfit, colors and the same warm amber firelight palette as the input image throughout; no fire, sparks, flames or magic effects on or around her body. Do NOT add ANY new object, prop, accessory, eyewear, glasses, jewelry, cup or item that is not already present in the input image. Her outfit stays exactly the same the whole time, the cape stays on her shoulders and nothing is taken off. No text, no subtitles.
```

### 边框（gpt 9:16；参考图：Elysia 边框铺品红底）
```
A vertical mobile-game UI decorative border frame, to be overlaid on top of a character CG video. Reference image 1 shows an existing frame of the same product line: copy its LAYOUT, edge thickness, density and level of refinement (thin ornate border hugging all four canvas edges, richer ornament clusters at the four corners, a small low ornament at top center), but NOT its autumn-leaf theme. New theme: Christmas candy cane. The side rails are slender red-and-white spiral-striped candy-cane bars with fine polished gold edge trims on both sides; at each of the four corners a cluster of glossy holly leaves with red berries, two small golden jingle bells, a curled candy-cane hook and a little pine sprig, with a light dusting of fresh snow on the top edges of the ornaments; tiny snowflake accents spaced along the rails. Top center: a small golden bell with a holly sprig, kept compact and close to the top edge. The border must touch all four edges of the canvas; side borders about 5 percent of canvas width, top and bottom borders about 6 percent of canvas height. The ENTIRE interior area inside the border is one flat uniform solid magenta color (#FF00FF): no pattern, no texture, no shadow, no gradient, no glow, no snow inside; the inner edge of the border is clean and crisp. Refined semi-realistic game UI art: real metallic gold highlights, glossy sugar candy, waxy holly leaves. Absolutely NO text, NO letters, NO characters, NO dangling ribbons.
```

### 层按钮 · 共饮 / 耳语 / 亲昵（gpt 1:1 EDIT；参考图：对应的 Elysia 层按钮铺品红底）
```
This is an EDIT of the attached image, NOT a new icon. Reproduce the attached round button icon EXACTLY: the same purple glossy outer ring with the same gems at top/bottom/left/right, the same thickness, the same dark brown inner disc with soft radial shading, the same size and position, the same rendering quality. CHANGE EXACTLY ONE THING - replace the gold emblem in the center with a new gold emblem of a steaming mug of hot cocoa with a small candy cane hooked on its rim, in the same polished gold style with a few small four-point sparkle stars. Keep the plain flat magenta (#FF00FF) background around the icon. Do NOT add any other object, no text.
```

```
This is an EDIT of the attached image, NOT a new icon. Reproduce the attached round button icon EXACTLY: the same gold outer ring with the same gems at top/bottom/left/right, the same thickness, the same dark brown inner disc with soft radial shading, the same size and position, the same rendering quality. CHANGE EXACTLY ONE THING - replace the gold emblem in the center with a new gold emblem of a small jingle bell with a holly sprig beside a curved candy cane and two tiny whisper sound-wave arcs, in the same polished gold style with a few small four-point sparkle stars. Keep the plain flat magenta (#FF00FF) background around the icon. Do NOT add any other object, no text.
```

```
This is an EDIT of the attached image, NOT a new icon. Reproduce the attached round button icon EXACTLY: the same rainbow gradient outer ring with the same gems at top/bottom/left/right, the same thickness, the same dark brown inner disc with soft radial shading, the same size and position, the same rendering quality. CHANGE EXACTLY ONE THING - replace the gold emblem in the center with a new gold emblem of a heart with a holly sprig on its upper left lobe and a tiny jingle bell hanging below, in the same polished gold style with a few small four-point sparkle stars. Keep the plain flat magenta (#FF00FF) background around the icon. Do NOT add any other object, no text.
```

### 信物 · 耳语 / 亲昵（gpt 1:1 EDIT；参考图：对应的 Elysia 信物铺品红底）
```
This is an EDIT of the attached image. Keep the attached token icon's exact composition, shape, size, position and rendering quality: a round gold medal with a gold laurel wreath rim and twisted rope edge, a faceted gem at the top, an inner enamel disc with a gold emblem, and two ribbon tails hanging below. Restyle it into a Christmas 'Little Red Riding Hood' token: the inner enamel disc becomes deep holly green enamel; the top gem becomes a red ruby; the two ribbon tails become glossy satin ribbons with red-and-white candy-cane diagonal stripes; add a tiny sprig of holly with red berries and a small golden jingle bell at the bottom of the wreath where the ribbons attach. The center gold emblem becomes a gold silhouette of a hooded cape (a riding hood) with a tiny jingle bell at its collar. Keep the plain flat magenta (#FF00FF) background around the icon. ONE SINGLE icon, no text, no other objects.
```

```
This is an EDIT of the attached image. Keep the attached token icon's exact composition, shape, size, position and rendering quality: a round gold medal with a gold laurel wreath rim and twisted rope edge, a faceted gem at the top, an inner enamel disc with a gold emblem, and two ribbon tails hanging below. Restyle it into a Christmas 'Little Red Riding Hood' token: the inner enamel disc becomes deep holly green enamel; the top gem becomes a red ruby; the two ribbon tails become glossy satin ribbons with red-and-white candy-cane diagonal stripes; add a tiny sprig of holly with red berries and a small golden jingle bell at the bottom of the wreath where the ribbons attach. The center gold emblem becomes a gold heart with a little candy cane crossing behind it. Keep the plain flat magenta (#FF00FF) background around the icon. ONE SINGLE icon, no text, no other objects.
```

### 礼包入口 · Q 版定妆锚（gpt 3:4；参考图：全身 + 英雄卡）
```
Chibi character design of the woman in the reference images. PROPORTION IS THE KEY REQUIREMENT: true SD chibi, EXACTLY 2.5 heads tall - the head (including hair and hood) is about 40 percent of the total figure height, the body below the chin is only about 1.5 head-heights, short simplified arms and legs, small simple hands, like a collectible SD figurine. The first reference image is the identity reference but its proportions are TOO TALL - make her much more compact and big-headed than it. She is still a grown-up lady in spirit: mature confident face with a bright friendly smile, refined eyebrows; NOT a baby, NOT a toddler. Keep every identity feature: golden blonde hair in big drill ringlet curls on both sides of the face, a red hooded cape with thick white fur trim worn with the hood up, holly leaves and red berries on the hood, the red velvet two-piece holiday outfit with white fur trim with a holly sprig and two little golden jingle bells at the chest and hips, red-and-white candy-cane striped thigh-high stockings, red shoes. Pose: standing three-quarter view, holding a big red-and-white candy cane like a walking cane in one hand, the other hand giving a small wave. Full body centered with margin. Art style: polished 2D game chibi illustration, clean outlines, soft painted shading, rich colours. ONE SINGLE character, no duplicates, no grid, no turnaround sheet. Background: plain solid light grey. No text.
```

### 礼包入口 · 图标（gpt 1:1；参考图：定妆锚 + Elysia 入口图标铺品红底）
```
ONE SINGLE ornate circular medallion portrait badge icon for a game shop, layout like reference image 2 (round gold-rimmed medallion, ornaments around the ring, portrait inside, fills the canvas). Inside the circle: head-and-shoulders bust of the chibi lady from reference image 1 (golden blonde drill ringlet curls, red hood with white fur trim and holly leaves, red cape with white fur trim) - keep her exact chibi face and outfit, facing the viewer with a bright cheerful smile, big readable face. Inside the circle: background of a warm cozy Christmas cabin with fireplace glow and golden bokeh lights. Frame ring: polished gold with a red-and-white candy-cane striped inner band, a wreath of holly leaves with red berries and small golden jingle bells around the ring, a touch of white snow on top, two little candy canes crossing at the bottom. Polished 2D game art, rich colours, clean outlines, bold readable shapes for a small icon. The medallion fills about 92 percent of the canvas width, centered. Everything outside the medallion is plain flat solid magenta #FF00FF, NOT transparent, NOT checkerboard. Do NOT copy the white-haired lady from reference image 2 - only its layout. Absolutely NO text, NO letters, NO words, NO numbers anywhere. Do not generate multiple icons or a grid.
```

### 礼包入口 · 背景（gpt 9:16；参考图：定妆锚 + Elysia 礼包背景）
```
A vertical mobile game shop pack background, layout exactly like reference image 2: the top 30 percent is a scene with the full-body chibi character standing in the center, and below it a large empty warm parchment-paper panel (plain, empty, soft cream-gold, for text later) framed on the left, right and bottom by a thick decorative border of themed objects. Do NOT copy reference image 2's character or autumn theme - only its layout. Character: the chibi lady from reference image 1 (keep her exact chibi proportions about 2.5-3 heads tall, face, golden ringlet curls, red hooded cape with white fur, outfit, striped stockings and big candy cane), standing in the top scene, smiling and waving. Top scene: a snowy Christmas village street at night in front of a cozy log cabin with glowing windows, a decorated Christmas tree with warm lights, gently falling snow. Border objects around the parchment panel: candy canes, holly with red berries, golden jingle bells, wrapped gift boxes with small bows, pine branches, red and gold Christmas baubles, little lanterns with warm candlelight, cups of hot cocoa, gingerbread cookies, a dusting of snow. Warm red, gold and green palette, polished 2D game art, clean outlines, soft painted shading. The parchment panel is completely empty. Absolutely NO text, NO letters, NO words, NO numbers anywhere.
```

