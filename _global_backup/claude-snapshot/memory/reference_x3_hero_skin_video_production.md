---
name: reference-x3-hero-skin-video-production
description: X3 英雄皮肤展示视频(替代Spine)的生产知识库——Spine精髓/模型选型/透明化流水/Prompt库与迭代日志，目标逐版优化prompt到一步到位
metadata: 
  node_type: memory
  type: reference
  originSessionId: 8472eced-268e-4dc5-8a24-08559cc68e5c
  modified: 2026-07-28T08:18:30.326Z
---

X3 英雄/活动皮肤**展示视频**生产专属知识库（替代 Spine 的视频化方案落地production层）。
配套：方案立项见 [[project-x3-hero-skin-video]]；首个消费方=世界杯足球宝贝见 [[project_x3_worldcup_activity]]。
**目的：逐版迭代 prompt，命中后续皮肤一步到位。**

---

## 〇、显示框架与裁切真相（2026-06-15 实测+客户端对齐，最重要先读）
- **皮肤视频显示链**：HeroSkin.DKVideo → EffectDisplay.VideoDisplayKey → 同节点子物体 `VideoRoot`(填满HeroSpine容器) → RawImage，`m_ScaleMode=ScaleToFit`(**保比例、加黑边、不拉伸不裁切**)。
- **历史坑**：旧容器 `HeroSpine`=1024×1536(2:3)，视频是 9:16 → ScaleToFit 两侧留黑边、角色等效缩小 → 我曾用 1.08 裁切放大补偿，结果**把彩球裁出框**（左19/右20/上10帧 被切）。
- **★2026-06-15 客户端拍板：所有皮肤视频统一 1080×1920(9:16)，显示框按此比例**→ 不再 letterbox、不缩、补偿性裁切作废。以后皮肤视频一律原生 1080×1920 直出，不做后期裁切。
- **裁切根因分层**：① 我的补偿裁切（主因，去掉减半）② **AI 生成时大动作本身甩出框**——v8 未裁版举彩球过头(5.2s)/平举到两侧(3.3s)时彩球就出框了(上2/左7/右11)。**所以缩小角色救不了切，是动作够到框外**→ 治本=收敛编舞(彩球只在胸/胯前抖,不举过头不平举到边)，颠球是下半身不受影响。被切的只是彩球pom-poms，身体/头/脚始终完整。
- **角色框定权威参照**：爱莉希雅官方全身立绘 `client/Assets/Res/UI/Spirits/Role/FullLength/Role_F_40.png`(1024×1536,美术按展示框画的标准站位图)=占高95.2%/居中/脚底锚定 → 视频角色按此框定。Spine骨骼实读=890×1467(宽高比0.607)、脚底pivot、SkeletonData scale=0.01(故纯文件算不出屏占比,别试)。

## 一、目标格式（不用猜，游戏已有标准）
- **SBS 透明视频**：左半=彩色画面，右半=alpha 烧成的**白模 on 黑底**，整条并排。Unity 侧 shader 从右半重建 alpha（mp4 存不了原生 alpha，SBS 是标准 trick）。
- **参照物**：`Res/Video/VideoRes/AllianceCard_icon_1_a.mp4`（左绿蛇+右白蛇剪影）= 格式锚。siren/tiamat/egypt 系列同格式。
- 落地：`client/Assets/Res/Video/VideoRes/`，`BubbleVideoPlayer.cs` 播放。
- 现有视频时长基准：4-8s（siren解锁7s/驯化8s、tiamat 5s、egypt 5s、HeroAdvanture 4s）。
- **★另一类=不透明展示视频**（节日/礼包/解锁 showcase，非角色透明）：不走 SBS，就是普通满幅不透明 mp4。**格式锚=`Res/Video/VideoRes/egypt_sphinx.mp4`(尼罗,用户认可的好范本)**：608×1080(9:16)/h264/yuv420p/24fps/~1.5Mbps。同类:summer_love_song(1080×1920)/mecha_unlock(810×1080,3:4)/HeroAdvanture。**分辨率无统一值**(各按展示框9:16或3:4),真标准=「该弹窗/槽位的视频框尺寸」。
- **★★★落客户端仓的视频 = 工程 `client\Tools\VideoTools\compress_video.py`（2026-07-13 皮肤互动定版，别跟下面 GRFal compress_video 混）**：凡是要 commit 进 X3 client 仓的视频，一律 `python client\Tools\VideoTools\compress_video.py -i <file> --no-backup`——H.264/crf28/slower/高度上限1080(竖版缩608×1080)/AAC64k，**参数对齐 `.githooks\video_policy.json`,压完能过 pre-commit 视频校验钩子**。实测每支 5s 互动视频压到 <1MB。⚠️临时文件 `_compressing.mp4` 残留=上次压缩被占用/中断→删了重压。**GRFal `compress_video`(下条)只用于 KB 侧展示片迭代,不用于落库**(落库要过 policy 钩子,归工程脚本管)
- **★★最终压缩走 GRFal `compress_video`，别用本地 ffmpeg 手调参数（2026-06-24 大哥反馈，推翻下方本地 recipe 当最终出片手段）**：大哥实测**直接用 GRFal `compress_video` 工具压出来的效果明显更好**，本地 ffmpeg 手调 crf/preset **参数不对、效果差很多**。→ **定式：成片的最终压缩这一步提交给 GRFal `compress_video`（后端参数已调优），本地 ffmpeg 只保留给 compress_video 覆盖不到的几何操作（SBS 双半 crop+hstack、裁切、缩放、去音轨），不拿本地手调 crf 当最终质量基准**。下方 recipe 仅作 compress_video 不可用时的应急 fallback。
- **不透明展示视频 标准化 recipe（应急 fallback，优先 compress_video）**：项目 ffmpeg `C:/x3-project/client/Tools/VideoTools/ffmpeg/ffmpeg.exe -y -i src.mp4 -vf "scale=W:H:flags=lanczos" -c:v libx264 -crf 28 -preset slower -pix_fmt yuv420p -an -movflags +faststart out.mp4`。要点:①**保原生比例别硬缩**(banner 3:4 就缩 810×1080,别压成尼罗9:16否则裁画面;裁9:16只在弹窗框确是9:16时做) ②`-an`去音轨(UI循环无声) ③crf28=项目移动端标准(恒定质量,氛围动少的循环天然压到几百KB) ④h264/yuv420p/24fps 本就是 GRFal 默认通常无需改。验:cv2 抽首尾帧算差<3=循环没破。案例:深海06装饰视频 kling 9.2Mbps→标准化 810×1080/279KB。

## 一·五、★成片落库完整链路（2026-07-28 马戏节阿米娜案首次全程跑通，之前只有生成没有落库）

> 生成只是一半，**这一段是"怎么进游戏"**。按序执行，每步都有验证点。

