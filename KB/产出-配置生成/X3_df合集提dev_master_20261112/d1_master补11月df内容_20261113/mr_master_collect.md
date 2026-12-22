## master 合集（11-13）：并入 !5519 / !5521 / !5523

用户原话：「整合成一个MR可以不」。三条待合的 master MR 并成本单，原三单已关闭并留言指向本单。owner：linkang-d1。

### 生效方式（三项合起来）
- **只发客户端 DLC**：音频 / 图标 / 视频的资源 AB，加上 x3.config.ab（HeroSkin 一格），以及一个 CS 热更文件（UICardBookHandbook.cs）。
- **服务端不动**：不用热更，不用部署。
- **不涉及协议 / MESSAGE_VERSION**：老包不受影响。不需要出整包。DLC 出完后玩家第二次启动生效。

| # | 内容 | 文件 | 来源 |
|---|---|---|---|
| 1 | 艾琳娜 104703 俱乐部互动四语配音（en/de/fr/ru） | `Res/Audio/HeroClubQte/104703/voice/{en,de,fr,ru}/`，含 .meta，共 20 个 | 原 !5519，df 4d340880ed7 |
| 2 | 俱乐部 QTE 进包校验白名单（json / ogg / voice ogg） | `ProjectSettings/TFW Settings/Editor/BuildConfigValidatorSettings.asset` +3 | 原 !5519，df 78545df95ff |
| 3 | 集卡册鉴赏证预览按配置汇总黑金奖励（原写死四项） | `Scripts/UI/CardBook/UICardBookHandbook.cs` +85/-7 | 原 !5519，df 5055c3435b9 |
| 4 | 黑五至尊高级皮肤徽章放大：艾琳娜 ×1.3 / 星璃 ×1.2 | `Res/UI/Spirits/HeroSupremeSet/img_hero_supremeset_icon_skin_{elina,celeste}.png`（guid/.meta/DK 不动） | 原 !5521（linkang-07） |
| 5 | 传说艾琳娜入场视频换成真动态片 | `Res/Video/VideoRes/HeroSkin/elina_skin02_entrance_sbs.mp4`（同路径同 DK，.meta 不动） | 原 !5523（e9），029f29ca7a5 |
| 6 | 皮肤界面也播入场视频 | `gdconfig/tsv/Hero__HeroSkin.tsv` 104702 第 20 列 DK_Video：空 → DK_video_elina_skin02_entrance_sbs | 原 !5523，在本分支断言旧值为空后重新改（不 cherry-pick） |

### 说明
- #3 只搬 5055c3435b9 对这个文件的改动（git apply 到 master 版本），保留 master 上 e630dc9b7ce 的礼包曝光埋点，没有整文件同步。
- #4 原因：用户说「ICON 太小了」，同一张 10-28 原图收紧裁切，画风不变。对比图在 `KB\产出-本地化与美术\X3\黑五第1包去南瓜_拼图_20261027\至尊半身徽章\放大_艾琳娜_20261113\`。
- #5 原因：线上反馈「传说艾琳娜视频卡住 / 没动作」，10-28 入库的是立绘呼吸缩放占位。新片 8s，1216x1080 SBS，30fps，用户 11-13 选定 B 版。白底残留 0 帧、碰边 0 帧。
- #6 的先例：夜玫瑰 104202 / 凌霜 104302 的 DK_Video 都填了各自的 skin02 entrance_sbs。DK 已在 master 的 Path_Video.asset 注册。
- LFS 实体与原分支一致：两张 png 分别为 106744 / 101981 字节，mp4 为 2432091 字节，oid 03b71388…。
- 不带：钓鱼、星璃 104404 俱乐部互动、其它 tsv。

#### #5/#6 覆盖的界面（同一个文件）
| 界面 | 读哪里 |
|---|---|
| 黑五福箱 101047「传说」页签背景 | ActvCrafting 1521.DK_LegendVideo（已有） |
| 英雄信息/皮肤页、皮肤预览（UIHeroSkinPreview）、进阶页签、获得英雄展示（UIGetHeroShow）、换英雄/玩家信息/排行等所有走 UIHelper.ShowHeroSpine 的界面 | HeroSkin 104702.DK_Video（本单新填，原为空 = 只显示静态立绘） |
| 商店视频英雄（UIActvShop.VideoHero 传说档）、酒杯揭晓（UIWineCupReveal） | HeroSkin 104702.DK_Video |

### 验证
- 客户端离线全量编译（7605 源 / 343 引用）：exit 0，0 错误，305 警告；日志 `D:\X3Compile\d1_master_collect\client_compile.log`。
- 本地 ExportTable（本 worktree，X3_CLIENT_ROOT=worktree/client）：exit 0，InputPath 指向本 worktree；`protoc 编译成功` / `generate localization bytes success.` / `MD5 values generated` 三签名齐，0 Exception/Traceback。
- `git diff --stat origin/master`：26 个文件（22 + 2 + 1 + 1），逐一核对过；HeroSkin.tsv 改后与 e9 分支 blob 一致，只改了 1 行。
- 未实机。
