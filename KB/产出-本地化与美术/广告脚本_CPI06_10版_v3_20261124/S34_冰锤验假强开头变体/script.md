# S34｜冰锤验假 · 强开头变体（S22 同构变体）

- **编号**：S34（S22《冰火双剑》的同构变体，换开头 + 换道具 + 换对手）
- **目的**：S22 正文数据最好（保持率 82% / 15 秒播放 40% / 35+ 男 73%），短板是 3 秒播放只有 49%。本片保住「左右对抗 + 顶部价值对抗条 + 属性克制物理验假 + 一镜到底」，把前 3 秒换成**第 0 秒就砸、0.5 秒露真相**。
- **成片**：`S34_开场砸假金盾_冰锤验锈盾验假币锻神盾_酒馆升级_成功终版_v1.mp4`（27.70s · 720×1280@30fps · H.264 + AAC 48kHz 立体声 · -16.0 LUFS · 10.75 MB）｜**状态：自验通过，待用户过目**
- **人物/道具**：人类奸商（紫绒皮草胖商人，不再用哥布林）vs 写实银发女骑士（参考图取自 T4875）；镀金「神盾」/ 假金币 vs 锈泥盾；全程一把寒冰符文锤。
- **只有好结局**：无倒带、无失败、无微恐、无亲密戏。

## 一、分幕时间轴（成片时间）

| 幕 | 成片时间 | 画面（锁机位第一人称铁匠视角，幕内 0 切镜） | HUD（后期逐帧 30fps 叠加） |
|---|---|---|---|
| 第一幕·验 1 | `0.00–3.9s` | 第 0 帧冰锤已在镀金狮盾正上方下落 → **0.30s 锤头实砸盾心** → 0.5s 金漆整片崩飞、狮头崩掉，露出灰朽木板和锈钉；奸商抱头 "Oh no! It's an antique!" | 对抗条 `MERCHANT 50,000G` 72% → `0G` 34%；0.48s 红色 `FAKE!` 印章；红横幅 `GOLD PAINT ON ROTTEN WOOD! / WORTH 0G` |
| 第一幕·验 2 | `3.9–7.93s` | 同镜头锤子横移到右侧 → **4.2s 实砸平放的锈盾** → 锈壳泥块崩飞，露出镜面银钢，刻在钢里的符文亮起冰蓝；女骑士 "Real steel. Hit it again." | 对抗条推到 12%，`KNIGHT 50G → 50,000G`；4.65s 青色 `REAL!` 印章；青横幅 `REAL RUNE STEEL! / 50,000G SHIELD!` |
| 第二幕·验 3 | `7.93–13.9s` | （首帧 = 第一幕末帧，画面连续）奸商掏钱袋倒出一堆金币 "Fine! These are pure gold!"（对抗条被拉回 46%）→ **10.9s 冰锤压上金币堆**，白霜蔓延，镀层冻裂剥落，全部变成灰铅片 | `MERCHANT 80,000G` → `0G`；横幅 `"PURE GOLD" COINS? / FROST TEST: REAL GOLD NEVER CRACKS` → 红横幅 `FROZEN & CRACKED: LEAD!`；12.7s 红色 `FAKE!` 印章 |
| 第二幕·锻造 | `13.9–17.93s` | **14.0s 冰锤高举后实砸平放的银盾中心**，蓝金火花炸开，银盾当场锻成金边冰蓝符文神盾 → 女骑士提盾上臂 "Now that is a shield." → 奸商转身逃进酒馆深处 | 对抗条推满 100%，`KNIGHT 500,000G`；金框横幅 `MYTHIC AEGIS FORGED! / +500,000G · MERCHANT FLED!` |
| 第三幕 | `17.93–27.70s` | 无损直切 T4875 尾段（源片 `24.65s–end`）：`TAVERN LV.1→LV.2 / FORGE. SELL. EXPAND.` 酒馆升级 + 官方 `TAVERN LEGEND` 片尾 | 原片自带 |

15 秒前共 3 次「验 → 立刻出结果」（0.3s / 4.2s / 10.9s），第 4 次（14.0s）是锻造高潮。三次验法不重复：砸金漆 → 砸锈壳 → 冰压假币。

## 二、镜头路由表（video-keyframe-router）