### 1. 规格锚（现役皮肤视频实测，落库前对齐）
路径 `client\Assets\Res\Video\VideoRes\HeroSkin\`，命名 `<名字>_sbs.mp4`：

| 现役文件 | 规格 |
|---|---|
| hopkins_skin04_sbs / skin05_sbs / seraphina_sbs / seraphina_skin01_sbs / zuqiubaobei_sbs | **1216×1080**，**0.6–3.3MB**，h264，无音轨 |

⚠️**左半背景现役全是白底**（取样 252,252,252）→ 说明标准流程是**白底原片→抠图→SBS**。
暗场/舞台背景的原片属例外，边缘会混入深色（浅色 UI 上显黑边），能避则避。

### 2. 压缩（关键：一步到位对齐规格）
```
python client\Tools\VideoTools\compress_video.py -i <sbs.mp4> --no-backup
```
- 脚本的 **height=1080 上限**会把 2160×1920 的 SBS 自动缩成 **1216×1080**，正好等于现役规格，不用手算
- 实测 **23.4MB → 1.59MB**，且**音轨自动去掉**（不必为去音轨单独处理）
- ✅**压缩后必验 alpha 边缘**（SBS 特有风险：压缩噪点会让游戏里抠边发毛）：
  取右半转灰度，统计 `15<灰度<240` 的中间灰占比 —— **<3% = 干净**，>8% = 噪点明显要降 crf 重压。本案实测 1.7%。

### 3. DK 双注册（缺一不可）
| 文件 | key 写法 | 说明 |
|---|---|---|
| `client\Assets\Editor\Config\DisplayKey\Display_Video.asset` | `video_amina_skin01_sbs`（**不带 DK_ 前缀**）+ type/desc/**guid** | guid = 视频 .meta 里的 guid |
| `client\Assets\Res\Config\DisplayKey\Path_Video.asset` | `DK_video_amina_skin01_sbs`（**带 DK_ 前缀**） | **keys 列表 + values 映射两处都要加**，漏一处不生效 |

⚠️ 新视频的 .meta 可从同目录现有视频 meta 复制后**改 guid**（别直接复用，会 guid 冲突）。
⚠️ **DK 命名两种风格并存**：`DK_video_<文件名>`（hopkins/zuqiubaobei，较新）vs `DK_video_<皮肤id>`（seraphina 系）。跟新的那种。

### 4. 配置指向 —— 🔴**有两条独立链路，只配一条另一条不会生效**（2026-07-28 血泪修正）

| 链路 | 配置位置 | 生效界面 | 代码 |
|---|---|---|---|
| A. 皮肤本体 | `Hero__HeroSkin.tsv` **col20 `DK_皮肤视频`** | 英雄详情／皮肤预览 | `HeroSkin.DKVideo` → EffectDisplay |
| B. **活动角色展示** | `ActvOnline__ActvOnline.tsv` **col50 `DK_视频`** | **活动界面**（开箱大奖展示等） | `UIHelper.Activity.cs::ApplyActivityRoleDisplay` 读 **`CActvOnlineCfg.DKVideo`**，**压根不查 HeroSkin 表** |

> **本案实证**：只配了 A，结果「英雄界面能看到视频、开箱活动界面不播」。
> 对照组＝世界杯开箱 `101516` 两边都配（col50=`DK_video_zuqiubaobei_sbs`），所以它正常。
> **凡是「活动里展示某皮肤」的需求，A、B 两处都要配。**

`ApplyActivityRoleDisplay` 的规则（注释原文「ActvPrefab[0] 为 Spine/特效，DkVideo 为嵌入视频；二者互斥」）：
- `ActvPrefab[0]` 非空且不以 `DK_video` 开头 → 走 Spine/特效，**视频被忽略**
- 否则取 `cfg.DKVideo`（兼容旧配置：`ActvPrefab[0]` 以 `DK_video` 开头时也当视频）
- 所以**活动配了 Spine 就播不了视频**，排查时先看 ActvPrefab 是不是占着。

🪤**排查「皮肤视频不对」的顺序**：① 活动界面不播 → 查 `ActvOnline.col50` ② 英雄界面不对 → 查 `HeroSkin.col20`
③ 多个皮肤共用同一 DK＝占位没摘（本案 102001 阿米娜与 104001 足球宝贝一度都指向 `DK_video_zuqiubaobei_sbs`）。

### 5. 收口
本地 `ExportTable.py` 绿 → commit/push → `jolt_verify.py <分支>` → 客户端重建 AB → 实机验证。

## 二、Spine 精髓（实机+代码双证，决定视频怎么演）
> 实地扒了 `client/Assets/Res/Spine/` 103 个 .skel.bytes + prefab。
- **皮肤展示=纯 idle 循环，没有入场**。prefab 的 SkeletonGraphic `startingAnimation: idle/idle2` + `startingLoop: 1`（实测 15/15 一致）。`in` 动画虽存在于骨骼数据(54/103文件)但**不是展示起始动画**（用于战斗/获得等别处）。→ **视频只做 idle 循环段，不做入场**。
  - ⚠️ 教训：别从二进制里看到 `in` 就脑补"入场播一次"——必须验播放端(prefab startingAnimation)。用户实机看到的才算数。
- **idle 是多层二级运动，不是整体呼吸**：rig 切成 20-34 部件独立绑骨（实测 Role_F_14：body/Face/eye/HairB后发/Larm1+Larm2双节臂/LXiu袖/QunB裙摆/kua胯/RLeg）。发飘+袖摆+裙摆+手臂微移+眨眼各自不同周期叠加→站姿也"活"。
- Spine 版本 4.1.17；展示只用于"角色立绘展示"（详情/预览/抽卡/获得/礼包），不在战斗/主城/行军。

## 三、演出脚本（角色视角，钩眼为王）
- **★终态架构（必先读，否则会误以为纯静态）**：演出方案最终收敛为 **一条直出片 =「入场表演段 + 落定 + 静态 idle 循环段」整条循环播**，不是纯静态 idle。本章「别动太多」的克制规则**只管后半的 idle 循环段**；前半入场段（拿球跳舞→踩/颠球→兜腋下→落定→表情渐变）是转化钩子，要有戏、不受此约束。入场段编舞 + 单条直出工程铁律见 **第八章**——三章和八章是同一个结论的两半，合起来看。
- **看的人**：纠结要不要冲榜的付费玩家 + 已拥有反复欣赏的鲸鱼。视频=转化面/炫耀面，不是壁纸，不能站桩。
- **心态(以足球宝贝为例)**：我是世界杯的奖赏，我知道你在看我且享受——自信带撩，"你想要我？去赢我。"
- **钩眼三板斧**：①眼神(目光扫镜头+了然微笑，最狠)②招牌beat只挑一个做透③身段曲线在余光持续撩。
- **★用户定调(2026-06-11)：别动太多**。≤3-5s 循环要自然，**动太大循环就假**。
  - 必须有：**胸随呼吸微微起伏**（这类皮肤核心卖点，要克制不浮夸）。
  - beat：**能做出 wink 就够了**，不要转球/抛接/撩发/大幅身段（全是循环杀手）。
  - 足球：完全静止（转动破坏循环）。
- **节奏(3-5s无缝)**：基准帧(主稿姿势)→吸气峰值(胸微起/肩微抬)→中段一次wink→呼气回落→精确回到基准帧。有一拍高潮其余松弛，全程匀速=催眠。

## 四、模型选型 & 透明化流水
**生成模型（generate_video，可选 seadance/hailuo/veo3/sora/vidu/kling/wan/runway/grok/happyhorse）：**
- ✅ **kling = 首选**：唯一成熟支持**首尾帧 fflf**——无缝循环命门(首=尾=同图)；角色首帧驱动稳；不强塞音频。**最短 5s**(到不了3s)。
- vidu：fflf 能更短(1-16s)，但默认带音频。需≤3s时备选。
- seadance：最全能但默认强出音频(UI用不上)。
- happyhorse：强制音频不可关，排除。
- veo3/sora：渲染慢(>10min占比高)、过杀。

**★无缝循环杀招**：kling `ref_types="首帧图像,尾帧图像"` + 同一张主稿传两次 → 首尾画面强制一致。实测首尾帧像素差仅 0.64（肉眼零接缝）。

**透明化链路**（白底主稿→抠像友好）：
```
generate_video(kling fflf, 不透明白底)
  → video_remove_background   (AI逐帧抠像得alpha; 参数 video_path)
  → export_sbs_video(quality高) (打包SBS左彩右白模, 参数 input_videos+quality)
  → 验收: 抽帧比对AllianceCard那张, 右半白模边缘(尤其银白发丝)干不干净/无逐帧闪烁
```
- 抠像最大敌人=杂背景/撞色。主稿纯白底+边缘干净已规避大半。
- **★透明化已实测跑通(2026-06-11 足球宝贝v7)**：① video_remove_background → **.webm原生alpha**(7MB清晰,通用透明) ② export_sbs_video → **SBS mp4**(2160×1920=2×宽,左彩右白模,游戏格式,对口AllianceCard)。实测白模干净、银白发丝没吃边。脚本`gen_transparent.py`。验SBS:左半BGR std高(彩色)/右半三通道差≈0(灰阶白模)。
- ★★**export_sbs_video 的 quality = CRF(越低越清晰),不是0-100百分比!** 实测:q=1→23MB锐度527 / **q=12→7MB锐度509(甜点,肉眼无损,正式用这个)** / q=23→1.9MB锐度434 / q=95→145KB锐度46(被截成51=糊成马赛克)。**之前传95糊掉就是这个坑**。15s片新数据(2026-06-13):q12=25.7MB锐度136 / **q19=11.9MB锐度132(-3%肉眼无差,要"10MB左右"用这档)**。
- ★**最终压缩优先 GRFal `compress_video`（大哥反馈效果更好，本地 ffmpeg 手调参数差很多，见 §一顶部）**；⚠️**口语叫 compress_video，GRFal 实际工具名=`video_compression`**（H.265/HEVC,服务端 ffmpeg;参数 crf 默认28越高越小/preset 默认slower/max_height 默认1080/audio_bitrate 默认64k）。落地=`python C:\Users\linkang\.claude\skills\grfal-api\scripts\call_grfal.py --tool video_compression --file video_files=in.mp4 --params "{\"crf\":24,\"preset\":\"slow\"}"`（输入必须走 `--file video_files=` 不是 params）。注意它的 crf≠§四 export_sbs_video 的 quality（那条走 SBS 导出链,别混）。本地视频处理用项目自带 ffmpeg `C:/x3-project/client/Tools/VideoTools/ffmpeg/ffmpeg.exe`(含ffprobe) **仅用于几何操作**(SBS 双半 crop+hstack/裁切/缩放/去音轨)和 compress_video 不可用时应急。cv2 写不了可控码率 H.264(openh264 下到 cwd 能编但码率失控56MB)，要本地编码一律 ffmpeg、别用 cv2。
- **★镜头拉近定式(治"缩ref后人物变小")**：SBS 双半同窗裁切放大一步到位——`-filter_complex "[0:v]crop=w:h:x:y,scale=1080:1920[L];[0:v]crop=w:h:x+1080:y,scale[R];[L][R]hstack" -crf 19`，从最清晰 SBS 源单次重编码。**倍率用 alpha(右半)逐帧 bbox 扫描找拐点**(入场段贴边合法排除；v8实测1.08=27帧轻微出画可接受,1.10跳到108帧)。底部锚定保脚位。zoom 后锐度数值天然降(插值稀释高频)，别误判为压缩损失。
- ★**export_sbs_video 禁并发**(2026-06-13实测)：同账号两个 export 任务并发会**互相覆盖服务端输出路径**——下到两个字节级相同且 NAL 损坏的废文件(md5 一致)。SBS 导出永远串行跑。
- ★crossfade治循环踩坑:**对高帧间运动视频(seedance~3)做crossfade会重影且首尾差反变大**(循环点被挪进运动段)。高运动治接缝应改"最小差异帧对trim"或接受fflf自然seam,别crossfade。
- 银白发丝若真吃边的保险:重生成背景换**纯绿/品红**(远离银白)再抠。


### ★2026-08-26 实测修正：video_remove_background 已升级成「多档抠像 + 一键 SBS」，上面那条两步链路是旧写法
线上 schema（`GET /api/tools`，本地 `tool_catalog.md` 只写了 `video_path` 一个参数=**过期**）真值：
`video_path` / `model`(默认 **veed**) / `export_platform`(默认 `none`，可 `sbs`) / `export_quality`(默认 **18**) / `key_color`(默认 `auto`) / `keep_soft`(默认 30)

**抠像档位**（参数名 ← UI 标签，档位不在 schema 的 enum 里，是拿非法值逼错误消息拿到的）：
`veed`(推荐) / `veed_fast`(快·省一半) / `bria`(最省·实拍) / `pixelcut`(很省·单镜头) / `birefnet`(开源·**半透明**) / **`ben`**(UI 写 BEN2·开源·卡通) / `chroma`(本地色键·**零 API 成本**)

**🔴 我们一直在踩的两件事**
1. **绿幕/纯色源片还在付 veed 的 AI 抠像钱。** 我们的流程本来就要求生成时用纯绿幕/纯白底（`type-game-video` Step 5 判据、`video-model-routing` §3.5 正路第1步），这类片子该走 `model=chroma`——零成本，且**全片只算一次键色**、不逐帧漂、边缘不闪（AI 逐帧抠像的闪烁根因）。08-14 任务备注「输入为自然动作绿幕10秒视频」却走了默认档，就是这个漏。
2. **两步可以并成一步**：`export_platform="sbs"` 直接出 Unity 左右分屏，不用再调 `export_sbs_video`。顺带消掉两条既有坑——① `export_sbs_video` 禁并发（服务端输出路径互覆盖，见上）② errata 2026-08-20 `export_sbs_video` 误传 `video_path`（它要 `input_videos`）。
   ⚠️ **必须显式写 `export_quality=12`**，工具默认 18，我们实测甜点是 12（见上一条 CRF 实测）。

**实测证据（2026-08-26，零成本跑通）**：合成 540×960 绿幕片 → 单次调用 `{"model":"chroma","key_color":"auto","export_platform":"sbs","export_quality":12}` + `--file video_path=<本地mp4>`
→ 出 **1080×960**(=2×宽) h264/yuv420p/24fps/3.0s；alpha 半边纯黑 92.3%/纯白 7.18%/过渡仅 0.5%，彩色半边残绿 0.002%。服务端内部路由到 `video_chroma_key`。

**🔴 半透明能不能抠出来，只取决于源片幕布饱和度（2026-08-26 凌霜至尊 A/B 实证，推翻按 UI 标签的选型）**

同一角色、同一金色钟环、两版源片，量第 72 帧 alpha：

| 源片背景 | 抠法 | 全帧半透明像素 | 光环 ROI 保留率 | 背景抠掉没 |
|---|---|---|---|---|
| `#7CB986` 饱和 **33%**（AI 出的"绿幕"） | veed | 3.81% | 47.8% | ✅ |
| 同上 | birefnet | 2.03% | **21.8%（光环被删掉近八成）** | ✅ |
| 同上 | chroma | 89%（alpha 退化成亮度图） | — | ❌ 背景 alpha 仍 241 |
| `#0ED20D` 饱和 **94%**（真绿幕） | **chroma** | **14.83%**（非绿区 20.88%） | **镂空完整** | ✅ alpha 均值 **4.5**，残绿 0.19% |

