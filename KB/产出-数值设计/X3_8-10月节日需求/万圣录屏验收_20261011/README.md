# 万圣节 · 本地服录屏验收（2026-10-11）

- 环境：Unity Editor Play 1080×1920 + 本地服 sid 3080（Map 3081 / Center 65），被测号 30978；本地分支 `local/regatta-hw-20261010`（10-10 17:58 合过 df，**不含** 10-10 晚 MR !3377 和缺图落库）
- 录屏：`review_r4/review.mp4`（21 帧，左实机 / 右标注）· 原图 `frames_r4/`
- 取证工具：`KB\方法论\tools\x3_actv_shot.py`（逐活动打开 + 选中校验 + `--dk` 白名单探测）、`x3_review_video.py`
- 废弃轮次：`frames_raw/`（第 1 轮，串页 + 掉线蓝屏）· `frames_r2/`（校验写错全 UNVERIFIED）· `frames_r3/`（**白名单缓存未刷新**，珊瑚/蛋糕/蓝海图全是假象）

## ☠ 先排除的假象（不是 BUG）
本地导表 14:32 更新了 `tableResInfo.txt`，但正在跑的 Play 不重读 ⇒ 84 个万圣 DK 运行时解析成空 ⇒ 控件沿用上一张图：
签到显示**周年生日蛋糕**、表情/皮肤图标显示**珊瑚**、大富翁显示**蓝色海图**。退出 Play 再进后全部正常（frames_r4 已是正常态）。

## 真 BUG（df 上同样存在）

| # | 级 | 活动 | 现象 | 根因 | 改法 |
|---|---|---|---|---|---|
| B1 | P0 | 万圣挚礼 100660 | 顶部是**海怪+海盗船**（新手累充原图） | `UIActvCumRecharge` 预制体 `Root/mask` 写死 `img_Activity_bg_32`；配置的 ActvImg 挂在 `Root/BG`，但 BG 父节点宽 0 ⇒ **永远看不见**（101108 自己的 bg_12 也从没显示过） | 代码：走 UIOverride 时把 ActvImg 贴到 `Root/mask`；美术：出万圣版 540×960 整屏底图（上插画下羊皮纸渐隐，同 bg_32 构图） |
| B2 | P1 | 签到 W1 101410 | 文案「连续签到7天赢取万圣专属表情」，第 7 天格只显示钥匙×3 | 签到格只显示预览列表 `endowItems[0]`；奖励组 62906 = 钥匙×3 + 南瓜灯表情 | **只改配置**：Reward 16107227（62906 首行）`PreviewItem=15485`，第 7 天显示表情，钥匙照发、点开浮窗看全部 |
| B3 | P1 | 限时抢购 101045/101046 | 浅蓝木纹货架 + 棕榈叶（夏日件） | 预制体写死 `Content/Bg1=FlashSale_Bg_Cupboard`，代码不读 ActvImg | 代码：Bg1 读配置（ActvImg 或新增 DK 字段）；美术：万圣货架 |
| B4 | P2 | 扭蛋机 101043 | 蓝/金通用机台 + 木纹底；描述末尾「！」单独一行 | 机台图写死在预制体（马戏移植件）；描述文本宽度 | 美术+代码（同 B3 思路）；文案去掉句末「！」或调宽 |
| B5 | P2 | 万圣福箱 101041 | 「传说/至尊」切换条压住第二行（本服排名）标题 | 预制体布局（克隆周年池1，大概率周年同样） | 预制体：切换条下移或排名区上移 |
| B6 | P2 | 巡游拼图 1837-1840 | 未点亮格是周年皇冠图案 | 配置 `ActvPuzzle.DK_bg1=anniv_voyage_puzzle_tile` | 出万圣格子图 160×160 + 改配置 |
| B7 | 待定 | 每日礼包段2 103013 | 与段1完全相同，仍卖万圣夜钥匙 | 占位 | 待定内容 |

## df 已修、本地未同步（不算 BUG）
福箱/福箱通行证/珍宝集市/万圣累充标题为空（i18n，MR !3377）· 预购挂在酒馆活动组（!3377 已挂 149）· 拼图大图仍周年海盗（缺图已落库 1f66cf1295d）· 许愿池/抢购/扭蛋入口图标（同上）

