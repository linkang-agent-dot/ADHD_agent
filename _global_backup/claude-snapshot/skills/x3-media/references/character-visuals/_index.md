# X3 角色立绘索引

本目录存放 X3 项目角色立绘（PNG）和对应 AI Prompt 关键词，供 x3-media skill 在生图时自动注入 `reference_images` + prompt，确保 AI 出图与角色官设一致。

## 用法（Agent 自动执行，不用人工查）

当用户生图请求中涉及 X3 角色时，Agent 按以下流程处理：

1. 按角色名（中文/英文）在下方表格匹配条目
2. 读取对应 PNG 文件 → base64 编码 → 注入 API 调用的 `reference_images` 参数
3. 把该角色的 **AI Prompt 关键词** 拼到 prompt 末尾，锚定外观

## 添加新角色（用户操作）

1. 把立绘 PNG 放到本目录（建议 1024×1024 或更大，透明底或纯色底）
2. 在下方表格新增一行：

```markdown
| <中文名> | <英文名> | <文件名.png> | <英文 prompt 关键词，逗号分隔> |
```

3. prompt 关键词应包含：种族/性别/年龄、发色发型、服装风格、配饰、表情等 AI 复现外观所需的全部要素

## 角色表

| 中文名 | 英文名 | 立绘文件 | AI Prompt 关键词 |
|---|---|---|---|
| 阿米娜（英雄20） | Amina | `Amina_20_official_fulllength.png` | mature confident female pirate captain, vivid crimson-red long wavy hair with a signature side braid, red headscarf/bandana, tanned olive skin, sharp almond eyes with dark lashes, full lips, athletic hourglass figure, gold jewelry (hoop earrings, layered gold necklaces, arm bangles), knowing half-smile |
| 阿米娜·马戏节皮肤稿 | Amina (Circus skin draft) | `Amina_20_circus_v1alt_ref.png` | same Amina character in circus performer costume, top hat with feather, tailcoat, corset, thigh-high stockings, tall boots — ⚠️**此稿配色(红黑金)已废弃**，仅供构图/姿势/服装形制参考，配色一律以任务 prompt 为准 |
| 赛米拉（英雄17） | Samira | `Samira_17_official_fulllength.png` | mature alluring female tavern hostess / bartender, long wavy PINK hair with a side braid and a jewelled headband, bright blue eyes with dark lashes, fair skin, full glossy lips, warm knowing smile, voluptuous hourglass figure, navy-blue glossy corset with gold trim and gold clasps, off-shoulder sheer white chiffon sleeves, white high-slit skirt over navy underskirt, gold bangles, holding a cocktail glass, party-hostess elegance |
| 凌霜（英雄43） | Frost | `Frost_43_official_fulllength.png` | athletic young female martial artist, very long BLACK high ponytail with a small tie, sharp jade-GREEN eyes, thick defined dark eyebrows, fair skin, red lips, lean toned muscular build with long legs, martial-arts fighting stance energy, cloth arm wraps / bandages on forearms, confident fierce expression |
| 阿迪娜（英雄22） | Adina | `Adina_22_official_fulllength.png` | powerful dark-skinned female warrior, deep brown skin, black hair in a high sleek ponytail with gold hair ornament, striking green-hazel eyes, bold thick eyebrows, vivid red lips, TALL 8-head-tall SLENDER figure with LONG legs (legs about 55% of body height), LEAN overall - slim shoulders, slim arms, flat toned midriff, narrow cinched waist, MODERATE bust (not large), HIPS are the ONLY fuller area: noticeably wider than the waist but still compact, not exaggerated, SLIM thighs with one smooth continuous outer curve and a clear gap in silhouette, knees slim, calves tapering to distinctly slender ankles, shoulders about 1.5 head-widths with a smooth rounded shoulder line, lithe and athletic but NOT bodybuilder and NOT heavy-set: NO thick waist, NO heavy thighs, NO visible quadriceps separation, NO muscle striation, NO bulging deltoids or biceps, gold jewelry (hoop earrings, studded choker, gold chain necklace, gold wrist cuffs), commanding confident presence |
| 夜玫瑰（英雄42） | Nightrose | `Nightrose_42_official_fulllength.png` | gothic elegant pale female noble, short BLACK bob hair, small dark DEMON HORNS as head ornament, **signature wide black blindfold-style mask covering the eyes** (must always be kept), deep red lips, pale porcelain skin, slender figure, off-shoulder gothic ball gown with corset lacing, red roses in hair and holding a bouquet of roses, black lace, tall buckled boots, mysterious composed expression |