1. **⚠️ 别信 UI 给 `birefnet` 打的「半透明」标签 —— 实测它是这批最差的一档。**
2. **真半透明只有色键给得出。** AI 抠像（veed/birefnet/bria/pixelcut）是二值分割主体、不解 alpha 方程，
   薄纱/光晕/烟雾一律压成实心，调参救不回来。
3. **色键成不成 = 源片幕布饱和度。** ≥80% 干净；33% 连背景都抠不掉。所以**生成阶段就得钉死绿幕**
   （prompt 写 `isolated on solid chroma green #00B140`），且**抠之前必验**：
   `python "C:\ADHD_agent\KB\方法论\tools\greenscreen_check.py" <源片>`（判据=饱和≥80%+色相绿/蓝带）。
4. `keep_soft` **别乱调**：默认 30；调到 90 实测把 alpha 拉成亮度图。
5. **errata 2026-08-14 的真正解**：当时结论"带特效视频优先复用原生 Alpha/SBS、禁普通抠背景补救"方向对
   但没到根因 —— 根因是**源片幕布不合格**；换 94% 饱和绿幕重出一版，普通色键就能还原光环镂空+薄纱半透明。

**☠️ 色键链路禁并发（比 export_sbs_video 那条更广）**：服务端输出文件名按**源片 hash** 命名，
**同源不同参数会互相覆盖** —— 2026-08-26 实测 chroma keep_soft=30 与 =90 两个任务返回同一 URL、同一 md5。
要对比参数：串行跑，或先 trim 源片让 hash 不同。

**按源片选档（新默认路由）**
| 源片 | 档位 |
|---|---|
| 幕布饱和 ≥80% 的真绿幕（应该是绝大多数——生成时就该钉死） | `chroma`（零成本，且唯一保半透明） |
| 幕布不合格但只要主体、不在乎半透明 | `veed`（先试 `veed_fast`，省一半）；**必须明确告知用户薄纱/光效会变实心** |
| Q版/卡通描边 | `ben` |
| 真人实拍素材 | `bria`（最省） |
| 含半透明且幕布不合格 | **别抠，重出源片**。硬抠等于白花钱 |

**同期发现的两条工具面真相**
- `call_grfal.py --list-tools` 是脚本里**硬编码的 36 个死列表**，不查线上。要真值一律 `GET /api/tools`（带 Bearer）。
- 线上 **154** 个工具，`grfal-api/references/tool_catalog.md` 只记 **53** 个，缺 102。跟我们业务对口的新工具：**`video_anim_decompose`**（循环特效视频→静态底图+局部帧动画图集+Unity shader+一键导入 zip，正对「特效想用视频但性能扛不住」）、**`chroma_key`**（图片版绿幕，可替掉本地 `chroma_key_remove.py` 家族）、`video_to_sprite_sheet` / `video_interpolate` / `video_concat` / `video_to_image` / `url_video_download` / `segment_image` / `restore_image`。
- ⏳ 未落地：`x3-media`/`x2-media` 的 `type-game-video.md`、`video-model-routing.md` §1 那行、`tool_catalog.md` 三处还是旧两步写法，等用户点头再改（是共用 skill 文档）。

## 五、调用 & 工具坑
- ★★**认证正解(2026-06-12实测)：用 `~/.config/grfal-api/token_store.json` 的 Bearer access_token（长效到2036），别再注入 `GRFAL_COOKIE`**。call_grfal 优先级=GRFAL_COOKIE > token_store，设了过期 cookie 反而把好 token 顶掉→401。浏览器 session cookie 内嵌的 access_token 只活几天(x2-media config.json 那份 06-05 就过期了)。下载结果文件也用 `Authorization: Bearer` 头。验活：`GET /api/tasks?page=1&page_size=1` 带 Bearer 应 200。
- ★★**还有一处暗雷：`GRFAL_COOKIE` 曾被设成 Windows User 级环境变量**（每个新进程自动继承，脚本里不设也会中招）——2026-06-12 已删（`[Environment]::SetEnvironmentVariable('GRFAL_COOKIE',$null,'User')`）。生成脚本统一开头 `os.environ.pop('GRFAL_COOKIE', None)` 兜底。
- ★cookie/token 失效症状=**轮询整场空状态**(check-task 返 `{"success":false,"error":"...401"}`,脚本解析不到 status 空转到超时像"还在跑")。轮询必须对 `success:false` fail-fast；后台跑生成脚本**别加 `| tail -N`**(截掉 task_id 断线无法续查)。
- generate_video 是 long_running：`--submit-only` 拿 task_id 再 `--check-task` 轮询，**别 --sync**。轮询间隔 20s，video 可能 5-12min。
- 脚本开头 `sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')` 防 GBK 崩。
- ★**cv2.imwrite 写不了中文路径(Windows,静默失败返回False不报错)**——KB 路径全中文必中招；写帧一律 `cv2.imencode('.png',fr)[1].tofile(path)`（读 VideoCapture 中文路径反而没事）。
- result 可能嵌套 list，递归 flat 展开；下载带 cookie header。
- `aspect_ratio`：~~永远传 auto~~ **(2026-06-12修正)auto 会抽风**——竖版首帧 ref 也可能随机出 1920×1080 横屏(seedance 实测)；**纵向视频显式传 `'9:16'`**，auto 只在无所谓画幅时用。
- 验无缝循环：cv2 抽首帧/尾帧算平均像素差，<3 很好 <8 可接受。
- 生产脚本：`KB/产出-本地化与美术/X3/足球宝贝爱莉希雅/视频/gen_skin_video.py`（kling版,改 REF/PROMPT 复用）+ `gen_skin_video_seedance.py`(seedance版)。
- **循环预览**：`_loop播放.html`(引同目录mp4,可切版对比;别人单收HTML打不开,要连mp4一起)。⚠️HTML里只能引 GRFal 原片(H.264)；**cv2 VideoWriter('mp4v') 重编码的文件浏览器播不了**，本地播放器才认。
- **透明抠像验证**：`_透明验证.html`——把带alpha的webm同时叠在棋盘格/绿/深蓝三背景上循环播,直观看发丝/碎边/残底干不干净(换webm名复用)。
- **★视频单文件分享**：要发群/给别人看循环效果,把mp4 base64内嵌进HTML(`<video src="data:video/mp4;base64,...">`)生成自包含单文件,谁都能双击循环播,不依赖外部文件(3MB mp4→~3.8MB html,IM当文件发OK)。

## 六、Prompt 库（中文定稿对措辞 → 提交转等价英文，英文对动作约束/seamless服从更稳）