| 镜头 | 视觉目的 | 固定项 | 起始状态 | 结束状态 | 主体动作 | 最大风险 | 路线 | 参考 | 验收帧（均已原尺寸看过） |
|---|---|---|---|---|---|---|---|---|---|
| A1 第一幕 8s | 0 秒钩子：砸→露真相 ×2 | 两人身份、两面盾、单只皮手套、锤 | 首帧锁死（锤悬在金盾上方） | 开放（银盾亮符文） | 锤砸左盾 → 砸右盾 | 锤砸空 / 多出手 / 悬浮符文 | **F**（单首帧，一镜到底；按本批经验不强绑尾帧） | `frames/01_act1_start_冰锤悬于镀金盾.png` | 0 / 0.46 / 0.54 / 1.5 / 4.30 / 4.42 / 6.6 / 末帧 |
| A2 第二幕 10s | 第三次验假 + 锻造 + 奸商逃 | 同上 + 银盾必须一直平放到被砸 | 首帧 = A1 末帧（保证跨幕连续） | 开放（女骑士举盾、奸商跑） | 倒金币 → 冰压 → 实砸银盾 → 举盾 | 锤砸空 / 银盾被提前拿起 / 人物漂移 | **F**（A1 末帧当首帧；整片等于 MK 拆两镜） | `frames/02_act2_start_第一幕末帧_银盾亮符文.png` | 0 / 3.2 / 5.2 / 6.00 / 6.08 / 6.17 / 6.9 / 7.75 / 9.6 |
| HUD | 价值对抗条、FAKE!/REAL! 印章、横幅 | 文字必须精确 | — | — | — | AI 画字会错 | **PC**（后期 PIL 逐帧叠，不让模型画字） | `hud_s34.py` | 成片 17 帧 |
| A3 尾段 | 酒馆升级 + 品牌片尾 | 原片 | — | — | — | — | 复用（不生成） | T4875 `24.65s–end` | 17.97 / 20 / 27.5 |

## 三、生成记录

| 项 | 模型 | 次数 | 结果 |
|---|---|---|---|
| 第一幕首帧 | gpt（参考图 = T4875 女骑士裁 UI 后的帧） | 1 | 构图一次到位，但女骑士手下多了一块竖着的第三面锈盾 |
| 首帧 EDIT | gpt（EDIT 式图生图，只去掉第三面盾） | 1 | 通过，定稿 |
| 第一幕视频 | Seedance 2.5（`seadance25`，首帧图像，9:16，8s，720p） | 1 | 一次通过 |
| 第二幕视频 | Seedance 2.5（同上，10s） | 1 | 一次通过 |
| **合计** | | **图片 2 / 12，Seedance 2 / 8** | 无风控拦截、无重试 |

## 四、后期

- 第一幕剪掉开头 3 帧起势（`-ss 0.125`），锤击落在成片 0.30s；第二幕去掉与第一幕末帧重复的首帧。
- 24fps 源片统一转 30fps 后逐帧叠 HUD；三段用 concat filter 统一 PTS 拼接（不走 `-c copy` 直拼）。
- 音频：两段 Seedance（-22 / -23 LUFS）先做**静态增益**对齐，再走目录说明第 7 条的净音链：`highpass=85 → afftdn=nr=16:nf=-28:tn=1 → lowpass=13000 → equalizer 3.2k +1.5dB → 2-pass loudnorm(linear=true) → alimiter=0.92 → 首尾 25ms 淡入淡出`。第二遍实测 `normalization_type=linear`（为了让它真走线性，净音链末尾先压了一次峰到约 -4.7 dBFS；不压的话会回落成 dynamic）。
- 本地 ASR 复核对白：`Oh, no! It's an antique!` / `Real steel. Hit it again.` / `Fine! These are... are pure gold!` / `Now that is a shield.`

## 五、过程稿位置

