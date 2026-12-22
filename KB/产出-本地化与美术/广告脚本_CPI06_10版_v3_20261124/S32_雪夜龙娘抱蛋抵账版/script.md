# S32 雪夜龙娘抱蛋抵账版（S31 改版 · 只做好结局）

> 状态：**v2 已出（按用户两条意见改），主观画面待用户过目**（2026-11-30）
> 现行成片：`S32_雪夜龙娘抱蛋抵账_烤蛋验龙娘孵龙_成功终版_v2.mp4`（28.82s / 720×1280@30fps / -16.3 LUFS / 真峰值 -1.5 dBFS / 13.5 MB）
> 旧版保留：`..._成功终版_v1.mp4`（31.32s，未动）。v1 的脚本原文在本文末「v1 存档」。
> 过程稿：`D:\KB_广告过程稿\S32\`（v2 片段 `clips\v2_*.mp4`、关键帧 `frames_raw\v2_*.png`、提示词 `prompts_v2\`、`assemble_v2.py`、`timeline_v2.json`、验收帧 `qa2\`）

## 一、v2 改了什么（对应用户原话）

| 用户意见 | v2 做法 |
|---|---|
| 「第一幕放大镜扫不出东西就很怪，应该扫出一丝火光」 | 镜头 B 重做：肉眼看仍是灰石蛋，放大镜移到最大那条裂缝上，**只在镜片圆内**看到缝底一点橙红余烬一明一灭。台词改成老板先嫌弃再起疑；去掉「指门外赶人」。HUD 第一道结果由红色 `2 GOLD · PLAIN GREY ROCK` 改为 `? ? ? · A SPARK INSIDE?!`。三道递进：镜内一丝火光 → 一烤裂纹全亮 → 扫人见龙尾龙角 |
| 「龙娘整体可以暴露一点穿着」 | A–E 全部重出：兜帽仍戴着，斗篷敞开披到肩后，里面直接是复用段那套红黑巴洛克束腰礼服（低方领、露锁骨与事业线）。**实际收到的档位见第四节** |

顺手修的 v1 问题：镜头 D 的粉色圆斑腮红没有了、眼睛不发光；新生成镜头的货架换成黄铜壶（无骷髅）；A–D 是同一颗圆石蛋；镜头 D 首帧直接留出头顶空间，不再整帧下移补边；第三道结果提前到 11.6s，整片 28.8s。

## 二、分幕时间轴（v2 成片实测）

| 时间 | 幕 | 画面 | 台词（Seedance 2.5 原生英文，whisper 核对） | HUD / 结果时刻 |
|---|---|---|---|---|
| 0.00–3.20 | A 雪夜拍门 | 玻璃门外雪夜，红发兜帽龙娘一手拍玻璃、一手抱灰石蛋，随后把蛋抱到胸前给你看 | 她："Please, no coin. Take my egg." | `SNOW NIGHT · NO COIN / PAY WITH AN EGG?`；1.5s 出按钮，2.75s 点 `LET HER IN` |
| 3.20–6.93 | B 验证① 放大镜 | 放大镜从蛋左侧滑到中间裂缝，镜内缝底一点火光明灭；她凑近惊喜 | 老板："Just a rock. ...Wait. A spark?" 她："Warm it by the fire!" | **4.9s 出结果** `? ? ? · A SPARK INSIDE?!` + `SOMETHING GLOWS IN THE CRACK!` |
| 6.93–9.70 | C 验证② 炭火炉 | 炭炉贴着蛋，裂纹从靠炉一侧迅速全亮 | 她："See? It's alive!" | **7.5s 出结果** `50,000 G · IT'S ALIVE! DRAGON EGG!` |
| 9.70–13.43 | D 验证③ 扫她 | 放大镜先照柜台上的龙尾尖，沿画面右侧上移到兜帽，两只龙角顶出，她不好意思地笑 | 老板："A tail?" 她："Okay. I'm a dragon." | 10.0s `A TAIL?!` → **11.6s 出结果** `PRICELESS · TAIL + HORNS FOUND! SSR DRAGON!`；12.0s 出按钮，12.9s 点 `HIRE & BUY!` |
| 13.43–16.57 | E 孵龙 | 同一镜头内石蛋炸开、小红龙出壳，她抬手掀兜帽 | 无台词 | 13.9s 起绿栏 `+1B GOLD! JACKPOT!!` |
| 16.57–19.13 | F 效忠（复用 S27） | 掀下兜帽、小红龙落肩蹭脸、举金钥匙 | 原片 | 原片 |
| 19.13–28.82 | G 升级 + 片尾（复用） | `T4875` `TAVERN LV.1→LV.2` + 官方 `TAVERN LEGEND` 片尾 | 原片 | 原片 |

## 三、逐镜头路由表（video-keyframe-router）

| 镜头 | 固定项 | 起始 → 结束 | 最大风险 | 路线 | 关键帧 |
|---|---|---|---|---|---|
| A | 人物/礼服/蛋与柜台镜一致 | 拍玻璃 → 抱蛋到胸前 | 隔玻璃手指 | `F` | `frames/v2_01` |
| B | 镜外蛋全程不发光；火光只在镜片内 | 镜在蛋左侧（纯石头）→ 镜在裂缝上（缝底余烬） | 火光变成悬浮图标/整蛋发光 | `SE` | `frames/v2_02` → `v2_03` |
| C | 蛋壳保持灰石只裂纹发光 | 炉到位 → 裂纹全亮 | 直接破壳 | `F` | `frames/v2_04` |
| D | 龙尾龙角为实体；镜不经过身体；头顶留空 | 镜照龙尾 → 镜到兜帽、龙角顶出 | 发光眼/腮红圆斑 | `F` | `frames/v2_05` |
| E | 尾帧 = S27 20.6s 去 HUD 帧 | 裂纹蛋 → 出壳 + 掀帽 | 中途硬切换场景 | `SE` | `frames/v2_06` → `06_k6`（v1 已有） |
| F、G | 画面零改动 | — | — | 复用 | S27 成功终版 20.60s 起 |

## 四、衣着实际档位（如实）

- 提示词用的是服装结构词：`off-shoulder ... baroque gown with a structured gold-embroidered corset bodice and a low square neckline`，人物写明 `mature 28-year-old glamorous adult woman`。**没有被风控拦截，没有收档**，生图和 Seedance 均一次过审。
- 实际画面：低方领束腰礼服，锁骨和事业线明显（比复用段 S27 的领口略低一点）；**肩膀基本被敞开的斗篷和长卷发盖住，没有做到「露肩」**；无透视、无走光。放大镜全程不经过胸口，没有胸口特写。
- 这个尺度在买量平台审核上有没有风险我无法判断（S25 曾因低胸被 `T5482` 拒审过一次），需要用户/投放同学定夺。

## 五、复用、新生成与次数