### 当前最优·英文（v1 实跑版）
```
Subtle looping idle animation of the same character, identical to the reference image.
Locked camera, the character stays standing in the exact same pose and position, no walking, no turning, no big gestures.
Motion budget — keep it MINIMAL and natural:
1) gentle breathing: chest rises and falls softly (a subtle, alluring breathing dynamic), shoulders lift and settle very slightly;
2) ONE single natural wink (one eye closes and opens once, smoothly);
3) hair tips drift faintly as if in a light breeze; the skirt is almost still with only a faint sway;
4) soft golden ambient particles float slowly upward in the background, gentle gold rim-light shimmer.
The football under her arm stays completely still.
Everything returns exactly to the starting pose — seamless perfect loop, first and last frame identical.
Preserve the character's face, outfit, colors and art style exactly. High quality, smooth, no flicker.
```
### 当前最优·中文（对措辞用）
```
同一个角色的轻微待机循环动画，与参考图完全一致。镜头锁死，角色站定保持完全相同的姿势和位置，不走动、不转身、不做大动作。
动作幅度——保持最小、自然：
1) 轻柔呼吸：胸部柔和地微微起伏（微妙、撩人的呼吸动态），肩膀极轻微抬落；
2) 一次自然的 wink（单眼缓缓闭合再睁开，仅一次）；
3) 发梢如微风轻拂般细微飘动；裙摆几乎静止仅一丝轻摆；
4) 背景柔和金色粒子缓缓上浮，金色轮廓光微微流动。
腋下足球完全静止。一切精确回到起始姿势——无缝完美循环，首尾帧完全一致。
精确保留面部/服装/配色/画风。高质量、流畅、无闪烁。
```
### 可调旋钮（每轮只改一处）
- 呼吸/胸幅度：`subtle, alluring` ↔ 更明显/更收敛
- wink：可加"右眼、循环中段触发"
- 粒子/扫光：白底上看不太出且给抠像添边缘噪点→**可删，等UI层另加特效**
- 裙摆：`almost still` ↔ 放开更飘

## 七、迭代日志（命中要点后固化为"一步到位"模板）
- **v1**（kling fflf 5s）：无缝✅(0.64)/121帧24fps/1244×1660/白底✅。
- **v2**（同上+胸升主角/加腿/删粒子/wink降级）：无缝✅(0.62) 但**帧间运动暴跌 avg0.13峰0.23**（参考是0.4-0.9）→ 太木。**根因：minimal/never/almost still 等压制词叠加把动作压死**。
- **v3**（治糖人:整体联动重心线+解锁头眼神+胸夸张）：无缝0.64/运动0.27(回升但仍偏低)。
  - ★糖人病：**动作写成清单(胸一条/腿一条/发一条)→模型各部位独立动、头卡死=糖人无欲望**。修法=**写成"一条贯穿全身的重心线"**(重心移→胯→腰→胸→肩→头→眼神)，强调"整体协调、绝不各动各的"。
  - ★运动幅度带=**0.4-0.9**(用户认可实机Spine录屏实测)，prompt压太狠跌到0.1太木。
- **v3 鉴定（sub-agent 扮氪佬，只问色不色/吸引力/购买欲，不碰技术指标）**：色4 吸引3 购买欲2/10。批"像拍证件照、人是死的、性张力为零"。
  - ★★**根因暴露**：v1-v3 用 **fflf 首尾=主稿**锁死，而**主稿是端正立正立绘**→姿势/表情被框死,动作只能在"立正"上微调,撩不起来。要治本得动起点(A:重出有张力的撩人主稿当首帧 / B:松开fflf锁)。
- **v4**（高冷冷扫版）：见用户判。
  - ★★方向之争结论(真心讨论)：**高冷反差≠谄媚直球,是更高级的氪佬撩点**(买"高傲女神"的征服欲)。但 **高冷≠呆**:静帧看着像,气场相反——高冷=慵懒冷扫+睥睨+有体态;呆=躲闪+空眼神+立正。v3不是高冷是"没被导演到"。
  - ★高冷可导演的细颗粒(别写"高傲冷冽"这种糙词)：**冷热反差**(身热=呼吸曲线/脸眼冷=漠然)+**冷扫镜头三段**(目光斜侧懒飘→慢悠悠横扫到镜头停半拍睥睨不笑→懒懒飘开)+**慢**(慢半拍=高冷内核)+**下巴微抬做静态高傲基线(非动作,否则破循环)**+不笑。

- **v4 嘴部踩坑**：v4 给"嘴角微不屑"许可→AI 把嘴做成一张一合/露齿/warp,循环放大成"抽象脸"。
- **★真Spine脸部配方(扒参考录屏分区量化得出,已验证)**：
  - 运动量级 **胸(2.3-4.3) > 脸/头(0.9-2.2) > 下身(0.6-1.9)**,胸=呼吸是绝对主角。
  - **嘴=一个闭合的稳定形状,从不张开/不变形/不露齿**;脸部"活气"主来源是**头微侧倾/晃 + 眨眼**,不是嘴。(汉服参考实证:两帧嘴同形,只是随头平移)
  - ★所以锁嘴要**锁"形状"不锁"位置"**:嘴形全程不变但可随头平移。v5前我误写"嘴完全不动"→会连头部自然侧倾一起锁死成呆脸,错。
- **v5(脸修正:运动优先级胸>头>眼+锁嘴形状)**：✅**嘴根治**(抽帧两帧同闭合形,不再抽象)+脸高冷+眨眼冷扫出来了。⚠️但运动仅0.15(比v3/v4更低)——**精细脸部约束会连带把胸/头幅度压低=又偏木**。下版方向:保持锁嘴形,单推胸呼吸+头侧倾幅度(目标运动0.3-0.4)。
  - ★通则:**立绘视频脸部=头微侧倾+眨眼给活气,嘴锁形状(非锁死位置),五官变形慎给**。

- **v6(求自然/不锁嘴)**：运动跌到0.11(最低,太木)且嘴仍微张。→ **★kling 纯prompt撞墙(模型级,措辞绕不过)**：① kling 给2D立绘做脸,**嘴必张/warp**(锁也张不锁也张);② 一压"自然温柔"就几乎不动(0.1),一推动作就warp,**俩近乎互斥**。结论=该换工具层解,不是再调prompt:A换模型(seedance/vidu试2D脸是否更稳) B后处理冻脸(kling出动作+脚本把下半脸用主稿原图盖回,镜头固定头微晃可对齐) C推幅度认嘴动。
- **v7(seedance,只换模型/prompt同v6)**：★★**破局**——seedance 一发解决困了6版的两墙：**嘴稳了**(抽帧闭合不变形,远好于kling)+**运动3.2**(真Spine量级,终于活,kling才0.1-0.27)。代价=**首尾差1.79**(kling是0.6,seedance的fflf首尾同图锁得没kling紧,循环接缝可能轻微跳)。1080×1920/默认带音频。
  - ★★**模型选型修正(推翻§四"kling首选")**：**角色立绘idle视频改首选 seedance**——kling 给2D立绘脸必张嘴/warp且压不动是模型级硬伤;seedance 脸稳+动得足。kling 的强项只剩"fflf首尾锁得紧(0.6)循环无缝";seedance 接缝(1.79)需后续治(强化fflf/crossfade/视频循环工具)。
  - 脚本:`gen_skin_video_seedance.py`(model=seadance)。

