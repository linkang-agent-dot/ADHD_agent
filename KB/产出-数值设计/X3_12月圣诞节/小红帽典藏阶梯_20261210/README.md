# 糖杖小红帽·弗莱彻 典藏阶梯礼包 + 俱乐部专属互动（2026-12-10）

- 需求（用户 12-10）：「小红帽阶梯还是+2互动」「阶梯礼包你派sub-agent」——照往期典藏礼包，三档 $49.99 逐档解锁：皮肤本体 → 耳语信物 → 亲昵信物；补做 103001 的俱乐部专属互动。
- 档期：圣诞阶段2 **12-16 ~ 12-22**，iGame 控时（活动 TC=0），iGame 提单不归本单。
- 主范本：黑五 ChainPack **908 秋林宁芙**（爱莉希雅 104004，提交 `42c277f3a15` + Q版包装 `e437ef5486e` + 首档 PackTypeInfo `5d89fd521b8` + 累充白名单 `0bc1ba44ec8` + i18n `6d9ef38c84f`）。万圣 717/718（`fa9e36dd4df`）、贝拉 102103（`72b65cac0ed`）作对照。
- 分支 `feature/xmas-fletcher-ladder-20261210`（基于 origin/dev_festival `88f377751e1`），提交 `1888cc90e01`，**Draft MR [!7044](https://git.tap4fun.com/x3/x3-project/-/merge_requests/7044) → dev_festival，未合并**。
- worktree：`D:\X3Worktrees\fletcher-ladder-20261210`（sparse，C 盘已满所以放 D 盘）；改表脚本 `D:\X3Tmp\fletcher-ladder\apply.py`、`apply_text.py`。

---

## 1. 范本拆解：一条典藏礼包 + 一套专属互动由哪些部分组成

### 1.1 典藏阶梯礼包（以 908 为准）

| 层 | 表 / 资源 | 908 范本 | 作用 |
|---|---|---|---|
| 链 | `Pack__ChainPack` | 908：PackList `19411\|19412\|19413`，CustomParameters=`4`，Icon=`DK_img_Activity_bf_elysia_pack_icon`，Video=`DK_video_bf_elysia_pack_decoration` | 三档串成链，买完一档解锁下一档 |
| 档 | `Pack__Pack` ×3 | 19411~19413：Price=116（$49.99）、限购 1、UIType 11、Content=Reward 组、头像 DK、col39=1005/1006/1007 | 每档的价格、内容、展示 |
| 页签 | `Pack__PackTypeInfo` | 19411（只给首档） | 进商城「连锁礼包」页签 |
| 入口 | `ActvOnline` | 106112：ActvType **63**（装饰阶梯礼包，在导表 TC 豁免集合里，TC=0）、ContentID=908、col31=908、RuleTips 15037、MailID 101109、icon/bg DK | 活动入口，iGame 部署 |
| 规则 | `RuleTips` | 15037 | 活动说明 |
| 内容 | `Reward` ×3 组 | 15901704/705/706 | 档1 皮肤道具+钻石25000+VIP250；档2 耳语信物×1+英雄信物×5+钻石+VIP；档3 亲昵信物×2+英雄信物×10+传奇技能书×20+钻石+VIP |
| 信物 | `Item` ×2 | 1246/1247：Type 9、UseType 0（不能在背包用，在俱乐部点锁着的层由服务端扣） | 解锁层2/层3 |
| 累充 | `ActvOnline` col49 白名单 | 19408~19413 进了黑五累充 / 罗盘累充 / 每日充值任务全部白名单 | 买礼包计入节日累充 |
| 文本 | `Text__Text` | ChainPack/AO 名称描述/PTI/Pack 名称描述/Item 名称描述/ObtainTips/RuleTips 标题内容，16 语 | |
| 美术 | DK + 资源 | 活动入口 Q 版圆章图标 124×136（ChainPack/PTI/AO.ActvIcon）+ **皮肤宣传视频**（ChainPack.Video → `UITieredPack.RefreshVideo` 全屏循环播放，往期 4 期都是 810×1080 / 24fps / 5.04s / 约 0.6MB 的皮肤展示短片） | 礼包界面的背景就是这支宣传视频 |

### 1.2 俱乐部专属互动（层1 共饮 / 层2 耳语 / 层3 亲昵）

| 部分 | 位置 | 说明 |
|---|---|---|
| 基准行解锁信物 | `HeroClubInteract` DressCfgID=0 的英雄基准行 col22/23 | **只从基准行读**（按英雄，不按皮肤）；层2 扣 1 个、层3 扣 2 个（服务端 `HeroClubMeta.InteractLayer.cs`）。填 0 = 该英雄没有这层（钓鱼那次的坑） |
| 皮肤专属行 | `HeroClubInteract` DressCfgID=皮肤 | 有这行客户端才认「本皮肤有专属互动」；可覆盖层名 TID（如克里斯塔尔层2叫「眨眼」）、三颗层按钮 DK；对白组照抄英雄通用组（范本均无皮肤专属台词） |
| 皮肤互动 7 列 | `Hero__HeroSkin` col25~31 | 3 张未解锁首帧、1 张互动边框、3 支层视频的 DK |
| 层1 共饮 | 不要信物 | 拥有并穿着该皮肤即解锁 |
| 资源 | `Res/UI/Spirits/Skin/img_heroclub_<名>_<皮肤>_interact_*`、`Res/Video/HeroClubVideo/video_heroclub_<名>_<皮肤>_interact_*.mp4`、`Res/UI/Spirits/Club/img_club_interact_*_<名>.png`、`ItemIcons/New/icon_global_<名>_token_*.png` | 首帧/边框 1000×1600；层视频 h264 1000×1600 30fps（共饮≈5s、耳语≈8s、亲昵≈16s）；按钮 256×256 |
| 9 支部位视频 + 遮罩 | `RoleF<英雄>_<皮肤>_{idle,greet,reject,touch_*}_sbs.mp4` + mask | 皮肤进俱乐部的基础素材。**103001 已有**（9 支 + `RoleF1030_103001_mask.png`），本次不用做 |
| QTE / 台词 / 语音 | 只有 104404、104703、102103（贝拉耳语 QTE，五语配音） | 908/907/717 这一档典藏礼包**都没有 QTE，层视频无台词无字幕** |
| DK 注册 | `Display_{UI,Video,Item}.asset` + `Path_*` + `tableResInfo` | 走 x3-dk-register |

---

## 2. 新 ID 对照表

查重口径：origin/dev、dev_festival、qa、master，加 11-20 之后有提交的 **213 个远端分支**（含大富翁 P2/P3 `feature/xmas-monopoly-p2p3-20261210`、弗莱彻染色皮 `feature/xmas-fletcher-chroma-skin05`），全部未占用；提 MR 前 `x3_new_id_collision_check` 对最新 df 撞号 0。

| 表 | 新 ID | 克隆自（908 系） | 备注 |
|---|---|---|---|
| ChainPack | **914** | 908 | 909~913 已被占，920+ 也有人用 |
| Pack | **19454 / 19455 / 19456** | 19411 / 19412 / 19413 | 19414~19453 已占 |
| PackTypeInfo | **19454** | 19411 | |
| ActvOnline | **106157** | 106112 | 接圣诞皮肤礼包段 106150~106156；避开大富翁 10072401~410 |
| RuleTips | **15039** | 15037 | 15038 已占 |
| Item | **1296 弗莱彻·耳语信物 / 1297 弗莱彻·亲昵信物** | 1246 / 1247 | 1283~1285 大富翁、1291~1295 钓鱼已占；1286~1290 空洞疑似有人预留，没用 |
| Reward 组 | **15901707 / 15901708 / 15901709** | 15901704 / 705 / 706 | |
| Reward 行号 | **16192101 ~ 16192112**（连续 12 行） | 16190313 ~ 16190324 | |
| HeroClubInteract | **77**（1030 / 103001 皮肤行） | 30（基准行） | 另改基准行 30：解锁信物 0/0 → **1296/1297** |
| HeroSkin | 103001（改行，不新增） | — | 互动 7 列由空 → 新 DK |
| Text | 14 行新 key | 908 同类行 | 见 §4.1 |

新 DK（已写进配置，**尚未注册、资源未入库**）：

| DK | 用途 |
|---|---|
| `DK_img_Activity_xmas_fletcher_pack_icon` | 活动 / ChainPack / PTI 入口图标 |
| `DK_video_xmas_fletcher_pack_decoration` | ChainPack.Video = 礼包界面背景（103001 皮肤宣传视频，占位，候选待挑） |
| `DK_img_heroclub_fletcher_103001_interact_{drink,whisper,intimate}_locked_firstframe` | 三张未解锁首帧 |
| `DK_img_heroclub_fletcher_103001_interact_frame_bg` | 互动边框 |
| `DK_video_heroclub_fletcher_103001_interact_{drink,whisper,intimate}` | 三支层视频 |
| `DK_img_club_interact_{drink,whisper,intimate}_fletcher` | 三颗层按钮 |
| `DK_icon_global_fletcher_token_{whisper,intimate}` | 两个信物图标 |

---

## 3. 价格和档位

| 档 | Pack | 价格 | Reward 组 | 内容 | 对照 908 |
|---|---|---|---|---|---|
| 1 本体 | 19454 | $49.99（PackPrice 116） | 15901707 | 糖杖小红帽·弗莱彻 皮肤道具 **5303001**×1、钻石×25000、VIP 点数(2022)×250 | 同 |
| 2 耳语 | 19455 | $49.99 | 15901708 | **弗莱彻·耳语信物 1296**×1、信物-弗莱彻 51030×5、钻石×25000、VIP×250 | 同 |
| 3 亲昵 | 19456 | $49.99 | 15901709 | **弗莱彻·亲昵信物 1297**×2（层3 服务端扣 2 个）、51030×10、传奇技能书 19003×20、钻石×25000、VIP×250 | 同 |

- 三档逐档解锁（ChainPack CustomParameters=4，同 908）；每档限购 1；合计 $149.97。
- 节日累充：三档已追加进圣诞 5 条白名单（col49）：10072147 圣诞挚礼、10072154 圣诞累充、10072155 每日豪礼、10072158 航海累充、10072159 每日豪礼，照黑五 908 进节日累充的口径。

---

## 4. 互动内容

### 4.1 玩家可见文案全文（已入 Text，16 语，这里列中文 + 英文）

| key | 中文 | English |
|---|---|---|
| TXT_ChainPack_Name_914 | 糖杖小红帽-典藏礼包 | Candy Cane Little Red Riding Hood Collection Pack |
| TXT_ActvOnline_ActvName_106157 / TXT_PackTypeInfo_Name_19454 | 糖杖小红帽典藏 | Candy Cane Little Red Riding Hood Collection |
| TXT_ActvOnline_ActvDesc_106157 | 圣诞限定，逐档解锁糖杖小红帽·弗莱彻皮肤与专属互动信物！ | Christmas exclusive—unlock the Candy Cane Little Red Riding Hood · Fletcher skin and its exclusive interaction tokens tier by tier! |
| TXT_Pack_Name_19454 | 糖杖小红帽·弗莱彻 | Candy Cane Little Red Riding Hood · Fletcher |
| TXT_Pack_Desc_19454 | 圣诞限定，糖杖小红帽典藏外显 | Christmas exclusive: the Candy Cane Little Red Riding Hood collector's look. |
| TXT_Item_Name_1296 / TXT_Pack_Name_19455 | 弗莱彻·耳语信物 | Fletcher · Whisper Token |
| TXT_Item_Name_1297 / TXT_Pack_Name_19456 | 弗莱彻·亲昵信物 | Fletcher · Caress Token |
| TXT_Item_Desc_1296 | 解锁弗莱彻「糖杖小红帽」的专属互动·耳语。使用后永久生效。 | Unlocks the exclusive Whisper interaction for Fletcher's Candy Cane Little Red Riding Hood. Permanent once used. |
| TXT_Item_Desc_1297 | 解锁弗莱彻「糖杖小红帽」的专属互动·亲昵。使用后永久生效。 | Unlocks the exclusive Caress interaction for Fletcher's Candy Cane Little Red Riding Hood. Permanent once used. |
| TXT_Pack_Desc_19455 | 解锁糖杖小红帽专属互动·耳语 | Unlocks the Candy Cane Little Red Riding Hood exclusive Whisper interaction. |
| TXT_Pack_Desc_19456 | 解锁糖杖小红帽专属互动·亲昵 | Unlocks the Candy Cane Little Red Riding Hood exclusive Caress interaction. |
| TXT_Item_ObtainTips_1296 / 1297 | 通过购买礼包获取 | Obtain by purchasing the pack |
| TXT_RuleTips_Title_15039 | 活动说明 | Event Info |
| TXT_RuleTips_Content_15039 | 1.活动期间可逐档购买糖杖小红帽典藏礼包，购买当前档位后解锁下一档位。\n2.首档获得糖杖小红帽·弗莱彻皮肤，第二、三档分别获得弗莱彻·耳语信物与弗莱彻·亲昵信物。\n3.使用信物可解锁弗莱彻专属互动。 | （16 语全文见 tsv） |

- 皮肤名各语种沿用现有 `TXT_HeroSkin_Name_103001` 的译名；其余 14 语按 908 同类行逐语种替换名字和节日词，韩语去掉了模板里的「을(를)」，德语合成词改成「Kollektion „Zuckerstange Rotkäppchen“」。状态列标 `AI`，等走正常校对。
- 层名：用默认「共饮 / 耳语 / 亲昵」（同 908 爱莉希雅，皮肤行层名 TID 留空）。如果想改成「眨眼」（瞄准时闭一只眼，贴她狙击手设定），只要把行 77 的 WhisperNameTID 填 `TXT_HeroClub_Interact_Wink`（克里斯塔尔在用的现成 key），同时把信物/礼包文案里的「耳语」改成「眨眼」。

### 4.2 对白

- 范本（908/907/717）的层视频**都没有台词和字幕**，俱乐部点部位的对白用英雄通用组 `Text_HCI_1030_*`，海誓对白用 `Text_HCI_1030_Vow*`。行 77 照基准行 30 原样带这些组，**没有新增对白 key**。
- 如果后面要像贝拉 102103 那样做带台词的耳语 QTE，下面是按弗莱彻人设写的备选（短句、省略号、称玩家「老板」、射手词汇；尺度按「凑近 / 牵手 / 靠肩」封顶，**没有进配置**）：

| 段 | 台词 |
|---|---|
| 耳语 1 | 别动，老板……风向刚好，我只说一遍。 |
| 耳语 2 | 今晚不用瞄准什么……就看着你。 |
| 耳语 3 | 糖果藏在斗篷里……想要，就靠近一点。 |
| 亲昵 1 | 外婆说，冬夜要找个暖和的地方……嗯，就这儿。 |
| 亲昵 2 | 老伙计今晚歇着。我也……歇一会儿。 |
| 亲昵 3 | 别笑……我脸红，是壁炉烤的。 |

---

## 5. 新做资源清单（全部**待用户挑**，都没进仓）

见 §5.1（子代理出图汇报回填）。

| 资源 | 规格（照范本） | 状态 |
|---|---|---|
| 未解锁首帧 ×3（共饮/耳语/亲昵） | 1000×1600 RGB | 候选在 `art_candidates/firstframe/`，**待挑** |
| 层视频 ×3 | h264 1000×1600 30fps，5s/8s/≈16s | 候选在 `art_candidates/video/`，**待挑** |
| 互动边框 ×1 | 1000×1600 RGBA，四边贴满、中区透明 | 候选在 `art_candidates/frame/`，**待挑** |
| 层按钮 ×3 | 256×256 RGBA | 候选在 `art_candidates/layer_btn/`，**待挑** |
| 信物图标 ×2 | 同 elysia token 尺寸 RGBA | 候选在 `art_candidates/token/`，**待挑** |
| 活动入口 Q 版圆章图标 | 同 bf_elysia_pack_icon 124×136 | 候选在 `art_candidates/pack_entry/`，**待挑** |
| 皮肤宣传视频（礼包背景） | 同 video_bf_elysia_pack_decoration：810×1080 24fps 5.04s 约 0.6MB 无音轨 | 候选在 `art_candidates/v2/pack_video/`，**待挑** |

不放进仓的理由：互动视频和首帧是本单最看手感、也最要卡尺度的部分；往期贝拉、爱莉希雅都是用户挑过几轮才定的。按你的要求「拿不准的只出候选」，这批一律不入库。挑完以后的入库步骤：落图/视频 + .meta → Display/Path 双写 + tableResInfo（x3-dk-register），DK 名按 §2 的表，配置不用再改。

### 5.1 子代理出图结果

明细、prompt 原文、实测规格见 [art_candidates/README.md](art_candidates/README.md)；原图和脚本在 `D:\X3Tmp\fletcher-ladder\`。所有件都**没有进仓、没有注册 DK**。`*_pick` 是子代理的推荐，用的是硬链接。

| 件 | 候选 | 推荐 | 实测规格 | 要你看的地方 |
|---|---|---|---|---|
| 共饮首帧 | c1 / c2 | c2 | 1000×1600 RGB | c1 拿杯的手多了一只红手套，服装里没有 |
| 耳语首帧 | c1 / c2 | c2 | 同上 | 两张都眨眼，c2 的手更靠近嘴边 |
| 亲昵首帧 | c1 / c2 | c1 | 同上 | c2 伸出的手透视过大 |
| 共饮视频 | c1 | c1 | h264 1000×1600 30fps 5.00s 3.2MB | |
| 耳语视频 | c1 / c2 | **c2** | 同上 8.00s 4.0MB | **c1 第 3~4 秒有噘嘴口型，像飞吻，可能越界，只留作对照** |
| 亲昵视频 | c1 | c1 | 同上 12.00s 6.6MB | 范本 16s，这支 12s；结尾斗篷搭向镜头，没有脱衣 |
| 互动边框 | c1 / c2 | c1 | 1000×1600 RGBA，四边不透明、中区全透明，头部区透明 94.3% | 角花松针尖有极淡粉边 |
| 层按钮 ×3 | 各 c1 / c2 | 三层都选 c1 | 256×256 RGBA | 在 Elysia 按钮上改中间徽记，两版差别小 |
| 耳语信物 | c1 / c2 | c2 | 256×256 RGBA | 缩小后兜帽徽记有点像铃铛 |
| 亲昵信物 | c1 / c2 | c1 | 256×256 RGBA | |
| 礼包入口 Q 版图标 | c1 / c2 | c1 | 124×136 RGBA（同 elysia 现役件） | |
| 皮肤宣传视频（礼包背景） | 见 v2 | — | 810×1080 24fps 5.04s | 见 art_candidates/README.md v2 节 |

我抽帧看过三支推荐视频和六张首帧：服装都是 103001 原样，场景是壁炉小屋，尺度和 908 爱莉希雅首帧相当，没有超出。

已知画质问题：seedance 实际只出 720×1280 / 24fps，放大到 1000×1600，24→30fps 用的是帧复制，慢放可能有轻微顿挫。定稿前建议对选中的几支跑一次视频超分。另外建议直接用视频第 0 帧做未解锁首帧，切换时不会跳。

---

## 6. 导表结果、分支、MR

- 本地 `ExportTable.py`（InputPath = 本 worktree 的 tsv）：`protoc 编译成功` / `generate localization bytes success.` / `MD5 values generated`，**零 Exception / Traceback**。导出的 bytes 里能看到全部新 DK 字符串（HeroSkin、HeroClubInteract、Item、ChainPack、ActvOnline）。
- 导表只报了一条 WARN：sparse worktree 没有检出 client，`[HeroSkin-Club]` 素材检查跳过了。103001 的 9 支部位视频和遮罩在 df 上已确认存在。
- 分支 `feature/xmas-fletcher-ladder-20261210` @ `1888cc90e01`，已推送（`ls-remote` 核过）。
- **Draft MR [!7044](https://git.tap4fun.com/x3/x3-project/-/merge_requests/7044)**，feature → dev_festival，`conflicts=False`，本地 merge-tree 实算无冲突。**未合并**，也没有跑 jolt（skill 规定 jolt 只对目标分支跑）。
- 改动行数：ActvOnline +6/-5（1 新行 + 5 条白名单），HCI +2/-1，HeroSkin +1/-1，Item +2，ChainPack +1，Pack +3，PTI +1，Reward +12，RuleTips +1，Text +14。

## 7. 生效方式

| 端 | 方式 |
|---|---|
| 服务端 | 纯配置：MR 合入 → Jenkins「X3导配置」（dev_festival 没有 webhook，要手动触发）→ 各服 ReloadGameServer 热更。不用停服，不用部署。 |
| 活动 | 106157 是 TC=0 的 iGame 控时活动，要在 iGame 部署 12-16~12-22（不归本单）。 |
| 客户端 | 配置 bytes 和新 DK、图、视频都走 **DLC**。没有代码改动，也没有协议改动，不用出整包。 |
| 前置 | **美术入库并注册 DK 之后才能转正合并**，否则层视频会黑屏、图标缺图。 |

## 8. 风险

1. **美术未入库就合并 = 线上缺图黑屏**。MR 标了 Draft，合并前必须先完成 §5 的挑图和入库。
2. **染色皮会连带拿到互动**：客户端用 `HeroSkinChromaData.ResolveBaseSkinId` 把染色皮归到底皮 103001（`UIHeroClub.InteractLayer.cs:116/842`）。所以 103003 霜夜雪莓、103004 曜夜甜心，以及在途的 103005 穿着时也会出现 103001 的三层互动，视频里是 103001 的衣服。我没改 103003/103004，但这个行为是自动的。要不要只让 103001 有，需要你定。
3. **信物按英雄，不按皮肤**：解锁信物挂在基准行 30 上，以后弗莱彻再出带专属互动的皮肤，会和这两个信物共用解锁状态（同爱莉希雅 104004 之后的 104007~104009 的做法）。
4. **103001 是 25 年圣诞的老皮**：已经有玩家通过 25 圣诞抽奖排名或旧礼包 2020004~2020010 拥有。这些玩家买第 1 档会拿到重复的皮肤道具，重复获得时怎么处理我没有核。第 2、3 档对他们才是增量。另外 Item 5303001 的获取提示还写着「暂无获取渠道」，908 当时把它改成了「通过购买礼包获取」，这次没改。
5. **白名单合并冲突**：圣诞 5 条累充白名单在 df 上改动频繁（大富翁 P2/P3 分支也可能追加），合并前要再跑一次 `x3_mr_conflict_check`。
6. **C 盘满**：开工时 C 盘只剩 0~300MB，worktree 和临时文件都放到了 D 盘。仓库 `.git` 在 C 盘，后续推大资源（视频）前要先腾空间。
7. 尺度：首帧和视频候选都按「不超过 908 爱莉希雅首帧」出：只穿皮肤原本的衣服，没有脱衣、滑落、护胸、吻唇特写；比贝拉 102103 耳语 QTE 第 3 段的尺度低。


## 9. 12-10 晚两次返工记录

**① 删 Q 版活动背景（用户：「后面没用这个，误导了」）**
- 往期 715 / 717 / 907 / 908 礼包界面（`UITieredPack`）的背景是 **ChainPack.Video 的皮肤宣传短片**：810×1080、24fps、5.04s、约 0.6MB、无音轨、循环播放，内容是穿该皮肤的人物在主题场景里做轻微动作。这里核过 `UITieredPack.cs` 的 RefreshVideo / GetVideoDK，抽帧看过 4 支。
- `ActvOnline.ActvImg`（往期的 `*_pack_bg`，540×960 羊皮纸框）`UITieredPack` 不读，所以 106157 的 ActvImg 已清空。`DK_img_Activity_xmas_fletcher_pack_bg` 已从配置里删掉，Q 版背景候选移到 `art_candidates/_废弃_Q版背景/`。
- 入口图标**保留**：往期 4 期的 ChainPack / AO / PTI 入口图标都是 124×136 的 Q 版圆章，同一个 DK 三处共用。
- `HeroSkinCG/*_promo.mp4`（1080×1920、10~15s、带音轨）是皮肤获取 / CG 宣传，和礼包背景不是同一种东西，规格不通用。

**② 互动视频画风太写实（用户：「感觉你视频的风格太写实了」）**
- 旧版是照片级 CG：塑料皮肤、实拍感木屋。爱莉希雅现役是插画厚涂，笔触柔、逆光光晕、背景手绘虚化。
- 重做方式：拿爱莉希雅互动视频的抽帧当风格参考喂进去，prompt 首句锁画风，逐段抽帧核查。新件放 `art_candidates/v2/`，旧件移到 `_废弃_写实/`。踩坑写在 art_candidates/README.md。

## 10. 定稿落库（12-10 晚，用户：「都用v2c1吧，然后亲昵尺度可以大点」）

- 分支 `feature/xmas-fletcher-ladder-20261210` @ `b44f4f42d90`（已和 origin 核对）。14 个 DK 落库并注册，14 个 LFS 对象已上传（22MB）。Draft MR !7044 描述已同步。

| DK | ns | objPath（Assets/Res/…） | 引用它的配置 |
|---|---|---|---|
| DK_img_heroclub_fletcher_103001_interact_{drink,whisper,intimate}_locked_firstframe | UI | UI/Spirits/Skin/ | HeroSkin 103001 col25~27 |
| DK_img_heroclub_fletcher_103001_interact_frame_bg | UI | UI/Spirits/Skin/ | HeroSkin col28 |
| DK_video_heroclub_fletcher_103001_interact_{drink,whisper,intimate} | Video | Video/HeroClubVideo/ | HeroSkin col29~31 |
| DK_img_club_interact_{drink,whisper,intimate}_fletcher | UI | UI/Spirits/Club/ | HeroClubInteract 77 |
| DK_icon_global_fletcher_token_{whisper,intimate} | Item | UI/Spirits/ItemIcons/New/（图集 ItemIcons_P4 / P6） | Item 1296 / 1297 |
| DK_img_Activity_xmas_fletcher_pack_icon | Activity | UI/Spirits/Activity/New/（图集 Activity_P1） | ChainPack 914、AO 106157、PTI 19454 |
| DK_video_xmas_fletcher_pack_decoration | Video | Video/VideoRes/ | ChainPack 914.Video（礼包背景） |

- 门禁：`displaykey_gate --pre-commit` PASS（2 条 WARN 是别人的孤儿 DK，不是本单的）；`--pre-build --ref origin/<分支>` PASS；`x3_dk_registry_check` 0/14 未就绪。本地导表（`X3_CLIENT_ROOT`=worktree）零报错，`[HeroSkin-Club]` 素材检查通过。
- 白名单 tableResInfo.txt 没有手提，合入 df 后由 jolt 回推。目前只到文件层，**还没在 Unity Play 里实测**。
- ~~亲昵首帧和视频目前是 v2 c1 占位~~ → **12-11 已定稿为 A2_redo_c1，见 §11**。
- 尺度上限对照：104404 QTE 第 10~20 秒（跨坐接吻）为最大一档，104203 第 8~13 秒暴露度最大。新候选只有她一人，服装是原样比基尼，明显低于这两档。
- 踩坑：视频 prompt 里写「可以轻咬下唇」，模型会演成舔唇。咬唇只能放在首帧里，视频 prompt 要加口型锁：全程闭嘴，不伸舌，不舔唇。

## 11. 亲昵层定稿换 A2_redo_c1（12-11，用户：「换成A2重出版本就行」）

- **亲昵层定稿 = `art_candidates/v2/intimate_kiss/v3/A2_redo_c1.mp4` + `A2_redo_c1_firstframe.png`**（亲吻重出版，12.00s，sha256 `46b9b21e…`）。v2 c1（无吻）作废。
- 已落 dev_festival 时的亲昵层是 v2 c1（LFS `0a13a2ca…`），这次同名覆盖两个文件，**.meta / GUID / DK / 配置都不动**：
  - `client/Assets/Res/Video/HeroClubVideo/video_heroclub_fletcher_103001_interact_intimate.mp4` → LFS `46b9b21e…`（9.3MB）
  - `client/Assets/Res/UI/Spirits/Skin/img_heroclub_fletcher_103001_interact_intimate_locked_firstframe.png` → LFS `ae7c9cd3…`
- 分支 `fix/xmas-fletcher-intimate-a2-df-20261211`（基于 origin/dev_festival `883adf5f2e4`），提交 `03d2f1f6f16`，**Draft MR [!7139](https://git.tap4fun.com/x3/x3-project/-/merge_requests/7139) → dev_festival，未合并**。worktree `D:\X3Worktrees\xmas-fletcher-intimate-a2-df-20261211`（sparse）。
- 规格：和 drink / whisper / 旧 intimate 完全一致（h264 Main@4.0、yuv420p、1000×1600、30fps、360 帧、无音轨、moov 前置、x264 crf17 + vbv 6000）。码率 6.2Mbps 比旧版 4.8Mbps 高，是特写多导致，编码参数相同，所以**没转码**，文件和 KB 原件字节一致。
- 首帧：做法同耳语层（仓库里耳语首帧 = `whisper_firstframe_c1.png` 原图，不是视频第 0 帧），直接用 `A2_redo_c1_firstframe.png`，只去掉一个无效 pHYs 块，像素不变。和视频第 0 帧平均像素差约 5.8（共饮层是 6.4），没有位移。
- 边框内缩：`HeroClubInteractFrameInset` 没登记 103001（铺满）；`x3_heroclub_frame_edge_check` 对 103001 边框 PASS（上 85 / 下 91 / 左右 46px 实心边带），叠边框抽帧构图正常。
- 核对拼图：`art_candidates/v2/intimate_kiss/v3/_落库核对_首帧对比拼图.jpg`、`_落库核对_视频抽帧拼图_带边框.jpg`。
- 门禁：`displaykey_gate --pre-commit` PASS、`--pre-build --ref origin/fix/…` PASS、`x3_dk_registry_check` 0/2 未就绪。
- 生效：纯客户端资源 → 合入后**发 DLC**，服务器不动，不用出整包（`x3_mr_effect_check --mr 7139` 结论一致）。

## 12. 第 2、3 档加送换装 103003 / 103004（12-11，用户：「可以加一个小红帽的染色在第2、3层阶梯，这样好点」）

- 分支 `feature/xmas-fletcher-chroma-103005-alien-pass-df-20261211`（基于 origin/dev_festival `bdf12512af8`），提交 `8a3bf62c088`，和「103005 放异族通行证」同一个 Draft MR（见 MR 描述）。
- 两套换装原来就有皮肤道具（5303003 / 5303004）、立绘、入场视频（`DK_video_fletcher_skin03/04_entrance_sbs` 已注册，mp4 在 `VideoRes/HeroSkin/`）、俱乐部 9 支 SBS + 遮罩，**缺的是 HeroSkinChroma 行和获取途径**，这次补齐：
  - HeroSkinChroma 新增 3 行：103001（Sort 0 原色 #C0182A/#FFFFFF）、103003（Sort 1 霜夜雪莓 #1F5FAF/#FFFFFF）、103004（Sort 2 曜夜甜心 #151217/#C0182A），颜色按英雄卡取色。
  - HeroSkin 103003/103004 ShowReq：`player_level>=10` → `and(player_level>=10, actvstart 106157)`，即典藏阶梯开着时未拥有的玩家能在换装条里看到（拥有者恒可见）。IsHide 保持 1（换装不单独占格，挂在 103001 卡片的换装条里）。
  - Item 5303003/5303004：ObtainID 空 → 965288（新 ItemObtain，跳 AO 106157「糖杖小红帽典藏」，克隆 965274），获取提示「暂无获取渠道」→「通过购买礼包获取」（Text key 并入 5304305 那行）。

### 12.1 每档改前改后

| 档 | Pack | 改前 | 改后 |
|---|---|---|---|
| 1 本体 | 19454 | 皮肤 5303001×1、钻石×25000、VIP×250 | 不变 |
| 2 耳语 | 19455（Reward 15901708） | 耳语信物 1296×1、信物-弗莱彻 51030×5、钻石×25000、VIP×250 | **+ 换装 5303003 霜夜雪莓×1**（排第 2 位，紧跟信物） |
| 3 亲昵 | 19456（Reward 15901709） | 亲昵信物 1297×2、51030×10、传奇技能书 19003×20、钻石×25000、VIP×250 | **+ 换装 5303004 曜夜甜心×1**（排第 2 位） |

- Reward 行号：组内要连续，所以两组整体重排到 16192104~16192114（原 16192104~16192112，+2 行；16192113/114 查过 df 与近 5 天远端分支均未占）。组号不变，Pack 不用改。

### 12.2 ROI（x3-numerical-design 口径：钻石/VIP 属直购三件套不计核心倍率）

估值锚：换装一套 = $49.99（同期换装直购位 2081008 圣夜松翠 / 2081012 冰蓝银霜的售价）；信物档的核心（耳语/亲昵信物）= 本档价 $49.99（照 908 设计 1.0x）；51030 英雄信物、19003 技能书没有钻石标价，不估值，只列数量。

| 档 | 价格 | 核心价值 改前 → 改后 | 核心 ROI 改前 → 改后 | 含钻石（25000 钻 = $50）全口径 |
|---|---|---|---|---|
| 1 | $49.99 | $49.99 → $49.99 | 1.0x → 1.0x | 2.0x → 2.0x |
| 2 | $49.99 | $49.99 → $99.98 | 1.0x → **2.0x** | 2.0x → **3.0x** |
| 3 | $49.99 | $49.99 → $99.98 | 1.0x → **2.0x** | 2.0x → **3.0x** |
| 三档合计 | $149.97 | $149.97 → $249.95 | 1.0x → **1.67x** | 2.0x → **2.67x** |

- 往期阶梯（715/717/718/907/908）第 2、3 档都没有加皮先例，这是首次；ROI 抬高集中在第 2、3 档，正好对着往期最弱的「第 1→2 档转化 25~45%」，第 2→3 档本来就约 90%。
- 注意：换装是「外观无属性」，对已经拥有 103003/103004（25 圣诞老玩家）的人重复获得走 HeroSkin.Regained（1000|10000）的补偿钻石，具体补多少没实测。
- 三套换装（103003、103004）和原皮 103001 同系，穿着时会继承 103001 的三层俱乐部互动（亲昵层已是 A2 亲吻版），部位视频用各自的 9 支 SBS；只拥有 103003/103004、没有 103001 的玩家也能看共饮层（`IsAnySkinInSeriesCanUse` 按系列判），耳语/亲昵仍要信物。