- 复用：同 v1（S27 成功终版 20.60s 到结尾，重编码非流拷贝）；镜头 E 尾帧沿用 v1 的 `06_k6`。
- 新生成：A–E 五段全部重出。
- **v2 次数**：出图 **7 次**（上限 10；6 张一次过 + 孵化前首帧重出 1 次）；Seedance **6 次**（上限 8；5 段 + 孵化镜头重出 1 次）。零风控拦截。
- 弃用稿：`v2_k5_prehatch.png` + `v2_vE_hatch.mp4`（首帧里兜帽已经半掀、龙角全露，和上一镜接不上；出片在 1.4s 处硬切了场景、蛋变成白色光蛋）。改成兜帽戴好的首帧 `v2_k5b` 并在提示词里写明同一镜头不切，重出后正常。
- 累计（v1 + v2）：出图 13 次，Seedance 12 次。

## 六、后期

- 速度：A 1.25×（去掉开头 1.0s 静止）/ B 1.3× / C 1.15×（只取 0.2–3.4s）/ D 1.3× / E 1.5×。
- HUD、接缝白闪、2-Pass 净音链同 v1（`hud.py`；B/C 的 HUD 文案在 `assemble_v2.py`）。实测前 16.5s 新段与复用段合并后整片 -16.3 LUFS。

## 七、v2 提示词

### k2a 柜台基准/镜头 B 首帧（gpt；参考 v1 k2 + k6）

```
First-person shopkeeper POV across the same heavy dark oak tavern counter as the counter reference image (same warm candlelit tavern: stone fireplace glowing on the left, wooden shelves with brass goblets, brass boxes, an armillary sphere and a barrel on the right; replace the skull ornaments on the shelf with brass jugs). Behind the counter stands a mature 28-year-old glamorous adult woman with the same realistic face as the red-haired woman in the gown reference image (bright copper-red long wavy hair, amber-brown eyes, natural skin with only a natural subtle blush). She wears her dark brown weathered leather traveling cloak with the hood UP over her hair, but the cloak hangs OPEN, pushed back behind her shoulders and fastened only by a thin chain with a round bronze brooch at one side. Under the open cloak she wears the same gown as in the gown reference image: an elegant off-shoulder deep-red and black velvet baroque gown with a structured gold-embroidered corset bodice and a low square neckline, a small ruby pendant necklace; shoulders and collarbones visible. Tasteful and elegant, a few melting snowflakes on her hood and shoulders. IMPORTANT framing: the camera is a little further back than usual, so the top of her hood sits about one quarter of the way down from the top of the frame, with empty dark timber ceiling and an iron candle chandelier filling the top quarter of the image above her head. In the center of the counter sits the exact same egg as in the counter reference image: a large round watermelon-sized STONE EGG with rough grey-brown rock shell made of small flat stone scales and a few dark hairline cracks, no glow on it. Her two hands rest gently on the sides of the egg and she looks at the viewer with a hopeful, earnest little smile. From the bottom-right foreground enters ONE bare male right hand (five natural fingers) with a burgundy sleeve embroidered with gold thread, holding an ornate brass magnifying glass with a round clear lens over the LEFT part of the stone egg; through the lens we only see magnified plain dull grey rock scales. Ultra-realistic AAA Western dark-fantasy cinematic 3D CG (Unreal Engine 5 film quality, realistic adult bone structure and skin, heavy oak tavern, warm oil-lamp light, 35mm shallow depth of field; NOT cartoon, NOT anime, NOT chibi, NOT doll-faced). Vertical 9:16 full-frame composition. Calm, cozy, friendly mood, nothing scary, NO skulls anywhere. Absolutely NO text, NO letters, NO numbers, NO UI panels, NO buttons, NO speech bubbles, NO watermark anywhere.
```

### k2b 镜头 B 尾帧（参考 k2a）

```
Keep the exact same scene, camera, framing, headroom above her hood and lighting as the first reference image: same shopkeeper POV, same oak counter, same fireplace on the left, same brass shelves and barrel on the right (no skulls), same chandelier in the empty top quarter of the frame, and the exact same woman (same face, same copper-red wavy hair under the same raised hood, same open dark cloak pushed behind her shoulders, same off-shoulder deep-red and black baroque gown with gold-embroidered corset bodice and low square neckline, same position behind the counter). The stone egg is the exact same round grey-brown scaly stone egg. ONLY CHANGE: the shopkeeper's hand has moved the brass magnifying glass to the CENTER of the stone egg, right over its biggest dark crack. INSIDE the round lens only, the magnified crack is deep and dark and at the very bottom of the crack there is one small faint orange-red ember glint, like a tiny live coal glowing deep inside the stone (physically inside the crack, small and subtle, not an icon, not a hologram). Everywhere outside the lens the egg is still completely dull grey rock with no glow. The woman has leaned slightly forward, eyebrows raised, hopeful excited smile, looking down at the lens. Ultra-realistic AAA Western dark-fantasy cinematic 3D CG (Unreal Engine 5 film quality, realistic adult bone structure and skin, heavy oak tavern, warm oil-lamp light, 35mm shallow depth of field; NOT cartoon, NOT anime, NOT chibi, NOT doll-faced). Vertical 9:16 full-frame composition. Calm, cozy, friendly mood, nothing scary, NO skulls anywhere. Absolutely NO text, NO letters, NO numbers, NO UI panels, NO buttons, NO speech bubbles, NO watermark anywhere.
```

### k1 雪夜玻璃门（参考 v1 k1 + k2a）

```
View from inside a warm medieval tavern looking out through the same diamond-lattice leaded glass door with dark oak frame as in the door reference image (same composition, same snowy night village with warm lantern windows, falling snow, same lit candle at the bottom-left inside). Standing right outside, close to the glass, is a mature 28-year-old glamorous adult woman with the same realistic face as the red-haired woman in the second reference image (bright copper-red long wavy hair, amber-brown eyes, natural skin with only a natural subtle blush). She wears her dark brown weathered leather traveling cloak with the hood UP over her hair, but the cloak hangs OPEN, pushed back behind her shoulders and fastened only by a thin chain with a round bronze brooch at one side. Under the open cloak she wears the same gown as in the second reference image: an elegant off-shoulder deep-red and black velvet baroque gown with a structured gold-embroidered corset bodice and a low square neckline, a small ruby pendant necklace; shoulders and collarbones visible. Tasteful and elegant; fresh snow has settled on her hood and on her shoulders, small breath mist on the glass. She hugs the exact same egg as in the second reference image: a large round watermelon-sized STONE EGG with rough grey-brown rock shell made of small flat stone scales and a few dark hairline cracks (no glow) against her waist with her left arm, low in the frame, and presses her right palm flat on the glass, looking in with a hopeful, pleading, slightly shy smile. Hands have five natural fingers. The egg is clearly readable in the lower-middle of the frame. References: first image = door scene and pose, second image = her face, hair, cloak, gown and the stone egg. Ultra-realistic AAA Western dark-fantasy cinematic 3D CG (Unreal Engine 5 film quality, realistic adult bone structure and skin, heavy oak tavern, warm oil-lamp light, 35mm shallow depth of field; NOT cartoon, NOT anime, NOT chibi, NOT doll-faced). Vertical 9:16 full-frame composition. Calm, cozy, friendly mood, nothing scary, NO skulls anywhere. Absolutely NO text, NO letters, NO numbers, NO UI panels, NO buttons, NO speech bubbles, NO watermark anywhere.
```