## 八、入场片方向(2026-06-12晚,大哥定调；终态=单条直出带循环)
- **★终选架构(v4,用户逐步收敛)**：~~两条视频+程序切换~~ → **一条 10s 片含全部**（入场1.2s→舞2.3s→踩球0.5s→颠球2.2s→兜球0.8s→落定+表情渐变1s→高冷idle呼吸2s），fflf 首=入场版图/尾=高冷循环基准帧，客户端**循环播整条**（循环点=待机→再次入场，叙事自洽）。三大优势：①无拼接缝（拼接版缝处光影漂移 diff 32-36 用户嫌过渡不自然）②**程序零改动**（直接替换原循环mp4走现有链路，"入场播一次→切循环"需求作废）③seedance 单镜 10s 七阶段时序 prompt 实测扛得住（颠球/表情弧线都在拍上）。
- **★用户铁律(2026-06-12定死)：皮肤视频全部一条直出，不拼接**。拼接方案(SegA+SegB+渐变缝)技术终缝0.0但缝内光影漂移肉眼仍突兀，被毙两次。时长不够就先探 submit 是否接受更长 duration（seedance 15s 实测可提交），别想当然按 10s 上限切段。idle 加长也写进同一镜的 Phase 时序里。
- **超框治理(v6实测)**：①检测=`check_video_edges.py`(每帧四边3px条带扫暗像素,对照v8基线全0；right前几帧=入场合法/bottom=阴影合法/top+left大量命中=真超框)；②**prompt 写 CRITICAL FRAMING RULE 模型不听**(v6照样left 118帧超框)——**治根=把首尾参考帧人物整体缩90%再喂**(画幅不变四周让出安全边距,模型全片继承构图尺度)+甩臂限肩高措辞。两张 ref 必须同比例缩(只缩一张会造成全片缓慢缩放漂移)。缩放 ref 的副作用：ref 原底色(视频帧灰调)≠填充白边 → 成片有灰色内框，**去背后消失无害**；介意就缩前把 ref 底色统一成填充色。v7 实测缩90%后超框从160+帧降到个位数真命中(球最高点蹭1px,圆形+运动无感)。
- v7→v8：idle 段又被压制词写木（"only soft/very slight"复犯§七5号坑）→用户要"摇晃+突出胸部"。v8 Phase7 配方：**髋部主导左右摇+一条波传导(腰→胸→肩→头)+胸部呼吸明写成 visual centerpiece+发穗滞后半拍**——idle 段措辞永远从"动态感"起笔，别从"安静"起笔。
- **★时序控制真相(v9实测)**：prompt 里的 Phase 秒数 seedance 基本不遵守（写"7s内完成表演"实跑9.5s）——**压时长=砍动作内容**（舞砍成单组合/颠球砍成单触），模型按内容量自然铺时长，数字只是参考。验时序=抽目标秒数处的帧看演到哪了。
- **★动作要可数才会被执行(v10→v11)**：氛围形容词("lively sway/rhythmic"之类)模型常直接丢弃——v10 idle 运动量掉到2.91(比老循环3.72还低)。要某个动作必现就写成**可数节拍**："左…右…左…右，约2秒一个周期、共3个周期、NEVER frozen"。idle 运动量尺子：<3.5=木头, 4-7=正常活, 量法=帧间平均像素差。
- **抽卡操作法(用户定)**：单条直出框架下"只改某段"=基于上一好版微调该段 prompt 后**整条重摇抽奖**（接受其他段走样风险，walk back 就回上一版 prompt）；**同 prompt 并行双发**翻倍中奖率（成本=时间不变）。
- **★★prompt 长度=注意力预算(v11→v12 决定性实验)**：七阶段+一堆铁律的 350 词长 prompt 里，可数节拍照样被丢（v11 摇晃 1.20 史上最木）——**瘦身到 200 词（表演段压成两句、把摇晃段标 THIS IS THE MOST IMPORTANT PART）→ 摇晃 7.89 复活**且时序/球可见全保住。定式：**已验证模型会演的内容只给短提示，token 预算砸给最容易被丢的那一段**；每段诉求竞争注意力，堆细节=自我稀释。
- 道具消失坑：长 idle 段里被夹的球可能被彩球挡住或短暂"消失"→prompt 加"from this moment until the very end the football stays clearly VISIBLE tucked, never vanishing"。
- idle 加长直接写进同一镜 Phase 时序(用户铁律禁拼接)；gen_idle_tail.py 仅作历史 fallback 保留。
- **架构升级=Spine in+idle 搬到视频**：入场片(播一次,首帧自由) + 现有idle循环片。入场尾帧必须=主稿帧(循环入点)→无缝交棒。⚠️**需程序支持"入场播一次→切循环"**(现链路单视频循环)，命名约定提议 `xxx_in_sbs.mp4`。
- 大哥两反馈：①视频人物比spine靠下靠左(实测视频帧内人物居中满幅→是容器适配vs Spine锚点的系统性差异,治本=客户端加offset,**平移暂缓**) ②夹着球跳舞不合理→入场叙事=入场拿彩球跳舞→颠球→夹腋下→落定主稿→接循环。
- **三步生成链**：①开场版图(gpt改图保身份:人移右缘迈步+球放地面+腋下球去掉) ②SegA 0-5s(首帧=版图,seedance:入场两步→原地舞2.5s→舞收脚尖抵球定格,尾帧自由→抽实际尾帧) ③SegB 5-10s(fflf 首=A尾/尾=主稿:脚尖挑球→膝颠→脚背颠两触→兜进左腋→落定)。concat 零接缝(段间帧严格相同)。
- 颠球=最高崩险(球物理+脚接触),两触起步崩了减一触；逐秒分镜含动画原则(预备/跟随重叠/缓出)在会话2026-06-12,脚本 `视频/入场/gen_intro_*.py`。
- **★缝处理定式(v1实测)**：fflf 锁帧只锁姿势锁不住渲染光影(缝处人物区diff 32-36/背景区<6)。解法=`assemble_intro.py`：缝1(段间同姿势)4帧 crossfade；缝2(入场→循环交棒)**10帧渐变到循环首帧真像素+终帧=循环首帧本体**→终缝diff 0.0,客户端切视频零跳变。同姿势缝才可 crossfade(高运动缝仍禁用)。SegB 尾帧 ref 用**循环视频实际首帧**(不是原始主稿——那不是交棒点真像素)。
- v1实测亮点：SegA 尾帧自然演成"脚踩球"(比分镜的脚尖抵球更顺)→ SegB 顺势改踩球回拨挑起;seedance 颠球(挑起→膝颠→脚背→兜进左腋)一发可用。
- **★表情连续性原则(v1用户反馈)**：入场片表情要为"交棒进循环脸"服务——循环是高冷脸则入场全程笑容收弱(克制闭口浅笑)+落定段写"表情用整整一秒连续渐变到终帧的高冷沉静"，禁突切。曾想反向改循环成微笑营业版，用户拍板**循环高冷表现好不动，改入场迁就循环**——定式：先定循环的脸，入场表情弧线倒推。
- 包体账:入场10s(~7MB)+循环5s(3.5MB)≈10MB,成片后跟大哥确认值不值。

### ★皮肤视频撩人 prompt 心法（跨版总结）
1. **撩不撩的根在起点图**：fflf 锁主稿→主稿端正则视频再调也端正。撩人主稿(有张力姿态+眼神)是地基。
2. **眼神给不给镜头 = 死活线**：不给=证件照/糖人;给(无论暖撩还是冷扫)=活。
3. **写"一条动作线"不写零件清单**：否则各动各的成糖人。
4. **情绪要细颗粒可导演**：别用"性感/高冷"糙词,拆成眼睑/嘴角/节奏/重心的具体微行为。
5. **压制词(minimal/never/almost still)会叠加压死动作**,克制用。
6. **氪佬视角验收**(色不色/吸引力/购买欲)比技术指标(联动/幅度)更接近真实成败。
- 用户定调：**纯prompt死磕出一个好的就通吃,不走动作迁移捷径**。
- 参考素材：`皮肤视频_参考/`(文件名=用户点评:胸部好×4/姿势自然/腿不错/整体都好,实机Spine录屏900×1600;_分析/有抽帧)。


## ★重裁皮肤头像/英雄卡：源必须用「已抠好的立绘规格图」，不能用白底主稿（2026-07-28 实证，废了一轮）

**翻车**：要把头像的脸裁大一点，我直接拿主稿 `*_entrance_firstframe_1080x1920.png`（**白底 RGB**）重裁，
再套现役头像的 alpha 当柔边遮罩 —— 出来三档**全废**：白底从新轮廓的缝隙里透进来，
人物旁边挂着一坨白块（举起的手臂、帽子外侧尤其明显）。

**根因**：现役头像的 alpha 是**按旧裁切的人物轮廓**烤好的柔边形状。换了裁切框，
轮廓就对不上了，遮罩里"本该是人物"的区域落到了背景上，而背景是白的不是透明的。

**正解**：源用同一批派生出来的 **`规格图/Role_F_20_Skin01_*.png`（RGBA，已抠好）**，
判据＝它的透明占比应当约等于主稿的白底占比（本案 73.7% vs 72.9%，对得上就是同一张已抠版）。
然后：

```python
crop = src_rgba.crop(box).resize((256,256), Image.LANCZOS)
arr  = np.array(crop).astype(float)
arr[:,:,3] = arr[:,:,3] * oval_mask     # 人物自身alpha × 现役柔边椭圆遮罩(/255)
```
**alpha = 人物alpha × 柔边遮罩**，两者相乘而不是相互替换 —— 这样换任何裁切框都不会漏底。

**顺带：头像构图的量化基准**（同英雄横向对比得出）
- 脸占画高：剑姬 skin02 ≈40%、原皮 Lv1 同量级 —— **约 33-40% 是可读区间**
- 低于 30% 就会被反馈「看不清脸」（魅影初版把整顶礼帽含羽饰都框进去，脸只剩约30%）
- 帽子类大配饰**允许被画幅切掉**（剑姬就是切帽檐），别为了保住配饰牺牲脸
- 出多档（脸 39%/33%/28%）给用户挑，比自己拍板快 —— 这是审美判断不是技术判断

## ★2026-09-01 周年两皮实操：SBS 全链路新结论（赛米拉101703 / 玛琳娜103303）

**产物**：`KB\产出-本地化与美术\X3\周年+万圣皮肤首帧图\展示视频\samira_skin03_sbs.mp4`(336KB) / `marina_skin03_sbs.mp4`(329KB)，均 1216×1080 / 30fps / 左半白底 / 右半中间灰 1.7% 与 2.1%。

1. **GRFal 导出的 SBS 左半是黑底预乘，不能直接落库** —— 现役 5 支皮肤 SBS 左半全是白底(alicia 252 / zuqiubaobei 255)。修法固化成工具 `KB\方法论\tools\x3_sbs_finalize.py`（反预乘→白底重合成 + 内部实心化），见 [[reference_x3_kb_tools_catalog]]。⚠️ 别用 ffmpeg 的 `format=gray,negate,format=rgb24` + `blend=addition` 走这一步——gray→rgb24 走了限带 YUV 数学，G 通道会偏(实测出 255,119,255 品红角)，只能 numpy 逐帧算。
2. **色键(chroma)会在角色内部高对比线上留半透明灰线**（衣缝/发丝/剑身），中间灰占比 4.77% 超 3% 门槛；AI 抠像(veed)反而没这问题(1.68%)。⇒ **chroma 出片必过内部实心化**，veed 出片可跳过。
3. **两条源片路线都验过，按角色发色选**：赛米拉(粉发深蓝金礼服)= 复用既有白底展示片 + `veed`；玛琳娜(**铂金白发**，白底会吃发丝)= 先把首帧图抠出来贴到 `#00B140` 绿幕 9:16 画布 → seedance 出片 → `greenscreen_check.py` 验(实测饱和97% 合格) → `chroma` 零成本抠。
4. **seedance idle 无 fflf，循环接缝靠"最小差异帧对 trim"救**：玛琳娜原片首尾差 3.93，扫全帧对(约束 ≥90 帧)得 i=5/j=120 差 2.64，trim 后 4.83s。比 crossfade 靠谱(KB 已记 crossfade 对高运动片会重影)。
5. **落库命名 = `<英文名>_skin<NN>_sbs.mp4`**，DK 键走**皮肤 ID 风格** `DK_video_<skinID>`（实查 Path_Video.asset：`DK_video_104301`→`lingshuang_skin01_sbs.mp4`；新皮肤全用 id 风格，"跟文件名风格"那条只适用旧件）。
6. 🪤**玛琳娜 Skin01/Skin02 的立绘+英雄卡+头像+SBS 视频+DK 全齐了，但 HeroSkin 表零配置**（`marina_skin01_sbs.mp4`/`marina_skin02_sbs.mp4` + `DK_video_103301/103302` 都在树上）——别的线先导了美术没落表。所以周年黑潮舰长取 **Skin03**，别去占 01/02。


## ★铁律升级（2026-09-16 👤复述并推广）：**不止皮肤视频，所有视频都一条直出，不拼接**

