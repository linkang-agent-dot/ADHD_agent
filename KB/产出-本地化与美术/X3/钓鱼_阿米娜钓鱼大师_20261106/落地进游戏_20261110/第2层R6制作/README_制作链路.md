# 阿米娜第 2 层 R6 制作链路（中文先行；2026-11-10 用户通过 R6 剧本「可以，到位了」）

剧本真源：`..\第2层剧本R6\剧本_R6.json`；台词音频：`驱动\台词清单.json`（N1/N2 沿用 R5 挑选，P3~P6 为 R6 挑选；停顿已压 ≤0.3s，驱动=0.2s 前导+对白+补足 5s）。

## 段落（串行；每段首帧 = 上一段**真实末帧**，锚点 png 只用于 K1）
| # | 段 | 生成 | 首帧 | 内容 |
|---|---|---|---|---|
| 1 | A1 | seadance 仅首帧 | K1（gpt 关键帧） | 背影过肩缓绕到侧脸，她察觉有人、嘴角一翘 |
| 2 | T1 | video_avatar | A1 末帧 | 「偷看多久了？嗯？」 |
| 3 | A2 | seadance | T1 末帧 | 回眸，用竿柄勾玩家手、把竿递过来 |
| 4 | T2 | video_avatar | A2 末帧 | 「过来呀，帮我握着，别松手。」 |
| 5 | W1 | kling 首尾同帧 | T2 末帧 | 等待循环（QTE1 hold 扶腰），只播 1 遍 + QTE 提示 |
| 6 | A3 | seadance | W1 帧 | 她往后靠进玩家怀里、侧脸贴耳（推近景） |
| 7 | T3 | video_avatar | A3 末帧 | 「手这么烫……是在想我吧？」 |
| 8 | A4 | seadance | T3 末帧 | 插竿上架、转身**跨坐**（被拦→侧坐→跪坐身侧）、手抚脸到胸口 |
| 9 | T4 | video_avatar | A4 末帧 | 「鱼不钓了。现在，只想钓你。」 |
| 10 | W2 | kling 首尾同帧 | T4 末帧 | 等待（QTE2 swipe 拨衬衫） |
| 11 | A5 | seadance | W2 帧 | 衬衫从肩滑到手肘只剩红比基尼（被拦→一侧滑落+锁骨以上近景） |
| 12 | T5 | video_avatar | A5 末帧 | 「胆子变大了嘛……那，再靠近一点。」 |
| 13 | W3 | kling 首尾同帧 | T5 末帧 | 等待（QTE3 hold 迎上去） |
| 14 | A6 | seadance | W3 帧 | 额头相抵、鼻尖相碰、**接吻**（被拦→逆光剪影柔焦触唇即切→亲脸颊），埋颈窝 |
| 15 | T6 | video_avatar | A6 末帧 | 「嗯……再待一会儿，好不好？」 |

## 模板规则（照星璃定稿）
- BGM 全程（说话轻压 ~3dB）；QTE 成功时反应声 + 环境声；等待只播 1 遍并叠 QTE 提示。
- 不说话段嘴闭合；校色/亮度锁定（`KB\方法论\tools\x3_seg_luma_lock.py`）；镜头可切。
- 交片前：`x3_video_luma_jumps.sh` + 嘴部 0.1s 拼图 + 重复段扫描，leader 验过再给用户，然后铺五语。
- 内容闸：三处先按原动作试，被拦再换替代动作，换了要报 leader。