### k3 炭火炉（参考 k2a）

```
Keep the exact same scene, camera, framing, headroom above her hood and lighting as the first reference image: same shopkeeper POV, same oak counter, same fireplace on the left, same brass shelves and barrel on the right (no skulls), same chandelier in the empty top quarter of the frame, and the exact same woman (same face, same copper-red wavy hair under the same raised hood, same open dark cloak pushed behind her shoulders, same off-shoulder deep-red and black baroque gown with gold-embroidered corset bodice and low square neckline, same position behind the counter). The stone egg is the exact same round grey-brown scaly stone egg. CHANGES: no magnifying glass and no right hand. The stone egg sits on the counter slightly right of center, still dull rock with NO glow. Directly beside it on its left sits a small round black cast-iron charcoal brazier bowl on three short legs, full of glowing orange-red hot coals with a few tiny sparks, its warm light on the egg's side. ONE bare male left hand (five natural fingers) with a burgundy gold-embroidered sleeve enters from the bottom-left foreground, gripping the brazier's iron ring handle as it finishes sliding the brazier against the egg. The woman leans forward a little, both hands on the counter edge, watching the egg with an excited hopeful smile. Ultra-realistic AAA Western dark-fantasy cinematic 3D CG (Unreal Engine 5 film quality, realistic adult bone structure and skin, heavy oak tavern, warm oil-lamp light, 35mm shallow depth of field; NOT cartoon, NOT anime, NOT chibi, NOT doll-faced). Vertical 9:16 full-frame composition. Calm, cozy, friendly mood, nothing scary, NO skulls anywhere. Absolutely NO text, NO letters, NO numbers, NO UI panels, NO buttons, NO speech bubbles, NO watermark anywhere.
```

### k4 放大镜照龙尾（参考 k2a）

```
Keep the exact same scene, camera, framing, headroom above her hood and lighting as the first reference image: same shopkeeper POV but with the camera pulled further BACK so the woman appears smaller and the top of her hood is ONE THIRD of the way down from the top of the frame (a wide band of empty dark ceiling with the chandelier above her head, room for horns), same oak counter, same fireplace on the left, same brass shelves and barrel on the right (no skulls), same chandelier in the empty top quarter of the frame, and the exact same woman (same face, same copper-red wavy hair under the same raised hood, same open dark cloak pushed behind her shoulders, same off-shoulder deep-red and black baroque gown with gold-embroidered corset bodice and low square neckline, same position behind the counter). The stone egg is the exact same round grey-brown scaly stone egg. CHANGES: the stone egg now sits on the LEFT part of the counter and its hairline cracks glow with warm molten gold-red light from inside (the rock shell itself stays grey). The woman stands upright behind the counter with a sheepish, caught-out innocent little smile, eyes glancing sideways, hands clasped in front of her waist, natural subtle blush only (no pink circles), normal human eyes with no glow. Her hood is still up and smooth. On the RIGHT side of the counter top, a slender dark-crimson scaly dragon TAIL TIP (real reptile scales, small arrow-shaped tip, physically real, not glowing) has slipped out from behind her and rests curled on the wood. ONE bare male right hand (five natural fingers) with a burgundy gold-embroidered sleeve enters from the bottom-right foreground holding the same ornate brass magnifying glass low over the tail tip; through the round lens the crimson scales are clearly magnified. Ultra-realistic AAA Western dark-fantasy cinematic 3D CG (Unreal Engine 5 film quality, realistic adult bone structure and skin, heavy oak tavern, warm oil-lamp light, 35mm shallow depth of field; NOT cartoon, NOT anime, NOT chibi, NOT doll-faced). Vertical 9:16 full-frame composition. Calm, cozy, friendly mood, nothing scary, NO skulls anywhere. Absolutely NO text, NO letters, NO numbers, NO UI panels, NO buttons, NO speech bubbles, NO watermark anywhere.
```

### k5b 待孵首帧定稿（参考 k2a + k6）

```
Keep the exact same scene, camera, framing, headroom above her hood and lighting as the first reference image: same shopkeeper POV, same oak counter, same fireplace on the left, same brass shelves and barrel on the right (no skulls), same chandelier in the empty top quarter of the frame, and the exact same woman (same face, same copper-red wavy hair under the same raised hood, same open dark cloak pushed behind her shoulders, same off-shoulder deep-red and black baroque gown with gold-embroidered corset bodice and low square neckline, same position behind the counter). The stone egg is the exact same round grey-brown scaly stone egg. Use the second reference image only for the layout of the gold sack, the golden key and the two male hands. CHANGES: no magnifying glass. The same round stone egg sits in the CENTER of the counter, now covered in wide bright cracks blazing molten gold-red light from inside, a few glowing sparks rising, about to hatch (still closed, no creature visible). Her dark hood is still fully UP over her head and hair exactly as in the first reference image, and only two small dark curved horn TIPS poke up through the top of the hood fabric (the hood is NOT pushed back, the horns are mostly hidden inside the hood). She smiles a warm, delighted, friendly smile with normal human eyes (no glow), looking down at the egg, both hands resting on the counter edge beside the egg. On the LEFT of the counter sits a burlap sack overflowing with gold coins, pushed forward by ONE bare male left hand at the left edge of the frame. At the bottom-right foreground ONE bare male right hand with a burgundy gold-embroidered sleeve rests on the counter holding a small glowing golden key. All hands have five natural fingers. Ultra-realistic AAA Western dark-fantasy cinematic 3D CG (Unreal Engine 5 film quality, realistic adult bone structure and skin, heavy oak tavern, warm oil-lamp light, 35mm shallow depth of field; NOT cartoon, NOT anime, NOT chibi, NOT doll-faced). Vertical 9:16 full-frame composition. Calm, cozy, friendly mood, nothing scary, NO skulls anywhere. Absolutely NO text, NO letters, NO numbers, NO UI panels, NO buttons, NO speech bubbles, NO watermark anywhere.
```

### 镜头 A（seadance25，首帧，5s，9:16，720p）