原文只写了「皮肤视频全部一条直出」（2026-06-12 定死）。09-16 做万圣至尊皮**宣传 CG**（不是皮肤视频）时
我提了个退路「战斗 8s 单独出 + 特写 2-3s 单独出再拼」，👤当场否掉：**「不要做拼视频，要做就全部生成」**。
⇒ **这条适用于所有视频类产物，不限皮肤视频**。
**一段演不好的正解＝整支重跑并砍动作内容**（seedance 不遵守 prompt 里的秒数，压时长只能靠减动作数量），
不是把片段缝起来。拼接被毙的老原因仍然成立：技术终缝能做到 0.0，但缝内光影漂移肉眼仍突兀。

## ☠ `compress_video.py` 要 `--input/-i`，且它是**重编码**不是「剥音轨」（2026-09-20 实测）

压提亚马特双动态卡面时踩的两个小坑：
1. **参数名**：位置参数不行，必须 `--input/-i`（`-i` 短写可用）。凭印象写位置参数直接报错。
2. **它做的是重编码**（走 ffmpeg 全量转码），不是"把音轨丢掉"的轻操作 ⇒ 时长×分辨率大的片子要算时间，
   且**画质会再掉一档**。只想去音轨就别用它，直接 `ffmpeg -an -c:v copy` 零损失。

配合本文 §「所有视频都一条直出，不拼接」一起看：**直出的片子尽量别再过一遍压缩**，
每多一次转码就多一次不可逆的质量损失；要压就在**交付前压一次**，别在中间环节反复压。

## ☠ 竖屏视频进仓压缩必传 `--height 1920`（2026-09-24 万圣至尊 CG）
`client/Tools/VideoTools/compress_video.py` 默认 `--height 1080`（按高度限），竖屏 1080×1920 会被压成 608×1080；
仓库 policy 实际允许 `max_height_portrait=1920`。竖屏 CG：`python compress_video.py -i <mp4> --height 1920`。
720×1280 成片超分用 GRFal `video_upscale model=gaia_cg`（2×→1440×2560，保源帧率），再由上面压缩收到 1080×1920。

## 10-15 女仆俱乐部 9 支批量（黑五艾琳娜/星璃 4 款 36 支）
- ☠ 透明主稿里没抠净的背景缝（四肢/辫子间的不透明纯白块）会被 seedance 当画面内容一路带下来，绿/品红幕都抠不掉 ⇒ 转 SBS 后跑 `KB\方法论\tools\x3_sbs_kill_white_holes.py`（逐帧清近纯白低饱和大连通块；铂金发/白纱角色别用，先 `--dry` 看面积）。根治 = 做首帧前先查透明主稿的白缝。
- `x3_heroclub_sbs_finalize.py` 已支持品红幕（四角自动判；品红走 geq 去溢色，不走 despill）——绿衣服角色首帧用品红幕。
- ☠ 拉弓姿势的角色，「摸手」让拉弦手去做动作 ⇒ 箭悬空。改写成「手指一直扣着箭和弦，只轻动/松一点弦再拉回」；「摸身体·高」要写死不转侧身、背景月亮等大道具保持完整，否则会转身缺一半。
- 节奏：每批 ≤3-4 个 worker 提交，worker 回 pending_poll 后主 agent 用 scratchpad `pollt.py` 后台轮询下载；验收用 10 帧/行联系表，可疑处再按 0.25s 密抽（单张联系表会漏帧误判，如魔典「消失」实为没抽到）。
- 私密皮俱乐部 9 支（10-15 黑五 104704/104405，18 支全过闸）：prompt 不写暴露度，只写「wearing the exact outfit of the first frame: a long flowing <色> silk night gown」，尺度全靠首帧锁；☠「摸身体·高」照普通皮模板会转成**背对镜头**，私密皮必须加「FACING THE VIEWER the whole time, NEVER turns around」。首帧前先在透明主稿里查头发/手臂间的灰白缝（白金发角色不能到视频阶段再按白色清）：框内找「亮+低饱和」最大连通块清掉，种子点洪水填充容易点到皮肤上。
- ☠ **2026-10-16 赛米拉侍酒师 SBS：prompt 写「swirls the wine in the glass」，seedance 把它画成杯外一圈红色旋涡光环特效**（0.7s/7.3s 等帧，技术指标全绿只有目检能抓）。酒杯/液体动作只写物理动作（holds by the stem / lifts / lowers），并补「NO visual effects, NO coloured ring, NO swirl effect, NO motion trails」。

