# 通用 QTE 互动播放器 · 接口方案 v0.1（2026-11-10，待 leader/linkang-64 对齐）

> 牵头：Claude 窗口（leader linkang-c3 11-10 定）。使用方：阿米娜钓鱼皮（linkang-64 出内容）+ 11 月至尊 104703 / 104404 层3（本窗口出内容）。
> 本文只定**接口与数据格式**，未写代码。代码依据 `origin/dev_festival@0911e60c17e` 只读核过；标「待核」的是推断。
> 设计约束（leader/用户 11-10）：QTE 只用图形提示（长按光圈/弯箭头/单击光圈/手势示范），对白字幕保留；视频不烧字幕/UI；只交原始片。

## 0. 一句话

**一层互动 = 一份时间轴 JSON + 若干段原始视频。** 播放器按时间轴逐段播：说话段 → 接段 → 等待段（循环，直到玩家完成 QTE）→ 动作段 → … → 结尾，播完交回宿主。宿主只改一处：`PlayInteractLayerVideo` 发现该层有时间轴就交给播放器，否则走老的单支视频。

## 1. 时间轴数据格式（`*_qte.json`，每皮每层一份）

```jsonc
{
  "version": 1,
  "id": "elina_104703_intimate",          // 唯一名，日志/埋点用
  "canvas": [1000, 1600],                  // 视频设计尺寸；锚点坐标都按它归一化
  "voiceLangs": ["en","ru","de","zh","fr"],// 有配音的语种；其余语种走 fallbackLang + 本地化字幕
  "fallbackLang": "en",
  "entry": "s01",
  "bgm": {                                 // v0.2：整层一条独立循环 BGM，进入即播、跨所有段与等待循环不断，结束淡出
    "clip": "heroclub_qte_bgm_celeste_104404.ogg",
    "volume": 0.6,                         // 基础音量（0~1，乘系统音乐音量）
    "duckTo": 0.71,                        // talk 段（及带语音的 action 段）播放期间压到这个倍数（≈-3dB；用户 11-10：说话时 BGM 保留、只轻微压低）
    "duckFade": 0.3,                       // 压低/恢复的淡入淡出秒数
    "fadeOut": 1.0                         // 播完 / Abort 时淡出秒数
  },
  "segments": {
    "s01": {
      "type": "talk",                      // talk | bridge | wait | action | end
      "video": "RoleF1047_104703_qte_s01_{lang}.mp4",  // {lang} 仅 talk 段出现：嘴型随语种不同
      "subs": [ { "t": 0.20, "d": 2.10, "key": "TXT_HCQ_104703_S01_1", "who": "her" } ],
      "next": "s02"
    },
    "s02": { "type": "bridge", "video": "RoleF1047_104703_qte_s02.mp4", "next": "w01" },
    "w01": {
      "type": "wait",
      "video": "RoleF1047_104703_qte_w01.mp4",       // 首尾同姿势，循环播
      "qte": {
        "kind": "hold",                    // hold | swipe | tap
        "anchor": [0.62, 0.55],            // 归一化，相对 canvas；提示画在这里
        "hit": 176,                        // 实际热区直径（canvas 像素）
        "ring": 96,                        // 可见光圈直径
        "holdSec": 1.0,                    // hold 专用
        "swipeTo": [0.70, 0.40],           // swipe 专用：终点；方向容差见 §3
        "finishWindow": 3.0,               // swipe 专用：开始后多久内拖到终点（超时只回到本节点待输入，不跳段）
        "showDelay": 0.3                   // 进等待段后多久出提示（等姿势稳）
      },
      "onSuccess": "s03",                  // 唯一出口。不操作＝一直循环 wait 段，没有 onTimeout（用户 11-10 定）
      "sfx": [                             // v0.2：QTE 成功瞬间触发，可多条，语种无关；与 onSuccess 段同时起播
        { "clip": "heroclub_qte_react_celeste_hmm_01.ogg", "delay": 0.0, "volume": 1.0 },   // 角色反应声（非语言）
        { "clip": "heroclub_qte_amb_robe_slide_01.ogg",    "delay": 0.1, "volume": 0.7 }    // 环境/动作声
      ]
    },
    "s03":  { "type": "action", "video": "...", "subs": [], "next": "..." },
    "e01":  { "type": "end", "holdLastFrame": 1.0 }
  }
}
```

段类型含义（对齐阿米娜管线）：

| type | 素材 | 循环 | 有声 | 说明 |
|---|---|---|---|---|
| talk | F 整脸说话片，**每配音语种一支** | 否 | 是（音轨封在该语种 mp4 里） | 嘴型和声音天然同步，免做音画对齐 |
| bridge | SE 接段（说话尾帧→等待首帧） | 否 | 否 | 语种无关，单支 |
| wait | SS 等待片（首尾同姿势） | **是** | 否 | QTE 只在这里出现 |
| action | QTE 完成后的动作片（无分支，只有一条） | 否 | 可选 | 若含对白则同 talk 写 `{lang}` |
| end | 无视频 | — | — | 定格末帧 N 秒后交回宿主 |