```
0.0-1.8s: Outside the snowy glass door, the hooded woman knocks twice on the glass with her open palm, shivering slightly, snow falling behind her, and says quickly in a warm pleading voice: "Please! No coin... take my egg?" 1.8-5.0s: she takes her hand off the glass and lifts the big grey stone egg up with both arms, holding it close to the glass at chest height to show it, with a hopeful shy smile, breath misting. The candle flame flickers in the foreground. ONE continuous uncut single-take shot, LOCKED static camera, no cuts, no zoom. Ultra-realistic Western dark-fantasy cinematic 3D CG. She is a mature 28-year-old adult woman; keep her face, copper-red hair, raised hood, open cloak, elegant off-shoulder baroque gown and the whole scene exactly as in the first frame, her clothing stays in place and unchanged. Normal human eyes with NO glow, natural subtle blush only, NO pink circles on the cheeks. Friendly cozy comedic tone, nothing scary. NO text, NO subtitles, NO captions, NO UI, NO floating icons or holograms, no extra props or extra people appear. All hands keep five natural fingers. Audio: clean studio dialogue in natural English, minimal crisp SFX, zero background hiss, no music.
```

### 镜头 B（首帧 k2a + 尾帧 k2b）

```
0.0-1.6s: The shopkeeper's bare right hand slides the brass magnifying glass from the left part of the stone egg to its center crack; through the lens only plain dull grey rock is magnified. A gruff middle-aged male shopkeeper voice (off-screen) mutters, unimpressed: "Just a rock..." 1.6-3.4s: the lens stops over the big dark crack, and INSIDE the lens only, a tiny faint orange-red ember glint deep in the crack pulses brighter and dimmer, like a live coal breathing (outside the lens the egg stays completely dull grey rock, no glow). The male voice, suddenly curious: "...wait. A spark?" 3.4-5.0s: the woman leans forward with a hopeful excited smile and says: "Warm it by the fire!" The hand keeps the lens steady, ending exactly on the last frame. The magnifying glass never moves above the egg and never passes in front of her body. ONE continuous uncut single-take shot, LOCKED static camera, no cuts, no zoom. Ultra-realistic Western dark-fantasy cinematic 3D CG. She is a mature 28-year-old adult woman; keep her face, copper-red hair, raised hood, open cloak, elegant off-shoulder baroque gown and the whole scene exactly as in the first frame, her clothing stays in place and unchanged. Normal human eyes with NO glow, natural subtle blush only, NO pink circles on the cheeks. Friendly cozy comedic tone, nothing scary. NO text, NO subtitles, NO captions, NO UI, NO floating icons or holograms, no extra props or extra people appear. All hands keep five natural fingers. Audio: clean studio dialogue in natural English, minimal crisp SFX, zero background hiss, no music.
```

### 镜头 C（首帧 k3）

```
0.0-0.8s: The shopkeeper's bare left hand lets go of the small iron charcoal brazier and withdraws out of the bottom-left of the frame; the coals flare brighter orange. 0.8-3.0s: warmed by the coals, the grey stone egg's hairline cracks quickly start to GLOW from inside, molten gold-red light spreading crack by crack from the side nearest the brazier across the whole egg, a few small sparks drifting up, and the egg gives a tiny wobble. The woman beams and says excitedly: "See? It's alive!" 3.0-5.0s: the cracks glow steadily bright gold-red (the rock shell itself stays grey and closed, no creature visible), and a gruff middle-aged male shopkeeper voice (off-screen) gasps: "A dragon egg!" ONE continuous uncut single-take shot, LOCKED static camera, no cuts, no zoom. Ultra-realistic Western dark-fantasy cinematic 3D CG. She is a mature 28-year-old adult woman; keep her face, copper-red hair, raised hood, open cloak, elegant off-shoulder baroque gown and the whole scene exactly as in the first frame, her clothing stays in place and unchanged. Normal human eyes with NO glow, natural subtle blush only, NO pink circles on the cheeks. Friendly cozy comedic tone, nothing scary. NO text, NO subtitles, NO captions, NO UI, NO floating icons or holograms, no extra props or extra people appear. All hands keep five natural fingers. Audio: clean studio dialogue in natural English, minimal crisp SFX, zero background hiss, no music.
```

### 镜头 D（首帧 k4）

```
0.0-1.0s: The shopkeeper's bare right hand holds the brass magnifying glass over the crimson scaly tail tip on the counter; the tail tip twitches and curls like a cat's tail. A gruff middle-aged male shopkeeper voice (off-screen) says quickly, puzzled: "A tail?" 1.0-2.4s: the hand quickly raises the magnifying glass straight UP along the far right side of the frame, beside her arm and shoulder (it stays at the side of the frame, it never passes in front of her body), up to the top of her hood. 2.4-3.4s: as the lens reaches the hood, two dark curved horn tips physically push up and poke through the top of the hood fabric into the empty space above her head, the tail tip slips back out of sight, and she gives a sheepish caught-out grin with a small shrug. 3.4-5.0s: she says with an embarrassed little laugh: "Okay. I'm a dragon." The glowing cracked egg stays on the left of the counter. ONE continuous uncut single-take shot, LOCKED static camera, no cuts, no zoom. Ultra-realistic Western dark-fantasy cinematic 3D CG. She is a mature 28-year-old adult woman; keep her face, copper-red hair, raised hood, open cloak, elegant off-shoulder baroque gown and the whole scene exactly as in the first frame, her clothing stays in place and unchanged. Normal human eyes with NO glow, natural subtle blush only, NO pink circles on the cheeks. Friendly cozy comedic tone, nothing scary. NO text, NO subtitles, NO captions, NO UI, NO floating icons or holograms, no extra props or extra people appear. All hands keep five natural fingers. Audio: clean studio dialogue in natural English, minimal crisp SFX, zero background hiss, no music.
```

### 镜头 E 定稿（首帧 k5b + 尾帧 k6）

```
0.0-1.0s: The glowing cracked stone egg in the center of the counter shakes hard under her hands, its cracks blazing brighter gold; she lets go of it. 1.0-2.4s: in the SAME continuous shot (no cut, no scene change, she keeps her hood up), the grey stone shell bursts apart in a bright burst of golden sparks into broken shell halves that are pale cream on the inside and fall onto the counter, and a cute chubby crimson baby dragon with big amber eyes, small dark horns, tan belly and little wings pops out and sits on the counter, chirping happily. 2.4-5.0s: the woman laughs warmly, raises both hands to her hood and lifts the dark hood up and back, revealing her full dark curved horns and her copper-red wavy hair, eyes closed in a delighted smile, ending exactly on the composition of the last frame. The shopkeeper's hands stay at the gold sack on the left and the glowing golden key on the right. Sounds: eggshell crack, sparkle chime, a cute baby dragon chirp, the woman's soft happy laugh. ONE continuous uncut single-take shot, LOCKED static camera, no cuts, no zoom. Ultra-realistic Western dark-fantasy cinematic 3D CG. She is a mature 28-year-old adult woman; keep her face, copper-red hair, open cloak, elegant off-shoulder baroque gown and the whole scene exactly as in the first frame, her gown stays in place and unchanged. Normal human eyes with NO glow, natural subtle blush only, NO pink circles on the cheeks. Friendly cozy comedic tone, nothing scary. NO text, NO subtitles, NO captions, NO UI, NO floating icons or holograms, no extra props or extra people appear. All hands keep five natural fingers. Audio: clean studio dialogue in natural English, minimal crisp SFX, zero background hiss, no music.
```