## 10-29 提亚马特二期 5 支视频（KB `提亚马特_二期_20261016\视频_v1\`，决策记录同目录上级）
- ☠ GRFal `model=seadance` = Seedance **2.0**；要 2.5 必须写 `seadance25`。同 prompt 对比：2.5 首尾差 1.2~1.8 vs 2.0 的 3.0~3.4，2.0 末 3 帧会「硬吸回」首帧（帧间差跳到中位 2 倍），2.5 没有。2.5 默认出 HEVC 1440²+AAC。
- ☠ Seedance 不收「只传尾帧」→ 进场类要么首尾都传，要么先 EDIT 一张「同场景、主体只剩远处剪影」的开场图当首帧。
- ☠ prompt 里出现 ring/circle（哪怕写「粒子推开一圈」）就会长出光环/环波扫过背景；改写「NO light rings / halo / spirals / beams across the background」后一次过。
- ☠ 工程 `compress_video.py` 会保留音轨（-c:a aac），要无音轨先 `ffmpeg -an -c:v copy`。
- ☠ 一期提亚马特 KB `FINAL\` 视频是旧版（10s/30fps 混），工程现行 5 支全是 5.056s/24fps——对齐规格以工程 VideoRes 实测为准。
- 验收工具（KB `视频_v1\_过程脚本\`）：`ev.py`(16 帧审查图+首尾差)、`jump.py`(帧间差跳变扫硬切)、`crop4.py`(指定秒裁大看脸手道具)。


## 海妖皮肤待机视频必须方形（2026-11-02 黑五海妖二期）
- 原生道具/皮肤预览的视频播放组件 VideoPlayerData 默认 ScaleAndCrop（填满裁剪）。一期提亚马特待机是方形所以看不出；二期普通版待机做成 4:5 竖图，进窗口上下被裁掉。
- 规则：海妖（Siren）待机视频按一期同规格出**方形**；修法是改素材比例，**别改 VideoPlayerData 全局默认/共享 prefab**（所有皮肤视频共用）。

## GRFal 姿势库（2026-11-03 用户提议纳入皮肤设计）
- GRFal 网页有「姿势库」：288 个全身单人姿势，每个姿势有 5 个视角，提供线稿和深度图，可以「送到生图」。出首帧 / 尾帧 / 互动首帧 / 纪念卡时，先从库里挑姿势给用户定，再把线稿或深度图当姿势参考去生图，不要用文字描述姿势。已写进 `KB\方法论\X3_至尊皮肤全套生产SOP.md` S2 第 7 条。网页位置：grfal.tap4fun.com 左侧栏「人形」图标 →「姿势库」/「自由摆姿势」；API 用 `pose_search`（查）+ `pose_fetch`（取原图，拿 image_id 当参考图）。
- 活动页要某皮肤展示 SBS 但该档没做 entrance SBS（如黑五传说 104403）：先查女仆俱乐部 `Res/Video/HeroClubVideo/RoleF{英雄}_{皮肤}_idle_sbs.mp4`（1620×1080 5s 循环左彩右alpha，全身），按文件名加载、未注册 DK ⇒ 注册 DK 指向原文件即可复用；打包规则须实机验（2026-11-05 星璃老虎机）。
- 用游戏现役立绘 Role_F_*.png 直接合绿幕做 SBS 首帧（外观=定稿零漂移，不用 AI 重画）：先查头发缝里的**不透明白描边残留**（alpha 高、RGB≈白，半透明去边法无效），按「白且与透明区连通的块」识别，只在头发区清（法杖水晶/银镶边会误中）；2026-11-05 星璃传说 104403 清 1812px。
- ☠x3_sbs_keyer_v2 默认 --fit 放大按人物上下边算，不看左右：角色横向持长杖/武器时放大会把道具裁出窗（2026-11-05 星璃传说 x1.214 裁掉法杖）⇒ 看输出 log 的「裁窗 x0」是否 > 人物最左 x，超了就加 --max-zoom 压到 x0 留余量；半透纱披风别开 --fill-holes。
- ☠品红幕 keyer 解混会把淡白/粉光效（法阵/闪光）算成绿色 → x3_sbs_hue_fix.py --from 40,90 --to 22 --sat 0.3 --alpha-max 235 修；☠--dehaze 2 把半透纱披风啃洞，纱多角色只用 1，残留灰雾只在法阵区按「α<0.6&V<120&S<60」清（2026-11-06 星璃传说展示片）。☠seedance 写 three-quarter/half-turn 会被放大成整圈转背面，不要背面就一个转身词都别写。

## 互动/QTE 续拍两条坑（11-10 星璃层3）
- ☠续拍现役互动层的首帧一律用 ffmpeg 抽**现役视频第0帧**，别用设计稿目录的首帧 PNG：R9_互动 下同名有二次元版和「_写实」版，现役片是写实那路，用错⇒用户一眼「好二次元」。
- ☠说话片（lipsync/talking）的表情跟着**配音情绪**走：要冷艳就先出冷声配音（低、平、慢、不带笑），只在视频 prompt 里写「不笑不眨眼」压不住。
- 说话片嘴部验收=原尺寸每0.1秒嘴部拼图（穿帮集中在大张嘴露牙/O形/静音段动嘴）；修法优先「冷声配音+小口型prompt」重出原生 OmniHuman，**latentsync 只重做嘴部更差**（嘴区发软、唇线虚、改25fps截长度），11-10 星璃 t01 实测弃用。video_avatar 无模型/分辨率/面部增强参数，固定720×1280。
- 🔒QTE 互动通用规则（用户 11-10）：「不操作停在那就行了，不用做分支，台词也不用做2套」⇒ 不做未操作分支，超时=留在等待段循环；结尾台词只一套。适用星璃/阿米娜/艾琳娜及以后所有 QTE 层。
- 🔒X3 活动主界面排行榜入口（用户 11-10 钓鱼 v2.5 意见）：照 X3 现役活动的排行榜入口格式抄，奖励只展示第 1 名一格，别自创木牌样式。
- QTE 接段/循环机检工具=`KB\方法论\tools\x3_qte_seam_check.py`（seam/anchor/loop/jumps；MAD<4过、4–8复看、>8不过）。kling 首尾帧只适合收口小动作；手进画/接触/换位一律 seadance 只锁首帧+短 kling 收锚点（64 阿米娜两轮硬切实测）。
- 互动预览小窗（用户11-10）：视频必须缩进边框内沿、边框压上层，不许露出框外。
- 俱乐部互动层对齐(UIHeroClub Root/Cg)：FirstFrame/VideoRoot/FrameOverlay 三层同尺寸铺满+RectMask2D，视频 ScaleAndCrop；不漏边**全靠边框图贴满画布四边**（夜玫瑰 bbox 全幅）。☠11-10 实测艾琳娜104703/星璃104404 边框上下各空~45px ⇒ 线上会露视频，当时 verify 报「贴边不通过」被误判放过；交付前必跑 alpha bbox=全画布、首末行100%不透明。
- seadance 片 `ffmpeg -sseof` 抽不出末帧 ⇒ 用 `-vf select=eq(n\,N-1)` 按帧号抽（64 11-10）。seadance 只锁首帧的片动作对但取景常偏（人物更居中/更小），需再补短 kling 只收取景到锚点。

## QTE 互动片接段：kling 首尾帧 vs seadance 仅首帧（2026-11-10 阿米娜五语片实测）
- **kling 首尾帧只适合「收口」类微动**（表情/手指细调/取景收拢）；凡是**手从画外进来、接触换位、整身转动**，首尾两帧差距大，kling 会**中途硬切**凑尾帧（实测引手 10/10 硬切，diff 10–14.5 vs 均值 1.4）。
- 大动作走两段：**seadance 仅首帧**（prompt 写死「camera completely LOCKED / she does NOT turn / only the player's hand enters」）走完动作 → **短 kling 首尾帧**把取景收回锚点。
- **取景收拢用 kling 时，5s 版约六成硬切；改 10s +「eases very slowly and evenly over the whole clip」并每语种出 2 条挑**，可稳定得到无切版本。
- 机检统一用 `KB\方法论\tools\x3_qte_seam_check.py`（jumps / seam / anchor / loop；MAD<4 过、4–8 复看、>8 不过）。说话片（OmniHuman）与同锚点接段之间常见 seam 5–7「复看」：姿势/机位一致、仅重绘质感差，肉眼可接受。
- 拼审片别 `-c copy` concat：段界 DTS 会重复（非单调），整条重编码。seadance 产出 `-sseof` 抽不到末帧，用 count_frames + `select=eq(n\,N-1)`。
- 入口：`KB\产出-本地化与美术\X3\钓鱼_阿米娜钓鱼大师_20261106\落地进游戏_20261110\五语新造型\build_qte_delivery.py`（check / review / build / timeline）。
- 🔒互动边框不贴边的正解（11-10 定）：边框保持原图，代码按离线表内缩视频（`x3_heroclub_frame_edge_check.py --table` 生成 GetInteractVideoInset(skinId) 字典，贴边=0）；**别给边框补实心边带**（花饰外会多出色块，预览里一眼看出）。11-13 过渡期 df/df11 是填色版，随播放器 MR 回退原图+上代码。
- 配音情绪决定说话片表情：任何角色都先写「平静/沉稳/声音不带笑」的 TTS style，再按人设加温度；warm/tender 会出闭眼甜笑露齿（星璃、艾琳娜两次实测）。
- 🔒互动审片用户标准（11-10 阿米娜L2）：①必须带 BGM（GRFal 出，可循环，台词处自动压低，-20 LUFS）；②配音不能机械——逐句写语气/语调/停顿/气声/句尾笑叹，Gemini TTS 不够就换 GRFal 里表现力更强的 TTS 对比；「冷」≠「机械」。先做中文三句+BGM 给用户点头再铺五语。
- 参考原片入库：恋与深空心迹 32P 原片已放 `KB\产出-本地化与美术\X3\钓鱼_阿米娜钓鱼大师_20261106\脚本参考_恋与深空_20261109\原片_BV1LvU7BAECF\`（用户「这个一定要留」）。
- 🔒给用户审声音只交「调好整体混音的完整审片」（台词版本二选一），BGM/反应声/环境声由执行窗口自选自调，**不单独给用户听 BGM 或零散素材**（用户 11-10：「不要单独瓜葛BGM，没意义」）。
- 换成有表情的配音重出说话片后，说话片「末帧→下一段首帧」接缝常 FAIL（MAD 17–23，表情收尾不同）；每句后补一段短 kling 表情收口回到下一段首帧，再裁掉停住部分（64 11-10）。
- 🔒11-10 用户审星璃声音：「BGM和语气词…挺对味，有感觉了」⇒ BGM-A(竖琴+钢片琴夜曲)+QTE反应声(嗯…/呼气/带笑嗯)方向成立；但 Gemini Gacrux「这语气像阿姨」⇒ **音色先看年龄感：要二十出头年轻女声**（成熟人设也一样），Gemini Gacrux 弃用，ElevenLabs 年轻女声优先。
- 🔒配音模型定豆包（用户 11-10：「就豆包对对对」「不要考虑其他的，豆包没毛病」）：GRFal `audio_scene`（ByteDance Seed-Audio 1.0），用「看脸选声」（按角色首帧推断音色）为默认，prompt 必写「只要干声」（否则自带配乐/环境音）；不再做 Gemini/ElevenLabs 多音色对比。五语铺量时再评估豆包外语能力（elevenlabs dubbing 备选）。
- ☠豆包 Seed-Audio 每次调用都重新造声⇒逐句生成会变成不同的人；第一句定音色后，后续台词+反应声一律用「克隆模式」以基准句为参考（3c 11-10）。人声（台词+反应声）全用豆包同一音色；BGM 用 Lyria（星璃 BGM-A 已认可），环境音效另出。
- 豆包 Seed-Audio 出不了 BGM（纯器乐描述也被内容闸拦）和底噪（几乎静音 -51.8dB）；单个动作音效可用。⇒ 定案：人声全豆包，BGM=Lyria，底噪/其他音效=ElevenLabs（11-10 3c 实测）。豆包会把省略号演成 2–3s 长停顿⇒说话片空嘴干等，需压到 ≤0.65s。
- ☠用 EDIT 改过的首帧（如改中性表情）会整体偏色/亮度变，用户一眼看出「色调变了，首帧没锁住」（11-11 星璃 t02）。规则：EDIT 首帧先对上一段真实末帧做逐通道颜色匹配再生成；接缝 MAD 落 4–8 时先查色调再判过。
- 🔒11-11 用户：星璃「语音这块OK了」——人声豆包+现混法定稿，BGM 走全豆包。

## QTE 互动片声音（2026-11-10 阿米娜，用户定「全豆包」）
- 用户偏好：**台词/反应声/BGM/环境声统一走 GRFal audio_scene（豆包 Seed-Audio）**；台词用「看脸选声」（--file image_url=<角色脸图>）+ prompt 写「只要干声 / 二十出头年轻 / 不要中年感」，每句出2条按 ASR 挑（问句尾音易丢）。BGM 提示词避开「暧昧」等词（内容审核拦）。ElevenLabs/Gemini 用户判「没感情、机械、像阿姨」不再用。
- 换配音 ⇒ 必须重出对口型说话片（video_avatar 音频驱动），并补「新说话尾帧→下一段首帧」表情收口（kling，5s 不稳就 10s）。
- 混音：对白段别用动态 loudnorm（短段吞尾致音画错位）⇒ ebur128 测量+固定增益，各段 apad+atrim 到画面长；BGM 说话时 duck 到 0.35；整片两遍 loudnorm 到 -20 LUFS / TP -1.5。脚本范本：`KB\产出-本地化与美术\X3\钓鱼_阿米娜钓鱼大师_20261106\落地进游戏_20261110\五语新造型\mix_listen_zh.py`。
- ☠混对白音轨别用动态 loudnorm 逐段处理：会吞尾巴，整条音轨比画面短（64 11-11 短 9s 台词错位）；改为先测量再固定增益，逐段补齐到画面时长，交前核「音画等长」。
- 🔒拼审片收口两条必查（用户 11-11 手机上一眼看出）：①说话片首帧不能用锚点 png（生图色调比视频帧亮暖，且对口型模型只动脸、身体僵住=看着像定格图），一律用前一段视频真实末帧，锚点只用于链路第一段；说话片 prompt 加呼吸/肩头微动（阿米娜 L02 14.3–18.1s 根因，64 11-11）；②每个接缝前后两段做色调对齐（`KB\方法论\tools\x3_seg_colormatch.py` 以前段真实末帧逐通道校色）。交审前出「每个接缝前后两帧并排图」自检。
- 🔒11-11 用户：「说话的时候BGM可以保留」+「可以压低一点点」⇒ 说话时 BGM 只轻压约 3dB（淡入淡出 0.3s），原 12dB 太多；播放器 bgm duck 默认≈3dB。
- 🔒11-11 用户对阿米娜第 2 层：「配音很棒读，剧情没性张力；应该转身做亲昵动作，或拿走他的鱼竿过来调情再一起钓鱼」「视角不用卡那么死」⇒ 互动剧本要主动挑逗、距离逐步拉近（尺度守住全程穿着）；镜头可切（过肩/侧面/特写/推镜），切镜处不强求接缝 MAD<4，同镜内连贯统一色调；配音逐句写表演指导、每句 2~3 条挑最有戏的。
- 🔒互动剧本主角永远是英雄本人（用户 11-11「剧本应该是阿米娜为主角」）：开场是她在做她的事、她主导节奏和调情、镜头以她为中心；玩家只出手/局部、在 QTE 回应她，别写成「玩家在做事、她来插一脚」。
- 审片里 QTE 等待循环只播 1 遍并叠 QTE 提示示意（用户 11-11 看星璃：等待循环播两遍=「有东西重复了」）；实际游戏才无限循环。
- ☠「嘴型在重复」（用户 11-11 星璃）：等待循环里嘴必须闭着（不说话时嘴动+循环=重复感）；☠停顿要在**音频里先压短（≤0.3s、尾留0.4s）再生成说话片**，不能出片后剪视频——静音里对口型模型空嘴开合，剪口两侧嘴型叠成重影=「口型开合两遍」（星璃 t01/t02 剪口嘴部差 13–18 修不好）；对口型模型停顿处会反复开合，交前出嘴部 0.1s 拼图专查重复口型。
- 🔒最高层 QTE 互动必须有真亲密剧情（用户 11-11 阿米娜 R5「没有亲密剧情。。」）：亲密度对标星璃/艾琳娜层3——每个 QTE 升一级（贴近→跨坐/抚脸→褪外衣到泳装/内衣→接吻→相依），尺度=全程穿内衣/泳装不露点；职业道具（钓竿）只当开场引子。
- ✅11-11 用户：星璃前半段 v4「星厘那个对了」——定为 QTE 互动成片模板：豆包人声+全豆包BGM（说话轻压~3dB）、音频先压停顿再生成说话片、等待只播一遍+QTE提示、不说话段嘴闭合、亮度锁定+对上一段末帧校色；交片前跑 luma_jumps + 嘴部 0.1s 拼图 + 重复段扫描。成片：桌面 星璃声音审听_手机\豆包整片\1推荐_全豆包.mp4（KB 案子目录同步）。
- 内容闸提示词避坑：写「胸前扣/corset」会被拦，改「高领口金星扣（下巴下方）」可过（星璃 w02，3c 11-11）；动作描述写服装结果态不写脱的过程。
- 内容闸规律（星璃后半段 11-11）：内衣画面 + 亲密手势的**图片 EDIT** 会被拦（w03 指唇锚点）；改用 kling 只锁首帧生成动作视频、取其真实末帧当下一段锚点可过（a02 长裙滑落一次过）。表情跟首帧走：上一段末帧带笑→下一段说话片会咧嘴，先插短「笑→冷脸」表情过渡段再接。
- 长链路串行生成每段都要抽帧专看「定稿服装细节」（帽徽、配饰、打结）：64 阿米娜 R6 从 A4 正面转身起帽子凭空长出金徽，连带 3 段要返工；prompt 里把用户点名的细节写死（plain red tricorne, no emblem）。
- ☠长链路生成的通用 prompt 约束里**禁写「3D game illustration」**之类风格词：64 阿米娜 R6 的 mk_step.py 写了「same 3D game illustration style」+「sunset boat scene」，从近景 A3 起逐段皮克斯化、帽子变褐、码头变船舱，10 段返工。通用约束一律写 STYLE LOCK（semi-realistic painted illustration, NOT 3D/Pixar/cartoon/anime）+ 场景/服装用定稿原词；每段末帧对 K1 并排比画风。
- 🔒11-11 用户看星璃 60s 完整版：「整体思路OK」但「视频越做背景越亮」+「人的动作有不自觉的抖动」⇒ 交片前加两查：①背景区域（避开人物）对 t01 做全局基准对齐（暗部/对比度/饱和度/光晕，禁逐段接力）；②人物微抖用 vidstab/deshake 或光流平滑，不行重出加「steady, no jitter」。

## 11-11 用户审星璃v4：QTE后立刻给回报动作
- 原话：「QTE完了之后，人物直接就应该做玩家期待的动作，比如轻点唇边，就应该直接抱过来拥吻，也不是不能说话，但是节奏要快一点」。
- 规则：每个 QTE → 立刻接回报动作（不铺垫），台词短、跟着动作走；写脚本时逐个 QTE 标「触发→回报动作→台词→秒数」。
- 全局锁亮用户觉得不用做（亮度回到锁亮前）；平滑去抖保留。
- 同日补充：「缺了第一视角那双手的互动」——只在需要玩家参与的回报段加第一人称手入画(如拥吻时搂住/被牵手拉近)，用户口径「不是说全部都加」「适度加，但是不能没有」=关键回报段必出手、不必每段，脚本标「是否出手+怎么出」；先出1镜小样验手指/穿模/画风。
- 11-11 用户连续两条反馈「拼接之后的色调变化太明显」(星璃v0.5、阿米娜v3)：去掉全局压亮后各段冷暖/肤色跳变暴露。规则=以用户认可段为参考做段间色彩对齐(白平衡/色相/饱和/对比)，亮度只对齐不压暗；交付必附接缝前后帧对比表+量化色差。leader 抽帧验收要看接缝两侧，不能只看单帧"好看"（阿米娜v3 我误报"色调统一"）。
- 11-11 用户判根因「问题出在锁尾帧的风格问题」：kling 首尾帧双锁(尾帧=下一段首帧)会把画风/脸往两张图之间强插值带偏(阿米娜v3.1开场)。规则=只锁首帧、不预设尾帧；多段时下一段首帧取上一段实际末帧。路线改「一条成片」(Seedance 2.5 严格首帧单次15s，艾琳娜实验 ΔE2.2 无接缝)，口型：用户 11-11 晚改定「多语种每种语言整条直接生成」(否决后期对口型)；QTE=末尾最静1.5s往返循环+提示；星璃拼接路线累计108次生成 vs 一条成片约10~15次/角色。

## 11-16 黑五补出展示 SBS（爱莉希雅104004 / 哈妮黑金103603，KB `黑五皮肤展示SBS补出_20261116\_FINAL_可落库\_目录说明.md`）
- ★染色皮（同英雄换配色）展示片＝原版 SBS 反预乘合 #00B140 当「参考视频」+ 染色立绘绿幕图当「元素参考」，seadance25 generate_video 一次出：动作逐帧跟原版、只换色（用户 11-16「染色略调动作就行」）。video_modify seadance25 同样能换，但输出只有 720×1280。脚本 `D:\KB_录屏过程稿\...\黑五皮肤展示SBS补出_20261116\_scripts\orig_to_green.py`。
- ☠seadance25 首尾帧锁同图（fflf）这次又出现末段「硬吸回」（第 205 帧帧间差 22 / 中位 0.9）；只锁首帧+prompt 写「Near the end she settles back」首尾差 1.2 且无跳变 ⇒ 展示片默认仅首帧。验收必扫帧间差最大值。
- ☠x3_sbs_matte_residue_check 对铂金发角色报「大白块」是发丝高光误报，要放大深底亲看再判。

## 11-16 多语嘴型：video_avatar 局部对嘴型被否（星璃/艾琳娜四语）
- ☠GRFal `video_avatar` 吃 video_path+audio_path 能保身体动作只改嘴，但：按时间重采样到 25fps、帧数向下取整到 16 倍数（段长取 1.92/2.56s 才不被截）、嘴区明显比厚涂原片糊 ⇒ 用户「很明显有穿帮」。贴回工具 `KB\方法论\tools\x3_lipsync_patch.py` 能保帧数/停点，但救不了画质；**厚涂高清成片别再走局部对嘴型**。
- ☠贴回只能在台词时间窗内：段首无声处模型也改嘴（星璃 QTE① 定格帧被改成张嘴露齿）。
- 用户定：多语嘴型改走 Seedance 重出（试 seadance25 视频编辑 参考视频+参考音频）。进度/结论见 `KB\产出-本地化与美术\X3\11月至尊层3QTE_20261110\多语嘴型_20261116\README.md`。
- 豆包外语天然偏慢：短台词槽（≤1s）要先缩台词到「原速能念完」，变速>1.25 用户听得出快。
- Seedance 2.5 视频编辑（参考视频+参考音频）改嘴：画质=原片、动作保住（输出偏短，按帧数比 setpts 拉回即逐帧对齐）；☠但口型跟它自己念的节奏，参考音频只当音色/台词，不驱动时间（11-16 星璃俄语试验）。
- ☠Seedance 视频编辑改嘴不听开口时刻：4s 段内总在 1.5–2.9s 开口、语速偏慢；要控时就把段放在「必须说完时刻前 4s」，并让播放器支持各语种台词时间不同（11-16 四语嘴型）。偶发「无法读取参考视频时长」重提即可。
- ☠逐帧比两段 720×1280 视频别一次读全帧成 int16 数组（96 帧≈530MB/条，两条≈1GB，11-16 体检脚本被系统以内存不足杀）→ 两个 VideoCapture 同步 read + cv2.absdiff 流式算（`seedance_select.py` 已改）。
- ☠Seedance 视频编辑(4s/96帧参考)只回 89 帧：`setpts`+`fps` 拉回 96 = 复制 7 帧，每 ~0.55s 顿一下（穿帮）；整段 minterpolate 不顿但全是合成帧、脸更糊。正解=`多语嘴型_20261116\seedance_retime.py --ref 原段 --sharpen 0.5`：画面内容 DP 对齐找 Seedance 真丢帧的位置，只在那插运动补偿中点帧（均匀插会错位 1 帧再追上=一顿）；Seedance 脸部本来就比原片软（Laplacian≈150 vs 270），unsharp 0.5 补回。
- 接回原片用 `KB\方法论\tools\x3_lipsync_patch.py --full`（窗内整帧换+3帧渐变，Seedance 非脸区差≈3~4 不需要遮罩）；窗口必须在下一个 QTE 停点 floor(stop*24) 那帧开始前关上，否则定格帧是 take 混合帧。
- Seedance 自念人声：ASR 词起点常晚 20~100ms（切掉首辅音）→ 按能量往回找真起点（阈值=峰值-28dB，-38 会走进它 ~-40dB 的底噪）；增益 +11~18dB 到 -16 LUFS 底噪仍≈-40dBFS 可用。