为什么**语音封进说话片**而不是独立音轨：引擎嵌入视频没有对外的播放时间/暂停接口（`RVideoPlayer` 只有 Play/Hide/SetVolume/SetRate），独立 wav 无法与视频帧对齐；而说话片本来就要逐语种重生成（嘴型不同），把该语种音轨 mux 进去不新增素材，只是封装步骤（不是 UI 合成，不违反「只交原始片」）。**64 那边的独立 wav 保留作源，交付时多一步 mux**——需 64 确认。

字幕：`subs` 的 `t` 相对**本段首帧**计时（播放器用首帧回调起表），`key` 走 Text 表 16 语。无配音语种播 `fallbackLang` 的说话片 + 本地化字幕。

## 1a. 声音层（v0.2，用户 11-10：「整段互动都应该有BGM，其次是一些触碰动作后的环境声…害羞得会嗯，爽朗得会怎么怎么样」）

| 层 | 来源 | 播放规则 |
|---|---|---|
| BGM | `bgm.clip`，独立循环音轨，**不烧进各段视频**（烧进去段间会断） | 播放器 Play 时起播，跨 talk/bridge/wait/action 全程不断；talk 段（及带 `{lang}` 语音的 action 段）期间按 `duckTo` 压低，结束恢复；end 或 Abort 时 `fadeOut` 淡出。**预览模式同样播 BGM**，停在第一个 wait 时 BGM 继续循环，关闭小窗时淡出 |
| 说话语音 | 各语种 talk 片自带音轨（§1） | 不变 |
| 触碰反馈 | wait 段 `sfx[]`，QTE 成功瞬间触发、可多条（反应声＋环境/动作声），带 `delay` | 语种无关；与 onSuccess 段同时起播，不等待其播完 |

- 播放：BGM 与 sfx 走游戏现有 `GameAudio` 通道（不走视频音轨）；进入时暂停全局 BGM（现役 talk 段 `PauseBgm` 同口径），整层结束恢复。
- 资源：放 `Res/Audio/HeroClubQte/`，`.ogg`，响度统一（BGM ≈ -20 LUFS、反应声/环境声 ≈ -18 LUFS，交付前实测记原值→新值）。命名 `heroclub_qte_{bgm|react|amb}_{角色}_{描述}_{nn}.ogg`。
- 角色反应声口径（非语言，语种无关）：星璃（冷艳）＝低低一声「嗯…」或轻呼气；艾琳娜（温柔有威仪）＝轻柔的「嗯」带一点羞；阿米娜（成熟爽朗）＝短促轻笑。环境声跟动作走（衣料摩擦、床单、肩甲扣、海浪…）。

## 2. 配置放哪 / 怎么找到时间轴

**零改表方案（推荐）**：沿用现有找视频的两级口径，只把扩展名换成 `.json`：

1. `HeroSkin.DK_InteractIntimateVideo`（及 Drink/Whisper 两列）如果填的 DK 指向 `*_qte.json` → 走 QTE 播放器；指向 mp4 → 老逻辑。
2. 列空时按命名回退：先找 `HeroClubVideo/RoleF{英雄}_{皮肤}_interact_{层}_qte.json`，有就走 QTE；没有再找老的 `_sbs.mp4`。

好处：不加列、不过 schema-gate、不重生 proto，存量 101402/104303/104203 等零影响；换回老视频只需删 json。
**待核**：DK 系统能否注册 TextAsset（JSON）。不行就只走命名回退（第 2 条），DK 列留给 mp4。

各段视频放 `Res/Video/HeroClubVideo/` 同目录，命名 `RoleF{英雄}_{皮肤}_qte_{段id}[_{lang}].mp4`，规格沿用层视频（1000×1600，H.264 High，30fps；talk 段带 AAC 音轨）。

## 3. QTE 判定规则（三种）

| kind | 判定 | 未完成处理 |
|---|---|---|
| hold | 在热区按下，连续按满 `holdSec`；外圈随进度填满 | 提前松手进度回落，可无限次重按 |
| swipe | 从 `anchor` 热区按下，拖到 `swipeTo` 半径 `hit/2` 内松手；路径不要求精确 | 中途松手光点回起点可重拖；直接点终点不算 |
| tap | 热区内按下并抬起 | — |