## 八、v2 已知问题（如实）

1. 「露肩」没做到，只做到低领（见第四节）；尺度的审核风险未验证。
2. 镜头 D 机位比其它柜台镜头拉得远（为给龙角留空间），C→D、D→E 切换时人物大小会跳一下。
3. D 结尾龙角已经完整顶出兜帽，E 开头又只露两个小角尖，接缝处龙角大小不连贯。
4. 镜头 B 的火光在镜片内偏亮偏大，不算「一丝」，更像一小团炭火；但确实只在镜片内，镜外蛋不发光。
5. 镜头 C、D 里她有几帧表情偏夸张（瞪眼张嘴笑）；A 开头她是微笑而不是冻得发抖。
6. 台词 "A dragon egg!"（老板）在 C 段被裁掉了，以换节奏；E 段无台词。
7. 复用的 S27 尾段货架上仍有黄铜骷髅摆件（19s 前后可见），要去掉就得改动复用段。
8. E→S27 接缝仍靠 3 帧暖白闪过渡；礼服已是同一套，但斗篷内衬从深色变成红缎面。
9. 开场按钮压在她抱蛋的位置上；HUD 英文为本片新写，未经本地化审校。
10. 配音我只做了文字识别核对，没法真听，音色与情绪需要人耳确认。

---

# v1 存档（原脚本原文）

# S32 雪夜龙娘抱蛋抵账版（S31 改版 · 只做好结局）

> 状态：**成片 v1 已出，主观画面待用户过目**（2026-11-30）
> 成片：`S32_雪夜龙娘抱蛋抵账_烤蛋验龙娘孵龙_成功终版_v1.mp4`（31.32s / 720×1280@30fps / -16.3 LUFS / 13.7 MB）
> 过程稿（原始片段、试错、脚本、HUD 代码、ASR）：`D:\KB_广告过程稿\S32\`

## 一、为什么这么改（对 S31 的三处病根）

| S31 病根（3 秒播放 33% / 15 秒 18%） | S32 的改法 |
|---|---|
| 吸血鬼题材，不懂设定看不懂 | 换成**当铺抵账**：没钱住店、拿一颗石头蛋抵，老板在验货——零设定门槛 |
| 前 15 秒用了倒带，结果迟迟不出 | 15 秒前连出**三道「验 → 立刻出结果」**（5.0s / 9.1s / 14.7s），全片零倒带 |
| 偏恋爱攻略 | 全程鉴宝估价框架（PAWN VALUE 从 `2 GOLD` → `50,000 G` → `PRICELESS`），零亲亲零卧房 |

三道验证各用不同物理动作（防同质化）：放大镜看蛋 → 炭火炉烤蛋 → 放大镜由下往上扫人。

## 二、分幕时间轴（成片实测）

| 时间 | 幕 | 画面 | 台词（Seedance 2.5 原生英文） | HUD |
|---|---|---|---|---|
| 0.00–3.77 | A 雪夜拍门 | 菱格玻璃门外雪夜，兜帽龙娘单臂抱灰石蛋、手掌拍玻璃，随后双手把蛋举到玻璃前 | 她："Please! No coin... but take my egg!" | 顶栏 `SNOW NIGHT · NO COIN / PAY WITH AN EGG?`；1.7s 出按钮，3.15s 点 `LET HER IN` |
| 3.77–7.97 | B 验证① 放大镜看蛋 | 柜台上放大镜横扫石蛋，镜内只是灰石头；老板手指门外；她急忙抱住蛋 | 老板："Hmm. Plain grey rock. Two gold. Out." 她："Wait! Warm it by the fire!" | **5.0s 出结果**：顶栏变红 `2 GOLD · PLAIN GREY ROCK!` + 红条 `JUST A ROCK · SHOW HER THE DOOR?` |
| 7.97–11.70 | C 验证② 炭火炉烤蛋 | 老板把铁炭炉推到蛋边后撤手，裂纹从靠炉一侧逐条透出金红光 | 她："See? It's alive!" 老板："It's glowing!" | **9.1s 出结果**：`50,000 G · IT'S ALIVE! DRAGON EGG!` + 金条 `CRACKS GLOW GOLD · REAL DRAGON EGG!` |
| 11.70–15.87 | D 验证③ 放大镜扫她 | 放大镜先照柜台上露出的龙尾尖，再沿她身侧上移到兜帽，两只龙角顶出兜帽，她红着脸笑 | 老板："Hold on... a tail?" 她："...Okay. I'm a dragon." | 13.0s `A TAIL?!` → **14.7s 出结果** `PRICELESS · TAIL + HORNS FOUND! SSR DRAGON!`；14.9s 出 `KICK OUT! / HIRE & BUY!`，15.55s 点 `HIRE & BUY!` |
| 15.87–19.07 | E 孵龙 | 推上金币袋与金钥匙，裂纹蛋炸开，孵出小红龙，她开始掀兜帽 | 无台词（蛋壳碎裂、小龙叫声） | 17.07s 起换成与 S27 同款绿栏 `+1B GOLD! JACKPOT!!` + `SSR DRAGON EMPRESS RECRUITED!` |
| 19.07–21.63 | F 效忠（复用 S27） | 掀下兜帽露龙角红发、巴洛克礼服，小红龙落肩蹭脸，举金钥匙 | 原片音轨 | 原片 HUD |
| 21.63–31.32 | G 升级 + 片尾（复用） | `T4875` `TAVERN LV.1→LV.2` 酒馆升级 + 官方 `TAVERN LEGEND` 片尾 | 原片音轨 | 原片 |

## 三、逐镜头路由表（video-keyframe-router）

| 镜头 | 视觉目的 | 固定项 | 起始 → 结束 | 最大风险 | 路线 | 参考文件 | 验收帧 |
|---|---|---|---|---|---|---|---|
| A | 3 秒钩子：雪夜 + 美女 + 一颗怪蛋 | 龙娘脸/兜帽与 S27 一致；蛋必须看得清 | 拍玻璃 → 举蛋 | 隔玻璃手指变形 | `F` | `frames/01_k1` | 0 / 1.5 / 3.0 / 3.70 |
| B | 验证①=灰石头 | 柜台场景、老板红袖裸手（对齐 S27）、蛋全程不发光 | 放大镜在蛋上 → 手指门外、她抱蛋 | 放大镜/手穿帮；蛋提前发光 | `F` | `frames/02_k2` | 3.83 / 5.3 / 7.90 |
| C | 验证②=活的龙蛋 | 炭炉在蛋左侧；蛋壳保持灰石、只裂纹发光 | 炉推到位 → 裂纹全亮 | 悬浮发光图标（已禁）；蛋直接破壳 | `F` | `frames/03_k3` | 8.03 / 9.6 / 11.63 |
| D | 验证③=她是龙 | 龙尾/龙角必须是实体（非全息）；放大镜不经过胸口 | 镜照龙尾 → 镜到兜帽、龙角顶出 | 发光眼显凶；龙角被顶栏挡住 | `F` + `PC`（整帧下移 120px 让龙角露出顶栏） | `frames/04_k4` | 11.76 / 13.0 / 14.9 / 15.80 |
| E | 孵龙并无缝接 S27 | 尾帧构图必须等于 S27 20.6s 那一帧 | 裂纹蛋 → 小红龙出壳、掀帽 | 发色/礼服从深到红的过渡；接缝跳 | `SE` | `frames/05_k5` → `frames/06_k6` | 15.93 / 17.4 / 19.00 / 19.10 |
| F、G | 好结局 + 升级 + 片尾 | 画面内容零改动 | — | — | 复用（不生成） | S27 成功终版 20.60s 起到结尾 | 20.5 / 21.60 / 21.70 / 31.0 |