`D:\KB_广告过程稿\S34\`：`clips\`（两段 Seedance 原片）、`frames\`（首帧原版 / EDIT 版）、`hud_s34.py` + `assemble_s34.py`（合成脚本，可复跑）、`spec_*.json`（四次生成的任务参数）、`qa\`（抽帧）。T4875 源片：`D:\KB_录屏过程稿\产出-本地化与美术\作战板解析_b107_20261126\T4875.mp4`。

## 六、提示词原文

### 6.1 第一幕首帧（gpt）
```
Vertical 9:16 AAA photorealistic Western dark-fantasy 3D CG cinematic game screenshot (Unreal Engine 5 quality, real bone structure, heavy PBR materials), warm torch-lit medieval timber tavern forge interior with glowing hearth, oak beams, barrels and candle-lit patrons far in the soft background. ZERO text, ZERO letters, ZERO numbers, ZERO UI, ZERO HUD, ZERO floating icons, ZERO floating glowing symbols. FIRST-PERSON BLACKSMITH POV looking down across a broad heavy iron-topped oak forge bench that fills the lower 45 percent of the frame. ON THE BENCH, LYING COMPLETELY FLAT, FACE UP, SIDE BY SIDE: LEFT HALF OF THE BENCH: one large round ceremonial shield covered in bright flashy mirror-polished GOLD plating with an embossed roaring lion boss and ruby studs, looking very expensive. RIGHT HALF OF THE BENCH: one battered medieval heater shield caked in thick orange-brown rust and dried grey mud, dull and ugly, with only faint thin engraved rune lines carved into the metal barely visible under the rust (no glow). Exactly TWO shields, no other weapons on the bench. FOREGROUND, BOTTOM-RIGHT: exactly ONE rugged brown leather-gloved blacksmith right hand and forearm gripping the wooden haft of a massive FROST RUNE WARHAMMER (dark forged steel head fused with translucent glacial sapphire ice crystal, engraved electric-blue runes, a little cold mist) - the hammer is raised in mid down-swing, its heavy head hanging in the air only a hand-span directly ABOVE THE CENTER OF THE GOLD SHIELD on the left, clearly about to smash it this very instant. BEHIND THE BENCH ON THE LEFT: a fat greedy middle-aged human merchant with a waxed black moustache, purple velvet and gold-trim robe, fur collar, many gold rings, leaning over his gold shield with both palms raised, eyes wide and mouth open in sudden alarm staring at the falling hammer. BEHIND THE BENCH ON THE RIGHT: the EXACT same mature 28-year-old silver-white long-haired female knight from the reference image (identical realistic Western fantasy face, identical long silver hair, identical ornate dark steel sculpted breastplate, layered steel pauldrons and gauntlets, fully armored), standing calm and confident with one gauntleted hand resting on the rim of her rusty shield, watching the hammer. Both characters are framed from the waist up, their heads kept below the top 12 percent of the image (leave the top strip as plain dark tavern ceiling beams). Warm amber firelight from the left, cool blue rim light from the frost hammer, razor-sharp detail, cinematic depth of field.
```

### 6.2 首帧 EDIT（gpt，只去第三面盾）
```
This is an EDIT of the attached image, NOT a new illustration. Reproduce the attached image EXACTLY: same fat moustached merchant in purple velvet and fur on the left with both palms raised and the same shocked face, same silver-haired female knight in the same dark steel armor on the right with the same face and smirk, same glowing blue frost rune warhammer held by the same single brown leather-gloved hand coming from the bottom-right, same round gold lion shield lying flat on the left of the bench, same rusty heater shield lying flat on the right of the bench, same iron-topped oak forge bench, same torch-lit tavern background, same lighting, same framing, same scale, same photorealistic 3D CG style. CHANGE EXACTLY ONE THING - remove the upright rusty metal slab / second rusty shield that stands vertically on the bench directly in front of the knight under her gauntleted hand. In its place show the knight's armored waist and the bare bench top; her gauntleted hand now simply rests on the back edge of the bench. After the edit there are exactly TWO shields in the whole picture: the gold round one and the flat rusty heater one. Do NOT add any new object, prop or accessory. ZERO text, ZERO letters, ZERO UI.
```

### 6.3 第一幕视频（Seedance 2.5 · 8s）
```
ONE CONTINUOUS UNCUT SINGLE-TAKE SHOT with a completely LOCKED first-person blacksmith camera starting from this EXACT frame - ZERO cuts, ZERO camera moves, NO text, NO subtitles, NO UI, no floating icons. Photorealistic Western fantasy 3D CG. 0.0 to 0.8s (INSTANT STRIKE #1, NO wind-up, NO pause): from the very first frame the leather-gloved hand drives the glowing blue FROST RUNE HAMMER straight down and the hammer head SLAMS DEAD-CENTER ONTO THE ROUND GOLD LION SHIELD lying flat on the left of the bench - direct physical hammer-on-shield contact, CLANG! At the moment of impact the thin gold plating cracks like an eggshell and bursts off in a spray of cheap gold-paint flakes, the lion boss snaps off, and underneath is only ROTTEN GREY WORM-EATEN WOODEN PLANKS with bent rusty nails. 0.8 to 3.0s: the hammer lifts back up; gold flakes settle on the bench around the wrecked shield, which now clearly shows ugly rotten grey wood with only scraps of gold paint left. The fat moustached merchant on the left clutches his head and wails in English: "No, no, NO! It's... an antique!" The silver-haired female knight on the right smirks. 3.0 to 5.4s (STRIKE #2, SAME SHOT, NO CUT): the gloved hand swings the frost hammer across to the right, raises it and SLAMS THE HAMMER HEAD DIRECTLY DOWN ONTO THE CENTER OF THE RUSTY HEATER SHIELD lying flat on the right of the bench - direct physical contact, heavy CLANG! The crust of orange rust and dried mud shatters and flies off in brittle shards, and underneath is flawless MIRROR-BRIGHT SILVER STEEL; the thin rune lines ENGRAVED IN THE METAL of the shield light up icy blue (the glow comes from the engraved grooves in the steel itself, nothing floats in the air). 5.4 to 8.0s: the hammer lifts away; the clean silver shield stays lying flat on the bench shining brighter and brighter with cold blue engraved runes. The knight smiles proudly and says in clear English: "Real steel. Hit it again." The merchant stares at it with his jaw dropped in jealous disbelief. Exactly ONE gloved blacksmith hand in the whole shot, it never lets go of the hammer; the merchant and the knight never touch the hammer; exactly two shields, do NOT add any new object. Clean studio dialogue, minimal crisp SFX (two heavy metallic hammer clangs, brittle cracking, a short icy chime), zero background hiss, no music.
```

### 6.4 第二幕视频（Seedance 2.5 · 10s）
```
ONE CONTINUOUS UNCUT SINGLE-TAKE SHOT with a completely LOCKED first-person blacksmith camera starting from this EXACT frame - ZERO cuts, ZERO camera moves, NO text, NO subtitles, NO UI, no floating icons. Photorealistic Western fantasy 3D CG. 0.0 to 2.2s: the desperate fat moustached merchant on the left yanks a bulging leather pouch from his purple robe and dumps a heap of shiny GOLD COINS onto the left side of the bench right on top of the broken grey wood, shouting in English: "Fine! THESE are pure gold!" The glowing blue frost rune hammer stays in the right foreground. 2.2 to 4.4s (COLD TEST, SAME SHOT, NO CUT): the frost hammer swings left and its icy head PRESSES DOWN FIRMLY ONTO THE HEAP OF GOLD COINS - direct physical contact. White frost races across the coins and with brittle cracking sounds the thin gold coating splits and peels off every coin, exposing DULL GREY LEAD DISCS that crumble into grey chunks. The merchant shrieks and backs away. 4.4 to 7.2s (FORGING STRIKE, SAME SHOT, NO CUT): the hammer is raised high, aimed at the mirror-bright silver heater shield that is STILL LYING FLAT on the right of the bench, and the hammer head SLAMS DIRECTLY DOWN ONTO THE FLAT CENTER OF THE SILVER SHIELD - direct physical hammer-on-shield contact, heavy CLANG! At the exact moment of impact a shockwave of sapphire-blue and gold sparks bursts out from the struck shield and, still lying on the bench, it is reforged into a magnificent MYTHIC AEGIS: brilliant polished silver with a thick ornate golden rim and blazing ice-blue runes engraved in the steel. 7.2 to 10.0s: ONLY AFTER the strike, the silver-haired female knight on the right lifts the radiant mythic shield off the bench onto her arm with a proud, delighted smile and says in clear English: "Now THAT is a shield!" while on the left the terrified merchant spins around and runs away through the tavern toward the wooden door, robe flapping. The knight stays the same mature silver-haired woman in the same dark steel armor all the time, fully armored. The single hammer is always held by the unseen blacksmith from the right foreground; the merchant and the knight never touch the hammer; no extra hands, no extra weapons. Clean studio dialogue, minimal crisp SFX (coins clinking, brittle frost cracking, one heavy metallic hammer clang, a short bright mythic chime, running footsteps), zero background hiss, no music.
```