### ☠ 阿迪娜专属：别再写「MUSCULAR / thick powerful thighs」（2026-09-10 万圣首帧实证）

本条**已直接改掉上表阿迪娜的关键词**，此处记录为什么，防止有人照旧描述改回去。

**症状**：09-09 出的两张万圣首帧（传奇 + 至尊）用户一眼判「太矮胖」。对比官方立绘才发现**不是角色设定问题，是关键词把设定放大歪了**：

| | 官方立绘 | AI 产出 |
|---|---|---|
| 头身比 | 约 7.5–8，胯点高 | 约 6.5，胯点低 |
| 大腿 | 饱满但一条平滑外轮廓 | 股四头肌分块清晰可见 |
| 小腿→脚踝 | 明显收细 | 直筒不收 |
| 肩 | 圆润 | 三角肌鼓起、压身高 |

**根因**：旧关键词写死了 `visibly MUSCULAR athletic build with strong shoulders and arms and thick powerful thighs` + `hands-on-hips power stance`。gpt 把「MUSCULAR」和「thick thighs」当主诉求堆量，又被「hands-on-hips power stance」带成大开脚站姿——**开脚 = 轮廓变宽 + 腿显短**，两条叠加就是「矮胖」。

**通则（不只阿迪娜）**：

> 描述女性角色体型时，**「丰腴」要靠对比写，不能靠加量写**。
> 有效写法 = 「胸臀饱满 + 腰收窄 + 膝踝收细 + 头身比拉高」这组**关系**；
> 无效且危险的写法 = 「thick / muscular / powerful」这类**量词**——模型只会往粗里堆，堆出来的是矮胖不是丰腴。
> 同理，站姿关键词别默认写 `power stance` / `hands on hips`，全身立绘一律优先 contrapposto（单腿承重、双腿并拢或微交叉）。

**顺带**：厚底粗跟靴会把腿线从脚踝处截断，是「矮胖感」的隐藏来源之一；皮肤稿里能换细跟就换细跟。

### ★★同时喂「身份 ref」和「元素/配色 ref」时，画风会跟强的那张走（2026-08-07 凌霜至尊态实证）

出至尊人物层时喂了两张 ref：① 凌霜官方立绘（锁身份）② 周年主视觉「鎏金纪年夜宴」（锁配色与钟盘/星轨元素）。
结果 **②是日系二游厚涂风，直接把①的欧美半写实压过去了**——出图脸偏日系少女、角色本身的锐气弱掉，与 X3 官方立绘风格不一致（同批只喂官方立绘的阿迪娜/夜玫瑰都很准）。

**这条和上面阿米娜"喂皮肤稿必须显式压制红黑金"是同一个病**，升级成通则：

> **喂进去的每一张 ref，模型都会连它的画风一起学。** 只想取它的配色/元素/构图时，必须在 prompt 里显式切割，例如
> `take ONLY the color palette and the clock-dial / star-trail motifs from the second reference image — do NOT copy its art style, brushwork or facial style; the art style must follow the FIRST reference image only`
> 。切不干净就**别喂那张**，改用文字描述元素（这轮更稳的做法）。

**排序也有影响**：把身份 ref 放第 1 张、元素 ref 放第 2 张仍不足以保住画风——顺序不等于权重，必须靠 prompt 明写。

### ⚠️ gpt 同批出图分辨率不稳（2026-08-07 实测）
同一批 7 个任务、同样的 prompt 框架，产出有 **1152×2048** 也有 **720×1280**（至尊三张全是小的）。
→ 主稿类资产**落盘后必须核一遍尺寸**（`PIL.Image.open(p).size`），小于目标基准的要重出或超分，别默认它给的是大图。

### 使用注意
- **阿米娜的红发是不可改的核心识别符**，任何皮肤都保留；但**服装配色可以完全改**（2026-07-27 马戏节案：红黑金→深紫金，因与本体/春节剑姬/活动背景三重撞车）。
- 喂 `Amina_20_circus_v1alt_ref.png` 当参考时，**必须在 prompt 里显式压制红色服装**（如 `NO red or crimson in the costume, the red hair is the only red`），否则 AI 会继承废弃稿的红黑金。
- 官方本体立绘用于锁脸/发/身材/画风；皮肤稿仅用于锁构图与服装形制。