共同：单指捕获、副手指忽略；提示完全出现后才收输入；上一节点的按住不穿透到下一节点；界面不显示数字倒计时和「成功/失败」字样。**没有超时分支（用户 11-10：「不操作停在那就行了，不用做分支，台词也不用做2套」）**：玩家不操作，wait 段就一直循环、提示一直在，直到完成合法操作才走 `onSuccess`。`startWindow` 字段删除；`finishWindow` 只用于 swipe 开始后中途放弃的判定（判定后回到本节点待输入）。暂停/失焦：停计时、释放手势，恢复后回到本节点待输入。

## 4. 和 `UIHeroClub.InteractLayer` 怎么挂

```
PlayInteractLayerVideo(layer)
 ├─ timeline = InteractQteTimeline.TryLoad(heroCfgID, dressCfgID, layer)   // §2 两级查找
 ├─ 有 → mQtePlayer.Play(timeline, root: mGoCgVideoRoot, overlay: Root/Cg/QteOverlay,
 │                        onEnd: () => OnInteractLayerVideoEnd(token))
 └─ 无 → 现有 PlayInteractVideo(path, ...)   // 原样不动
```

- 新类 `InteractQtePlayer`（纯 C#，不继承 UI 窗体），放 `Assets/Scripts/UI/Club/InteractQte/`，带 `Play / Abort / Pause / Resume`。宿主在切档、切英雄、关界面（`CloseInteractLayerCg`、OnHide）里调 `Abort`，沿用现有 token 代际防旧回调。
- prefab 只在 `Root/Cg` 下加一个 `QteOverlay`（排在 `VideoRoot` 之后、`FrameOverlay` 之前）：内含提示光圈/箭头/手势小动画模板 + 字幕条。锚点从 canvas 坐标换算到 `VideoRoot` 实际 rect。
- 段切换走现有 `RVideoPlayer.PlayEmbedVideo` 双缓冲：**必须在上一段结束回调的同一调用栈内同步发起下一段**（现有注释已说明，夹 await 会黑帧）。等待段 `loop=true`；QTE 判定完成时直接 Play 分支段，双缓冲换下循环片。
- **开播前预取全部段**（OnDemand bundle 先 ExtractAsync 齐再起播，期间显示现有加载态），否则分支切换时可能要现下载、出现空窗。
- 结束后照旧回 `OnInteractLayerVideoEnd`：关 Cg、回 idle、刷新层按钮。解锁、信物、+20% 属性全不涉及。

## 5. 引擎侧要补的小接口（待核实现量）

| 需要 | 现状 | 方案 |
|---|---|---|
| 暂停/恢复嵌入视频 | 无公开接口 | `RVideoPlayer` 加 `PauseEmbed/ResumeEmbed`（UIVideoPlayer 内部 proxy 应有，待核）；不行先用 `SetEmbedPlaybackRate(0/1)` 兜底 |
| 首帧回调（字幕起表） | 现有加载态逻辑用到首帧事件 | 复用 |
| 静音 BGM | 播放时会 `PauseBgm` | talk 段沿用；wait 段无声也要保持 BGM 暂停，避免段间 BGM 忽开忽关（待核 m_PauseBgm 逐段行为） |

## 6. 发布方式（待 `x3-mr-effect-check` 核）

客户端 UI 代码在 `GameMainLogic.asmdef`（可 DLC 热更），新增 prefab 节点与视频/JSON 为资源 → **初判可只走 DLC、不出整包、服务端零改动**。正式结论等 MR 出来后用工具核。

## 7. 分工建议

| 谁 | 做什么 |
|---|---|
| 本窗口 | 播放器组件 + 宿主接入 + QteOverlay prefab + 引擎小接口；11 月两款至尊的脚本/时间轴/视频 |
| linkang-64 | 阿米娜的时间轴 JSON（按 §1 格式）+ 各段原始片（talk 段 mux 本语种音轨）+ 字幕 key 清单 |
| 共用验收 | 一套播放器先拿阿米娜（素材最全）跑通，再接两款至尊 |

## 4a. 层位不写死：支持「某皮只做 2 层」（11-10 用户定阿米娜只做 2 层，QTE 片放第 2 层）

- 时间轴按「层」挂，不限第 3 层：查找口径对 drink / whisper / intimate 三层一视同仁（§2 两级查找本来就按层名拼）。阿米娜 = `RoleF1020_102004_interact_whisper_qte.json`（第 2 层）；两款至尊 = `…_interact_intimate_qte.json`（第 3 层）。⇒ 64 那边文件名里的层名用 **whisper**。
- **现役代码缺口**：`RefreshInteractLayers` 固定循环 `LAYER_COUNT=3`，三颗层按钮总是全显示，没有「这款皮肤没有第 3 层」的开关。要补一条隐藏规则：某层**既没有视频/时间轴、也没有未解锁首帧**时隐藏该层按钮（零配置，按资源有无判）。待核：隐藏后按钮布局要不要重排（prefab 是否用布局组）。
- 非至尊皮进层互动已有先例：`HasSkinOwnInteract`（月影华裳 103402，皮肤自己配了专属行即可，不走进阶链），阿米娜照此配 HeroClubInteract 皮肤行。
- ⚠️ 给阿米娜配置的人要知道：第 2 层要靠**信物**解锁，信物 ID 只认英雄基准行（1020/0 那行的 WhisperUnlockItem）；解锁第 2 层会永久 +20% 全体攻防（`HeroClubUtils.InteractLayerAffixVal`）。信物从哪来、属性给不给，需要数值侧定。