## 进度（11-10 20:22，额度耗尽停在此）
- ✅ K1（候选A；B 内容闸拦）→ A1（jumps PASS）→ T1（嘴部OK，seam 3.39）→ A2（seam 2.49；衬衫下摆在胸前打结，轻微服装漂移，后续盯）→ T2（嘴部OK，seam 4.21 REVIEW）→ W1（loop 1.42，seam 3.82）。产物在 `段\`，各段末帧 `段\*_末帧.png`。
- ⏸ **A3 任务 json 已建未派**：task `20261110-202204-429a`（首帧=W1_末帧，靠进怀里贴耳、推近景）。续跑：起 media-worker 派它 → 拉回跑 `x3_qte_seam_check.py jumps/seam` → `mk_step.py lastframe` → `mk_step.py talk T3 <A3末帧> P3` → `qc_talk.py T3 P3 段\A3.mp4 <拼图>` → A4（跨坐，先原动作）…按上表顺序。
- 工具：`mk_step.py`（action/talk/wait/lastframe 建任务）、`qc_talk.py`（说话段裁剪+嘴部0.1s拼图+seam）、批量拉片 `KB\方法论\tools\x3_media_batch_poll.py`（需 PYTHONIOENCODING=utf-8）。

## 进度（11-10 22:58，帽徽返工后）
- ✅ A3(A3B) → T3 → **A4(A4D，帽子返工)** → T4(seam 4.62 REVIEW，嘴OK，帽无徽) → W2(loop 1.39) → **A5 原动作未被拦**(衬衫滑两肩到手肘，jumps PASS，seam 2.75，帽无徽)。旧帽徽段在 `段\废弃_帽徽_*`。
- ⏳ T5 task 20261110-225811-8a7d（首帧 A5_末帧）。下一步：T5 QC → W3 → A6（接吻原动作先试）→ T6 → 混音总装 + 三项交片检查。
- 坑：OmniHuman talk prompt >~1150 字符报 FAL Invalid Request，KEEP 已缩短。

## 进度（11-10 23:25）中文审片 v1 已出
- ✅ T5(嘴OK，seam 2.85) → W3(loop 1.20) → **A6 接吻原动作未被拦**(逆光柔焦贴近吻，玩家只露虚化脸颊边、无五官；拉回中景靠肩；seam 2.46) → T6(歪头靠肩，嘴OK，seam 4.35 REVIEW)。三处高风险动作（跨坐/衬衫滑落/接吻）全部按原动作通过，未用替代。
- 成片：`成片\阿米娜第2层R6_中文_审片v1.mp4`（71.3s，-20.0 LUFS / TP -1.5；副本在桌面 `阿米娜声音审听_手机\`）。总装脚本 `build_r6_zh.py`（15 段 + 逐段校色 + **切点亮度桥接** + BGM 全程轻压0.7 + 3 处 QTE 示意叠图/成功反应声+环境声）。
- 交片三查：①luma_jumps：切点 0 跳；段内仅 A4 33–36s（转身白衬衫占满画面）、A6 63–65.5s（贴脸变暗/拉回变亮），抽帧确认是内容运动非闪非切 ②嘴部 0.1s 拼图逐段过（近景段要换下移裁框） ③重复段扫描 0。
- 坑：只做上部 40% 通道校色时，整帧 Y 在 T4→W2/W2→A5/T5→W3/W3→A6 仍跳 3~5 ⇒ 总装加 luma_bridge（静态段整段定增益、动作段开头 24 帧渐回 1）。
- 下一步：leader 7f 审 → 用户审 → 五语铺开（只换 T 段驱动音频重出 T1–T6，A/W 段复用）。

## 进度（11-11 00:20）v2：画风返工后
- leader 7f 打回 v1（A3 起漂成 3D/皮克斯）。根因=KEEP 写了 "3D game illustration" + "boat"。修：`mk_step.py` 加 STYLE 前缀（semi-realistic painted, NOT 3D/Pixar/cartoon/anime）、场景 wooden pier、帽 bright red；talk 提示词压到 ~990 字符（>~1150 FAL 报 Invalid Request）。
- 重出 A3→T6：A3/T3 从 W1 末帧接；**T3 末帧已轻微漂 ⇒ gpt 按 A1 末帧回正画风（`段\T3_末帧_画风修.png`）作 A4 首帧**，总装 A4 开头 0.3s 叠 T3 末帧淡出（DISSOLVE）。A4 首版玩家手按胸口+衬衫提前滑落 ⇒ 废弃(`废弃_手位_A4c`)，加"玩家手只在腰侧底边、不碰胸口、衬衫留在上臂"重出。T6 首帧被内容闸拦（A6 末帧左下虚化肤色前景）⇒ A6 截到 3.8s（原片 `A6_全长.mp4`）再出 T6。
- 成片 `成片\阿米娜第2层R6_中文_审片v2.mp4` 69.2s，-20.0 LUFS/TP -1.5；luma 全片仅 36.3s 一处 2.6；重复扫描只命中 W1/W3 自身首尾同帧（设计如此）。
- 教训：链路串行每段都会轻微累积漂移，每段 QC 都要对 A1/K1 并排看脸；漂了就 gpt 回正末帧再接，别硬接。

---
# 🔑 接手节（11-11 00:30 写给新窗口；先读这一节）

## 现状一句话
R6 中文审片 **v2** 已交 leader 7f（`成片\阿米娜第2层R6_中文_审片v2.mp4`，桌面 `阿米娜声音审听_手机\` 有副本），**等 leader/用户回话**。v1 因画风漂 3D 被打回，已废弃。

## 15 段状态（`段\` 下；`废弃_*` 全是历史版本，未删，清理前要列清单给用户确认）
| 段 | 文件 | 来源/首帧 | 状态 |
|---|---|---|---|
| A1 T1 A2 T2 W1 | A1.mp4 … W1.mp4 | K1 → 逐段真实末帧 | ✅ 未漂，v1 起沿用 |
| A3 | A3.mp4 | W1_末帧 | ✅ v2（靠怀胸像，未贴耳特写——保画风取舍，待 leader 判） |
| T3 | T3.mp4（T3_raw 为生成原片） | A3_末帧 | ✅ v2 |
| A4 | A4.mp4 | **T3_末帧_画风修.png**（gpt 按 A1_末帧回正） | ✅ v2；结尾是玩家手轻碰她脸侧（剧本是她抚玩家，待判）；总装开头 0.3s 溶解 |
| T4 W2 A5 T5 W3 | 同名 | 逐段真实末帧 | ✅ v2（A5 衬衫上臂→手肘，玩家手带衬衫=Q2） |
| A6 | A6.mp4（截到 3.8s/92 帧；原片 A6_全长.mp4） | T5_末帧 | ✅ v2 第一人称吻→靠肩；截短因原末帧左下虚化肤色前景导致 T6 被内容闸拦 |
| T6 | T6.mp4 | A6_末帧（3.8s 帧） | ✅ v2 |

## 画风锁定做法（☠v1 翻车点，必看）
1. `mk_step.py` 的 `STYLE` 前缀（semi-realistic painted illustration, NOT 3D/Pixar/cartoon/anime）+ `KEEP`（wooden pier、bright red tricorne 无徽、双辫、白衫、原红泳衣同覆盖、玩家只露手不露脸）。**KEEP 里不准再写 "3D game illustration"/"boat"**——v1 就是这两词把画面往 3D、船舱带。
2. 每段出完：`python stylecmp.py <out.png> 段/A1_末帧.png 段/<段>.mp4`（取 0.5s/中/末帧和 A1_末帧并排）对 A1/K1 看脸；串行链路会逐段累积变圆变光滑，漂了就 **gpt 编辑末帧回正**（参考图 1=末帧、2=A1_末帧，提示"只改渲染风格、构图不动"），再拿回正帧当下一段首帧，总装在该段加进 `build_r6_zh.py` 的 `DISSOLVE`。
3. 动作段写 slow movement + steady exposure，否则转身/贴脸亮度半秒跳 10~20。
4. 说话段（OmniHuman）提示词 **≤~1150 字符**，超了 FAL 报 `Invalid Request parameters`（现 ~990）。
5. 说话段首帧避开大块虚化肤色前景（会被判内容不安全）。

## 工具链（都在本目录）
- `mk_step.py action|talk|wait|lastframe` 建 x3-media 任务 → 起 media-worker（sonnet，prompt=`TASK_ID=… SKILL_ROOT=C:\Users\linkang\.claude\skills\x3-media`）→ `PYTHONIOENCODING=utf-8 python KB\方法论\tools\x3_media_batch_poll.py <task_id>` 拉片（内存紧，一次一条，前台跑）。
- `qc_talk.py <段> <台词键> <上一段mp4> <拼图png>`：按 cut 裁说话片 + 嘴部 0.1s 拼图 + 接缝（近景/歪头时裁框会对不上嘴，自己整帧抽帧看）。
- `KB\方法论\tools\x3_qte_seam_check.py jumps|seam|loop`；交片前 `x3_video_luma_jumps.sh`。
- `build_r6_zh.py <out.mp4>`：15 段总装（逐段校色 + 切点亮度桥接 luma_bridge + DISSOLVE + QTE 示意叠图 + BGM 全程说话压 0.7 + QTE 成功反应声/环境声 + 两遍 loudnorm -20 LUFS/TP-1.5）。

## 五语铺量步骤（等用户过 v2 后做）
A/W 段（画面）五语**全复用**，只重做 6 个说话段 T1~T6：
1. 台词翻译：剧本真源 `..\第2层剧本R6\剧本_R6.json`（N1/N2/P3~P6 六句），走 `x3-translation-automatic` / 本地化口径出五语台词，保留暧昧气声语气。
2. 配音：照 `..\第2层剧本R6\gen_voice.py` 的豆包 audio_scene 做法（看脸定音色，每句 3 条，去首尾静音、停顿压 ≤0.3s，ASR 核字挑最有戏）；该脚本目前只读中文 `line`，要加语言参数/各语言 line 字段。
3. 驱动音频：同中文规则 = 0.2s 前导 + 对白 + 补足 5s，写进 `驱动\台词清单.json`（建议键名 `P4_en` 这类，并记 cut=对白时长+0.5s）。
4. 说话片：`mk_step.py talk T4_en 段\A4_末帧.png P4_en`（首帧必须用该段前一段的**真实末帧**，和中文一样）→ `qc_talk.py` 查嘴型。注意提示词里写的是 "Mandarin audio"，铺五语时改成对应语言。
5. 总装：`build_r6_zh.py` 目前把 CHAIN 写死为 T1~T6，要加语言后缀参数（T 段取 `T1_<lang>.mp4`），其余不变；每语出一条审片 → 三查（luma/嘴部/重复段）→ leader → 用户。
6. 进游戏另需（还没做）：第 2 层 whisper 锁定首帧 + frame_bg DK（单独 MR）、按 3c v0.2 写 timeline JSON（bgm 字段不写 duck；wait 段挂 sfx）、Text 翻译、memory CG 审核。

## 配置 MR !5350 状态（截至 11-10，接手先实查 GitLab）
- 分支 `feature/fishing-amina-skin-df-20261110` @ f7ff46ea956，WT `C:\x3p-wt-amina-skin-20261110`（稀疏），Draft → dev_festival；AI 审查无问题。
- 合并顺序：等 e8 真机测完 → !5350 去 Draft 先合 → 再合 e8 的 !5327（P0 HCI 1249 依赖补丁已放在 !5327：024beeb42b0）。

## 🔑 接手节更新（11-11 16:30）v3 快剪版 —— 以此为准，覆盖上面 v2 的段落表
- 成片：`成片\阿米娜第2层R6_中文_审片v3_快剪.mp4`（49.3s，首个 QTE 11.8s；-20 LUFS/TP-1.5；luma 仅 22.0s 一处 2.8；重复段 0）；时间轴/字幕表同名 `.json`。桌面副本 `阿米娜声音审听_手机\`。
- 由来：①leader 转用户「10~20s 台词棒读」+要对话 UI+玩家台词 ②用户本人看参考 p11 后说「前期铺垫多、节奏拉快、脚本墨迹」，选**复用画面快剪**（AskUserQuestion 定）。
- 总装脚本 **`build_r6_v3.py`**（复用 build_r6_zh 的 norm/luma_bridge/QTE 示意）：`OPS` 表=每段(起,止,速度)，开场 A1 留末 2.5s、动作段 1.2~1.5x、等待段 2.5s；**T2 整句删除**；DISSOLVE={A3(W1 新出与旧 A3 首帧不连续，放在 QTE1 成功节拍), A4(画风回正交界)}；字幕层 `sub_png`（p11 样式）+ `LINES`/`PLAYER` 两表；末段用 `T6_raw.mp4` 全长给玩家「好。」留时间。
- 段落变化：T1（N1v3 驱动）、A2、W1 本轮重出（旧版在 `段\废弃_棒读*`）；T2 不再使用。其余同 v2。
- 重配：`..\第2层剧本R6\gen_voice_clone.py`（豆包 audio_scene 克隆，`REF=P5_b.wav`；☠用 P4_b 当参考会把语调带平，音域只有 9~12 半音）；挑选记录 `N1v3_pick=h`。N2v3_g 已出但随删句不用。
- ☠坑：重配后说话片表演更足、收尾姿势位移（新 T1 末帧 vs 旧 A2 首帧 MAD 16），台词后静默段里也找不到对得上的裁点 ⇒ 只能顺链重出下游（A2→W1），把不连续挪到 QTE 成功节拍做溶解。
- 五语铺量照上一节步骤，但总装改用 `build_r6_v3.py`（T 段换语言版；`LINES`/`PLAYER` 换本语字幕）；剧本 `剧本_R6.json` 的 `v3_2026-11-11` 节有字幕时间轴与玩家台词。

## 🔑 接手节更新（11-11 17:10）v3.1：色调统一 + 开场重出 —— 以此为准
- 成片 `成片\阿米娜第2层R6_中文_审片v3.1.mp4`（49.3s），对比表 `成片\阿米娜v3.1_接缝色调对比.html`（单文件，图 base64）；桌面副本同。
- 用户反馈（7f 转）：「阿米娜还是也有色调的问题」「第一个视频模型跟后面明显不一样」「画风」。
- 色调根因：接缝两侧本来就 ≤3（逐段对上一段末帧校色），问题是**段内持续漂暖**（Lab b 从 T1 的 7 爬到 A6 的 22）。修：`build_r6_v3.py` 加 `grade_lock`——整片逐帧把 R/G、B/G 往参考段 T1 拉 0.85，亮度往 T1 拉一半且只提不压，增益**只在段内**平滑（跨接缝平滑会把两侧混着修，接缝修不下去）。结果：段对 T1 的 Δab 最高 17.8→5.8（A6 满屏肤色贴脸吻，天然偏暖），其余 ≤2.5；13 个接缝 Δab 全 ≤3（最大 2.98）。
- 参考段选 T1：第一个对话中近景，晚霞+肤色比例最接近后面各段；开场远景背影天空占比大不宜当基准。
- 开场根因：旧 A1 = K1（gpt 提示词写 "3D GAME ILLUSTRATION STYLE"）+ 旧 KEEP（无 STYLE LOCK、写 3D/船尾）。重出：gpt 以 A1_末帧构图 + T4_末帧画风/人物做背对望海首帧 `段\A1v31_首帧.png` → kling 首尾帧（尾=A1_末帧=T1 首帧）`段\A1v31.mp4`，总装取 0.8s 起 1.7x≈2.5s，接 T1 接缝 2.64，不连锁动后面。
- 工具：`color_audit.py <成片> [参考段]`（接缝/段色偏，☠PIL LAB 的 a/b 是有符号字节要 view int8）、`seam_report.py <修前> <修后> <html> [参考段] [放大接缝]`。
- luma_jumps 仅 22.0s 一处 2.7（A4 她往前凑、深色木桩被挡，连续动作）；重复段 0；-20 LUFS/TP-1.5。