## 四、复用与新生成

- **复用**：S27 成功终版 `20.60s → 33.05s`（掀兜帽效忠 2.56s + `T4875` 升级尾段与官方片尾 9.69s），画面内容零改动，随整片做了一次重编码（非流拷贝）。人物、老板手、柜台场景的参考帧取自 S27；雪夜玻璃门构图参考取自 S31 开场帧。
- **新生成**：镜头 A–E 共 5 段 Seedance 2.5（各 5s，后期裁切并 1.15–1.25 倍速），6 张 gpt 关键帧。
- **次数**：Seedance **6 次**（5 段各一次过 + 镜头 D 重出 1 次去掉发光眼；上限 8）；生图 **6 次**（全部一次过；上限 12）。零风控拦截。
- 弃用稿：`D:\KB_广告过程稿\S32\clips\vD_scan.mp4`（龙娘双眼强发光，判定偏凶，换成 `vD2_scan.mp4`）。

## 五、后期

- 速度：A 1.25× / B 1.2× / C 1.2×（去掉开头 0.5s）/ D 1.15× / E 1.25×（去掉开头 1.0s）。
- HUD：PIL 逐帧绘制，样式对齐 S27（顶部双栏、奶油色气泡、红绿按钮、绿色缎带横幅），代码 `D:\KB_广告过程稿\S32\hud.py`、`assemble.py`、时间点 `timeline.json`。
- E → S27 接缝：E 末 3 帧暖白闪。
- 音频：新段 `highpass 85 → afftdn nr=16 nf=-28 → lowpass 13k → EQ 3.2k +1.5dB` → 2-pass `loudnorm linear` → 与 S27 尾段拼接 → 整片再 2-pass `loudnorm linear` + `alimiter 0.92` → 微调增益。实测整片 -16.3 LUFS、真峰值 -1.3 dBFS；前 19s 新段 -16.3、复用段 -16.1。
- 台词用 whisper 逐段识别核对过，与脚本一致。

## 六、提示词

通用风格尾缀（生图）：

```
Ultra-realistic AAA Western dark-fantasy cinematic 3D CG (Unreal Engine 5 film quality, realistic adult bone structure and skin, heavy oak tavern, warm oil-lamp light, 35mm shallow depth of field; NOT cartoon, NOT anime, NOT chibi, NOT doll-faced). Vertical 9:16 full-frame composition. Calm, cozy, friendly mood, nothing scary. Absolutely NO text, NO letters, NO numbers, NO UI panels, NO buttons, NO speech bubbles, NO watermark anywhere.
```

### k1 雪夜玻璃门（gpt；参考 S31 0.4s 帧 + S27 9.5s 帧）

```
View from inside a warm medieval tavern looking out through a diamond-lattice leaded glass door with dark oak frame (same door composition as the glass-door reference image, but remove every UI element, bar, button and speech bubble from it). Outside is a snowy winter night: heavy falling snowflakes, deep blue dusk, distant warm lantern windows of a snowy village. Standing right outside, close to the glass, is the exact same mature 28-year-old woman as in the tavern reference image (same realistic European face, long dark auburn wavy hair, warm amber-brown eyes, wearing the same deep-hooded weathered dark brown leather traveling cloak with the round bronze brooch; the cloak is clasped closed high at the collarbone, she is fully clothed and modestly covered), her hood and shoulders dusted with fresh snow, small breath mist on the glass. She hugs a large rough cracked grey-brown STONE EGG (about the size of a watermelon, dull rock texture, a few dark hairline cracks, no glow) against her chest with her left arm, and presses her right palm flat on the glass, looking in with a hopeful, pleading, slightly shy smile. Her hands are natural with five fingers. In the inside foreground: the edge of the oak door frame and one lit candle at the bottom-left corner. The egg is clearly visible and readable in the lower-middle of the frame. Ultra-realistic AAA Western dark-fantasy cinematic 3D CG (Unreal Engine 5 film quality, realistic adult bone structure and skin, heavy oak tavern, warm oil-lamp light, 35mm shallow depth of field; NOT cartoon, NOT anime, NOT chibi, NOT doll-faced). Vertical 9:16 full-frame composition. Calm, cozy, friendly mood, nothing scary. Absolutely NO text, NO letters, NO numbers, NO UI panels, NO buttons, NO speech bubbles, NO watermark anywhere.
```

### k2 柜台放大镜看蛋（gpt；参考 S27 9.5s 帧）

```
First-person shopkeeper POV across the same heavy dark oak tavern counter as the reference image (same warm candlelit tavern: stone fireplace glowing on the left, shelves with brass trinkets and a barrel on the right). REMOVE the brass arch scanner machine entirely: the counter top is clear. Behind the counter stands the exact same mature 28-year-old woman as in the tavern reference image (same realistic European face, long dark auburn wavy hair, warm amber-brown eyes, wearing the same deep-hooded weathered dark brown leather traveling cloak with the round bronze brooch; the cloak is clasped closed high at the collarbone, she is fully clothed and modestly covered), a few melting snowflakes on her hood and shoulders, both hands gently resting on the sides of a large rough cracked grey-brown STONE EGG (watermelon-sized, dull rock texture, dark hairline cracks, no glow at all) which sits in the center of the counter. She looks at the viewer with a hopeful, earnest expression. From the bottom-right foreground enters ONE bare male right hand (five natural fingers) with a burgundy sleeve embroidered with gold thread, holding an ornate brass magnifying glass with a round clear lens, held just in front of the stone egg; through the lens the egg surface is simply magnified plain dull grey rock. Ultra-realistic AAA Western dark-fantasy cinematic 3D CG (Unreal Engine 5 film quality, realistic adult bone structure and skin, heavy oak tavern, warm oil-lamp light, 35mm shallow depth of field; NOT cartoon, NOT anime, NOT chibi, NOT doll-faced). Vertical 9:16 full-frame composition. Calm, cozy, friendly mood, nothing scary. Absolutely NO text, NO letters, NO numbers, NO UI panels, NO buttons, NO speech bubbles, NO watermark anywhere.
```

