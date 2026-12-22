# 阿米娜钓鱼大师皮肤 · 引用资源清单（给程序，2026-11-17）

- 成品：`阿米娜皮肤_引用资源清单.html`（单文件自包含，缩略图/视频首帧 base64，已在隔离目录渲染验证）
- 基线：origin/dev_festival 0cce110b951（含 !5751 腿形四段）
- 追链方法：配置行（HeroSkin 102004 / Item 5302004·1249·180112 / MemorialCard 101 / Dialogue 1010101~108·1010201~208 / ActvPuzzle 1846 / HeroClubInteract 66·20）→ DK → Display_*.asset guid → .meta → 文件；代码命名加载（俱乐部 idle/greet/reject/mask/QTE）与钓鱼场景常量另 grep
- 复跑：`_脚本\` 依次 collect → resolve → fetch（LFS smudge 到 D:\AminaRes\files）→ specs（ffprobe/PIL + 缩略图）→ build_html
- 本次发现：①HeroSkin col26/col28 两个俱乐部 DK 死链（白名单有、Display 未注册、无文件）②俱乐部 greet/reject/mask 无专属件⇒回退原皮 ③耳语 QTE 在 df 未落库 ④钓鱼场景人物是代码常量，ActvFishingGameRod.Skin* 四列 df 全空 ⑤EnterReel 视频流 6.06Mbps 贴门禁（6000+5%）

## v2（11-17 用户反馈）
- 「纪念卡可以不改」⇒ 删掉纪念卡 101 整组（face1/face2/回忆 CG/拼图）、纪念卡道具 180112 图标，以及顶部清单里的 MemorialCard / Dialogue / ActvPuzzle 1846 条目。
- 「第二层的互动应该也是出完的吧」⇒ 扩查（全部远端分支 git log --remotes、KB 本目录、D:\KB_录屏过程稿、E:\X3Fishing*、case board），俱乐部各件分三态：
  - 做完并已合入：共饮视频+首帧（df/dev/master）、idle_sbs（!5698 / 1db031563df）
  - 做完但没合：第 2 层耳语 QTE —— 中文浪漫版完整审片 v1.1（桌面 一条成片_20261113\）、分段源片 + L1 四语（第2层R6制作\一条成片\）、L2r/L3/L4r + 配音 + 草稿时间轴（D:\KB_录屏过程稿\阿米娜第2层_20261113omance_codex\）；待用户定稿，任何远端分支都没有；草稿 json 视频名写成 5302004_interact_intimate，落库要改 RoleF1020_102004_interact_whisper_qte
  - 确实没做：耳语未解锁首帧、互动界面背景、greet/reject、触摸遮罩

## v3（11-17 用户：「要合的，先不合分支就放网页」）
- 新组「第 2 层耳语（浪漫版，待合入）」：审片 v1.1、干净成片、L1/L2r/L3/L4r 分段、L1 四语、5 句中文配音、BGM/环境声/反应声、时间轴草稿、耳语未解锁首帧；每件写源位置 / 规格 / 合入目标路径（按 HeroClubQteLoader 命名）/ 合入前要处理。
- 内嵌：9 段 360p 低码率视频（data URI，<video>）+ 8 段音频（<audio>）+ 关键帧；整页 13.7MB（≤20MB）。17 个媒体在 Edge 无头逐个 loadedmetadata 通过。
- 顶部清单加第 4 栏「第 2 层待合入」。
- 关键结论：clean_4parts.mp4 烤进了 3×3s 预览等待（69.167s，json=60.167s）且带音轨，不能直接入库；源分段码率 6.2–8.7Mbps 超门禁；四语只有 L1；草稿 json 视频名/文本键要从 5302004/intimate 改成 102004/whisper。
- 复跑：`_脚本\l2_media.py`（出预览到 D:\AminaRes\l2）→ `build_html.py`。