## 4b. 阿米娜第 2 层不给属性（用户 11-10：信物进钓鱼兑换商店，数值 0d 出；解锁后不加属性）

- 属性取值唯一入口 `HeroUtils.GetInteractLayerAffix`（`CSSharedHotfix`，双端共用），只读英雄基准行（DressCfgID=0）的 `HeroClubInteract` 第 24~27 列 Whisper/IntimateAffixID/Val。
- ☠ 表头写「0/空=不发放」，**代码却是空→兜底 2000（兵种攻击 +20%）**，配置关不掉。
- 方案：加显式关闭口径 **AffixVal = -1 ⇒ 不发放**；空仍走旧兜底（存量零影响）；表头注释同步改。阿米娜：1020 基准行 `WhisperUnlockItem`=信物、`WhisperAffixVal`=-1。开关粒度＝英雄+层（不是皮肤）。共享热更层改动 ⇒ 服务端热更＋客户端 DLC。由本窗口做，并进组件 MR（✅leader 11-10 同意）。
- **信物定号（11-10 leader）**：新道具 **1249「阿米娜·耳语信物」**（0d 出，照抄 1246；五分支核过空号）。本 MR 配 1020 基准行（HCI 第 20 行）`WhisperUnlockItem=1249`、`WhisperAffixVal=-1`；道具行＋商店行（8502 新增 850124，10000 鱼币，限购 1）由 e8 在钓鱼 MR **!5327** 落（0d 交接 `KB\产出-数值设计\X3_11月黑五节日\钓鱼优化_数值_20261105\收口_20261110\阿米娜耳语信物_商店档_1400\README.md`）。第 20 行四格：WhisperUnlockItem 0→1249 / WhisperAffixVal=-1 / WhisperAffixID 留空 / IntimateUnlockItem 不动；共享层判断须先看 Val=-1（ID 空也不兜底）。☠ `WhisperUnlockItem` 列带 `Item.ID` 外键 ⇒ e8 的道具行必须先合或同时合，否则本 MR 导表报引用不存在（✅leader 11-10 选 A：**!5327 先合，本组件 MR 后合**；MR 描述必须写明此前置条件）。
- **存量风险已排除（11-10）**：1020 在 master/dev/df/df11 只有基准行、两层信物=0，master 全历史从未非 0；服务端 `HeroClubMeta.InteractLayer.cs:118` 信物<=0 直接拒解锁（在扣万能信物之前）⇒ 线上不可能有人解锁过 1020 任一层，改基准行 -1 不拿掉任何存量属性。⚠️ 以后 1020 若出别的皮肤且那款要给属性，开关粒度不够，需改成「皮肤行显式关闭优先、否则基准行」。
- 附：1044/1047 至尊属性列为空，现走兜底＝兵种攻击 +20% 一条（非「全体攻防」）。

## 8a. 64 回执（11-10，已定）

1. talk 段封装本语种音轨：**接受**。独立 wav 留作源文件，交付前 mux 成 AAC。
2. 阿米娜宿主：走女仆俱乐部皮肤层互动，暂定**亲昵(intimate)层**，钓鱼活动内不另开入口。⏳层位待用户确认（leader 去问）。
3. 张力条：**不做**。现行图形提示版的三处 QTE 正好对应 hold/swipe/tap，不加第四种 kind。
4. 规格：阿米娜素材 9:16 720×1280/24fps → 64 先居中裁成 5:8 再放大到 1000×1600、转 30fps，锚点按裁后的 canvas 给。
5. 范围：64 先交「开场 → 第一个 QTE」这一段，后续分支先占位 end。命名 `amina_102004_intimate_qte.json` / `RoleF1020_102004_qte_{段id}[_{lang}].mp4`。

## 8. 要 64 / leader 确认的点（原问题，答复见 8a）

1. talk 段把本语种音轨 mux 进视频（§1 理由），64 能否接受？
2. 阿米娜宿主是不是也走女仆俱乐部层互动（哪一层）？还是钓鱼活动内另有入口？——决定 §4 是否要再出一个宿主适配。
3. 阿米娜 QTE 参数（钓鱼张力那套 `qte_review_parameters`）是浏览器原型的玩法参数，本格式只覆盖 hold/swipe/tap；若阿米娜正式版仍要「张力条」玩法，需加第四种 kind，请 64 明确。