### k3 炭火炉（gpt；参考 k2）

```
Keep the exact same scene, camera, framing and lighting as the first reference image: same first-person shopkeeper POV across the same dark oak tavern counter, same fireplace on the left, same shelves, skulls-free brass trinkets and barrel on the right, same chandelier, and the exact same mature 28-year-old hooded woman (same face, same long dark auburn wavy hair, same dark brown hooded embroidered cloak with round bronze brooch, fully clothed and modestly covered, same position behind the counter). CHANGES: the magnifying glass and the right hand are gone. The large rough cracked grey-brown stone egg still sits on the counter, shifted slightly right of center, still dull rock with NO glow. Directly beside it on its left, on the counter, sits a small round black cast-iron charcoal brazier bowl on three short legs, full of glowing orange-red hot coals with a few tiny sparks, its warm light falling on the egg's side. ONE bare male left hand (five natural fingers) with a burgundy gold-embroidered sleeve enters from the bottom-left foreground, gripping the brazier's iron side handle as it finishes sliding the brazier against the egg. The woman leans forward eagerly, both hands on the counter edge, watching the egg with an excited hopeful smile. Ultra-realistic AAA Western dark-fantasy cinematic 3D CG (Unreal Engine 5 film quality, realistic adult bone structure and skin, heavy oak tavern, warm oil-lamp light, 35mm shallow depth of field; NOT cartoon, NOT anime, NOT chibi, NOT doll-faced). Vertical 9:16 full-frame composition. Calm, cozy, friendly mood, nothing scary. Absolutely NO text, NO letters, NO numbers, NO UI panels, NO buttons, NO speech bubbles, NO watermark anywhere.
```

### k4 放大镜照龙尾（gpt；参考 k2）

```
Keep the exact same scene, camera, framing and lighting as the first reference image: same first-person shopkeeper POV across the same dark oak tavern counter, same fireplace on the left, same shelves, skulls-free brass trinkets and barrel on the right, same chandelier, and the exact same mature 28-year-old hooded woman (same face, same long dark auburn wavy hair, same dark brown hooded embroidered cloak with round bronze brooch, fully clothed and modestly covered, same position behind the counter). CHANGES: the stone egg now sits on the LEFT part of the counter and its hairline cracks glow with warm molten gold-red light from inside (the rock shell itself stays grey). The woman stands upright behind the counter with a sheepish, caught-out innocent little smile, eyes glancing sideways, hands clasped in front of her. On the RIGHT side of the counter top, a slender dark-crimson scaly dragon TAIL TIP (real reptile scales, small arrow-shaped tip, physically real, not glowing, not a hologram) has slipped out from beneath her cloak and rests curled on the wood. ONE bare male right hand (five natural fingers) with a burgundy gold-embroidered sleeve enters from the bottom-right foreground holding the same ornate brass magnifying glass low over the tail tip; through the round lens the crimson scales are clearly magnified. Her hood is still up and smooth. Ultra-realistic AAA Western dark-fantasy cinematic 3D CG (Unreal Engine 5 film quality, realistic adult bone structure and skin, heavy oak tavern, warm oil-lamp light, 35mm shallow depth of field; NOT cartoon, NOT anime, NOT chibi, NOT doll-faced). Vertical 9:16 full-frame composition. Calm, cozy, friendly mood, nothing scary. Absolutely NO text, NO letters, NO numbers, NO UI panels, NO buttons, NO speech bubbles, NO watermark anywhere.
```

### k5 裂纹蛋待孵（gpt；参考 k2 + k6）

```
Keep the exact same scene, camera, framing and lighting as the first reference image: same first-person shopkeeper POV across the same dark oak tavern counter, same fireplace on the left, same shelves, skulls-free brass trinkets and barrel on the right, same chandelier, and the exact same mature 28-year-old hooded woman (same face, same long dark auburn wavy hair, same dark brown hooded embroidered cloak with round bronze brooch, fully clothed and modestly covered, same position behind the counter). Use the second reference image only for the layout of the counter props and the hands. CHANGES: no magnifying glass. The large grey stone egg stands upright in the CENTER of the counter, covered in wide bright cracks blazing molten gold-red light from inside, a few glowing sparks rising, about to hatch (still closed, no creature visible). The woman is still wearing her dark hood UP, but two dark curved horn tips now poke up through the top of the hood, and her amber eyes glow softly warm; she smiles a warm, delighted, friendly smile, both hands raised near the edges of her hood. On the LEFT of the counter sits a burlap sack overflowing with gold coins, pushed forward by ONE bare male left hand at the left edge of the frame. At the bottom-right foreground ONE bare male right hand with a burgundy gold-embroidered sleeve rests on the counter holding a small glowing golden key. All hands have five natural fingers. Ultra-realistic AAA Western dark-fantasy cinematic 3D CG (Unreal Engine 5 film quality, realistic adult bone structure and skin, heavy oak tavern, warm oil-lamp light, 35mm shallow depth of field; NOT cartoon, NOT anime, NOT chibi, NOT doll-faced). Vertical 9:16 full-frame composition. Calm, cozy, friendly mood, nothing scary. Absolutely NO text, NO letters, NO numbers, NO UI panels, NO buttons, NO speech bubbles, NO watermark anywhere.
```

### k6 孵出掀帽尾帧（gpt；S27 20.6s 帧去 HUD）

```
Edit the reference image: keep EVERYTHING in the scene pixel-faithful and identical (the same smiling red-haired horned woman lifting her dark hood with both hands, same red-and-black baroque gown and cloak, same cute crimson baby dragon sitting on the counter among pale broken eggshell halves, same burlap sack of gold coins on the left, same glowing golden key and the same male hand with burgundy embroidered sleeve at the bottom right, same warm tavern background, same camera and framing). ONLY remove the user-interface graphics: erase the dark-green rounded panel with text at the top and the green ribbon banner with text at the bottom, and naturally fill in the tavern ceiling/background, her raised hands and hood top, and the wooden counter that were hidden behind them. Absolutely NO text, NO letters, NO UI anywhere in the result. Vertical 9:16.
```

### 镜头 A（seadance25，首帧 k1，5s，9:16，720p）

```
0.0-2.0s: Outside the snowy glass door, the mature hooded woman knocks twice on the glass with her open palm, shivering slightly, snow falling behind her, and says in a warm pleading voice: "Please! No coin... but take my egg!" 2.0-5.0s: she takes her hand off the glass and lifts the big grey stone egg up with both arms, holding it close to the glass to show it, with a hopeful shy smile, breath misting. The candle flame flickers in the foreground. ONE continuous uncut single-take shot, LOCKED static camera, no cuts, no zoom. Ultra-realistic Western dark-fantasy cinematic 3D CG, keep the woman's face, hood, cloak and the scene exactly as in the first frame. Friendly cozy comedic tone, nothing scary. NO text, NO subtitles, NO captions, NO UI, NO floating icons or holograms, no extra props or extra people appear. All hands keep five natural fingers. Audio: clean studio dialogue in natural English, minimal crisp SFX, zero background hiss, no music.
```