## 未覆盖
大富翁 P2-P4（与 P1 BaseActvID 互斥，本地开不出）· 皮肤阶梯礼包 106109/106110（入口在商城，活动中心打不开）· 交互流程（只看了静态表现）

## 修复（2026-10-11 R5）
- 复验录屏：`review_r5/review.mp4`（修前/修后对照 + 新图预览）· 原图 `frames_r5/`
- **client 直推 df `1f02d3be555`**：
  - `UIActvCumRecharge.ApplyOverrideBackground`：走 UIOverride 且配了 ActvImg ⇒ 贴到 `Root/mask`（整屏），101108 保持原海怪图
  - `UIActvFlashSale.ApplyFestivalBackground`：ActvImg 贴到 prefab 自带的整屏 `Content/BG/Bg`，并把 `Content/BG` 挪到 `Top` 之前（首版盖住了标题区，R5 实测抓到已修）；节点引用缓存（挪走后路径失效）
  - 新图 3 张 + DK：`halloween_cumrecharge_bg` / `halloween_flashsale_bg`（540×960，ActivityImg_Download）· `hw_voyage_puzzle_tile`（160×160，ActvVoyage）；源 `KB\产出-本地化与美术\X3\万圣录屏修复_20261011\`
- **配置 MR !3382 已合 df `8081f5398c8`**：Reward 16107227 `PreviewItem=15485`（B2）· 100660 ActvImg→cumrecharge_bg · 101045/46 ActvImg→flashsale_bg · ActvPuzzle 1837-1840 DK_bg1→hw tile（B6）
- 本地验证：代码补丁打进主工程实测通过；**主仓 `UIActvCumRecharge.cs` / `UIActvFlashSale.cs` 留着与 df 相同的未提交改动**，合 df 前先 `git checkout --` 这两个文件
- **未修**：B4 扭蛋机机台/描述「！」换行 · B5 福箱切换条遮挡 · B7 每日礼包段2 内容（待定）
- jolt build #624 SUCCESS（client_master/gdconfig 新仓），bytes+白名单回推 df 78fd2dfe73a，远端 tableResInfo 含 3 个新 DK。

## 合 df 后全量复验（2026-10-12 R6）
- 本地主仓：WIP 备份 `local/regatta-wip-20261011`(6d78e467d2e) → 新合并分支 `local/regatta-hw-20261011`(0b38bd2b425，含 df 78fd2dfe73a)，远航赛在途改动恢复为未提交；三方审计 BAD 0；本地导表 + 4 份 ProtoGen 喂齐 + Game reload 21 表
- 录屏：`review_r6/review.mp4`（20 帧全部选中校验通过）· 原图 `frames_r6/`
- 结果：B1/B2/B3/B6 修复全部生效；标题 i18n、预购挂组、拼图大图、入口图标（df 已修项）全部生效
- R6 新发现并已修：签到 W1 第7天格显示表情但名字仍是「万圣夜钥匙」⇒ ActvLogin 496 Name + Text key 挪行，**MR !3383 已合 df 5a0d0719d97**
- 剩余 P2：B4 扭蛋机机台配色 · B5 福箱切换条遮挡 · 限时抢购中间共用蓝木货架 · B7 每日礼包段2 内容待定
- jolt #625 SUCCESS，bytes 回推 df 61c93cb65f6（含签到第7天名字修复）

## 福箱全量对齐周年 + 许愿池（2026-10-12 R7）
做法：本地服临时开周年福箱池1(101031) 与万圣并排截图，福箱主界面 + 规则/概率/礼包/套装预览/惊喜奖励 6 个子界面逐个对照（工具 `x3_ui_click.py` 点子入口）。录屏原图 `frames_box/`（修前对照）· `frames_box_sub*/` · `frames_r7/`（修后）
| 问题 | 根因 | 修法 |
|---|---|---|
| 「传说/至尊」切换条压住本服排名 | FeatureEntries 按周年（无本服榜）摆位，万圣配了 ServerRank 2030 | 代码：有本服榜时整列下移一行榜间距（按两行榜节点 y 差算） |
| 箱子比周年大一圈 | 万圣箱图内容高 80% / 底边留白不同 | 箱图按周年留白重排（内容高 526、底边 y=677），原图备份 `万圣录屏修复_20261011\box_resize\` |
| 规则弹窗空白 | TXT_RuleTips_Content_16066 缺 key（原 cn 写的是阿迪娜「月蚀猎魔」故意没翻） | 标题改「血月假面」+ 16 语 |
| 礼包标题「万圣福箱连锁」、免费包叫「万圣夜钥匙礼包」 | 我 10-10 补 i18n 时按 Pack.Name 直译；周年这两处 Text 被人工改成「活动豪礼」「免费礼包」 | 源与 Text 都对齐周年 |
| 套装预览来源写「周年抽奖」 | UIHeroSupremeSetPop 预制体写死 TXT_HeroSupremeSet_SrcGacha | 改通用「福箱抽奖」16 语 |
| 顶栏钥匙没有「+」 | Item 1234 ObtainID 空（周年 1226 有快买+跳累充） | 新 ItemObtain 100588/100589 |
| 许愿池背景是去年魔女人物图、喷泉是通用青蓝石喷泉 | ActvImg=halloween_bg_8；DK_PoolImg=fountain_bg_7 | AI 出万圣夜水池背景 + 万圣三层塔喷泉（造型照周年） |
- client 直推 df `34807364f9a`；配置 **MR !3384 已合 df `5e4e1ae6745`**
- ☠ 教训：补 i18n 时「同文案并 key」要先看**同位周年件的 Text cn**（人工改过的显示名），不能只看 Pack.Name 源文直译
- jolt #626 SUCCESS，bytes+白名单回推 df 076410fbf63

## R8 · 皮肤功能流程录屏（2026-10-12）
- 产物：`review_r8/review.mp4`（130s），帧在 `frames_r8/`，脚本 `flow_r8.py`（阶段：actv / nightrose / adina / hani / luna / getshow / club_nr / replay_nr）。
- 覆盖：福箱打开默认视频、弹弹乐；夜玫瑰/阿迪娜 获得传说 → 至尊获取 CG → 确认界面 → 皮肤界面 → 俱乐部三层互动；哈妮/露娜 获得 → 皮肤界面 → 三层互动。
- 本地测试号 30978 已 GM 发 4 款皮肤，并用 `GMHeroClubSetInteractLayerUnlock <hero> 0 1` 解锁 2/3 层（2/3 层正式解锁 = 消耗互动信物，锁态不是 BUG）。
- jolt #643（!3413 至尊徽章）SUCCESS。
- 世界排名第一格图标异常 = 本地 tableResInfo 旧（df 已含 nightrose/adina 徽章 DK），同步后正常，非线上问题。
- 夜玫瑰宣传 CG：原 `nightrose_skin03_promo.mp4` 与阿迪娜宣传片同 blob（复用双人片，阿迪娜主场）。主题 B v1 已出：`KB/产出-本地化与美术/X3/万圣至尊首帧候选_20260909/CG双人对峙/_成片_主题B_夜玫瑰主场_v1/`，待用户看片定是否落库。
- 待看：夜玫瑰耳语视频有一帧嘴唇特写偏黑/橙（标 [待优化]）。
- 坑：x3_gm 每条等回包 6s，获取 CG 在等待中就播完 ⇒ GM 改后台线程 + 立刻连拍（`x3_flow_shot.gm_multi`）；服务端会推「冒险船只」礼包弹窗盖住画面，close_popups 已加 UIPackCommonPop / UIActvSevenLogin。

> 📦 2026-10-13：过程稿（frames_* / rec_* / review_r* / flow_*.py / spec_*.json，共 4.1G）已整体搬到 `D:\KB_录屏过程稿\产出-数值设计\X3_8-10月节日需求\万圣录屏验收_20261011\`，相对路径不变。KB 里只留 `_FINAL_三条验收录屏_20261012\`。