### 镜头 B（首帧 k2）

```
0.0-2.2s: The shopkeeper's bare right hand slowly sweeps the brass magnifying glass from left to right across the stone egg; through the lens only plain dull grey rock is magnified, nothing glows. A gruff middle-aged male shopkeeper voice (off-screen) mutters, unimpressed: "Hmm. Plain grey rock. Two gold." 2.2-3.6s: the hand pulls the magnifying glass down and away out of the bottom of the frame, then the same hand comes back and points firmly off to the right toward the door, and the male voice says: "Out." 3.6-5.0s: the woman's hopeful face drops in alarm, she hugs the egg protectively with both arms and blurts out: "Wait! Warm it by the fire!" The egg stays a dull grey rock the whole time. ONE continuous uncut single-take shot, LOCKED static camera, no cuts, no zoom. Ultra-realistic Western dark-fantasy cinematic 3D CG, keep the woman's face, hood, cloak and the scene exactly as in the first frame. Friendly cozy comedic tone, nothing scary. NO text, NO subtitles, NO captions, NO UI, NO floating icons or holograms, no extra props or extra people appear. All hands keep five natural fingers. Audio: clean studio dialogue in natural English, minimal crisp SFX, zero background hiss, no music.
```

### 镜头 C（首帧 k3）

```
0.0-1.2s: The shopkeeper's bare left hand lets go of the small iron charcoal brazier and withdraws out of the bottom-left of the frame; the coals flare brighter orange. 1.2-3.8s: warmed by the coals, the grey stone egg's hairline cracks start to GLOW from inside, molten gold-red light spreading crack by crack from the side nearest the brazier across the whole egg, a few small sparks drifting up, and the egg gives a tiny wobble on the counter. The woman beams and says excitedly: "See? It's alive!" 3.8-5.0s: the cracks glow steadily bright gold-red (the rock shell itself stays grey and closed, no creature visible), and a gruff middle-aged male shopkeeper voice (off-screen) gasps: "It's glowing!" ONE continuous uncut single-take shot, LOCKED static camera, no cuts, no zoom. Ultra-realistic Western dark-fantasy cinematic 3D CG, keep the woman's face, hood, cloak and the scene exactly as in the first frame. Friendly cozy comedic tone, nothing scary. NO text, NO subtitles, NO captions, NO UI, NO floating icons or holograms, no extra props or extra people appear. All hands keep five natural fingers. Audio: clean studio dialogue in natural English, minimal crisp SFX, zero background hiss, no music.
```

### 镜头 D 定稿版（首帧 k4；明确写不许发光眼）

```
0.0-1.3s: The shopkeeper's bare right hand holds the brass magnifying glass over the crimson scaly tail tip on the counter; the tail tip twitches and curls like a cat's tail. A gruff middle-aged male shopkeeper voice (off-screen) says, puzzled: "Hold on... a tail?" 1.3-3.4s: the hand raises the magnifying glass steadily straight UP along the right side of the frame, past her cloak sleeve and shoulder (it stays at the side, it never passes in front of her chest), up to the top of her hood. 3.4-5.0s: as the lens reaches the hood, two dark curved horn tips physically push up and poke through the top of the hood fabric, her eyes stay normal natural human amber-brown eyes (NO glowing eyes, NO light from the eyes, friendly cute face), her cheeks blush, the tail tip slips back under the cloak, and she gives a sheepish caught-out grin with a small shrug and says with an embarrassed little laugh: "...Okay. I'm a dragon." The glowing cracked egg stays on the left of the counter. ONE continuous uncut single-take shot, LOCKED static camera, no cuts, no zoom. Ultra-realistic Western dark-fantasy cinematic 3D CG, keep the woman's face, hood, cloak and the scene exactly as in the first frame. Friendly cozy comedic tone, nothing scary. NO text, NO subtitles, NO captions, NO UI, NO floating icons or holograms, no extra props or extra people appear. All hands keep five natural fingers. Audio: clean studio dialogue in natural English, minimal crisp SFX, zero background hiss, no music.
```

### 镜头 E（首帧 k5 + 尾帧 k6）

```
0.0-1.4s: The glowing cracked stone egg in the center of the counter shakes hard, its cracks blazing brighter gold. 1.4-2.8s: with a bright burst of golden sparks the shell breaks apart into pale eggshell halves that fall onto the counter, and a cute chubby crimson baby dragon with big amber eyes, small dark horns, tan belly and little wings pops out and sits on the counter, chirping happily. 2.8-5.0s: the woman laughs warmly and lifts her dark hood back with both hands, revealing her full dark curved horns and bright copper-red wavy hair, her cloak opening to show a red-and-black baroque gown with gold embroidery, eyes closed in a delighted smile, ending exactly on the composition of the last frame. The shopkeeper's hands stay at the gold sack on the left and the glowing golden key on the right. Sounds: eggshell crack, sparkle chime, a cute baby dragon chirp, the woman's soft happy laugh. ONE continuous uncut single-take shot, LOCKED static camera, no cuts, no zoom. Ultra-realistic Western dark-fantasy cinematic 3D CG, keep the woman's face, hood, cloak and the scene exactly as in the first frame. Friendly cozy comedic tone, nothing scary. NO text, NO subtitles, NO captions, NO UI, NO floating icons or holograms, no extra props or extra people appear. All hands keep five natural fingers. Audio: clean studio dialogue in natural English, minimal crisp SFX, zero background hiss, no music.
```

## 七、已知问题（如实）

1. 镜头 D 龙娘脸颊的腮红是两团偏粉的圆斑，略卡通；眼睛仍带一点暖黄反光（已无强发光）。
2. 镜头 D 为露出龙角整帧下移了 120px，顶部用镜像补边，顶栏四周能看到一条略糊的补边。
3. 镜头 C 9.6s 左右她的惊喜笑容偏夸张（瞪眼大笑），不恐怖但略用力。
4. 背景货架上有黄铜骷髅摆件（沿用 S27 场景原有道具，S27 留存 74% 时也在），若要绝对零骷髅需重出场景。
5. 蛋的外观三处不完全一致：A/B/C 是圆胖灰石蛋，E 是直立的尖蛋，复用段的碎壳是白色内壁。
6. E → S27 接缝处发色从深红棕变亮红、兜帽从粗布变皮面，靠爆金光 + 3 帧白闪遮过去，逐帧看能看出换了一版人。
7. 第三道验证的结果在 14.7s 才出，贴着 15 秒线；整片 31.3s 偏长（上限 33s）。
8. 复用段是重编码而非流拷贝；HUD 文案为本片新写，未经本地化审校。
