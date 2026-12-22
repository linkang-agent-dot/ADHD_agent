---
name: reference_x3_rankcard_video_framing
description: X3 排行榜前三卡片皮肤视频裁切（X3NEW-4042）：取景配置表 HeroSkinRankCard、扫描/拟合流水线、HeroSkin 加列会挪服务端 AffixInfos 字段号、TopChartTemplate 静态立绘老 bug
metadata:
  node_type: memory
  type: reference
  originSessionId: dc79dd0d-0ad5-48c1-800d-eee7577a4a4c
  modified: 2026-11-17T03:04:29.026Z
---

- 排行卡（TopChartTemplate + 公会争霸台座卡）显示的是上榜玩家自己设置的形象 `playerHeroDisplay`，跟投放无关。皮肤有 DK_Video 就播视频；VideoRoot 是所有皮肤共用的固定画幅（2052×2052，y=-250），人偏小、偏下或会下蹲的视频，脸会被徽章或名牌挡住。
- 修法（11-17，!5718 df / !5720 master）：只给客户端的新表 `Hero__HeroSkinRankCard`（ID / Scale / OffsetX / OffsetY），由 `UIHelper.ApplyRankCardVideoFraming` 读取。新皮肤上了视频，按 KB `_自动流水\BUG排查\20261117_X3NEW-4042_排行卡视频裁切\` 的 list → det2 → judge → fit → sim 流水线算参数，重扫通过再填表，别手调。
- ☠ **HeroSkin 表尾加列会把导表后处理字段 AffixInfos（服务端皮肤属性）的字段号往后挤**（实测 31→34）。老服务端读新 bytes 会丢属性 ⇒ 只给客户端用的数据另建小表，别往 HeroSkin 加列。别的表加列前，先比一下导出 proto 末尾有没有后处理字段。
- ☠ TopChartTemplate 原来写的 `mGoRoleImg.SetActive(mTFWImageRoleImg.gameObject.activeSelf)` 是空操作（RoleImg 在 prefab 里默认关闭）⇒ 静态立绘分支一直出不来；!5718 已改成按 `image.enabled` 打开。
- 新表的 CfgProtos 文件在 CSShared 下，x3-mr-effect-check 会判「服务端要部署」。实际只给客户端的字段都包在 `#if _CLIENTLOGIC_` 里，服务端按需加载、只重载已加载过的表 ⇒ 服务端可以跟随常规部署（证据写进 MR）。
- GitLab 12.10 只认 `WIP:` 前缀，`Draft:` 要 13.2 才支持。
- 生成表的 C#：worktree 跑 ExportTable，再用假 client 目录跑 TableProtoGen（见 [[workflow_x3_constcfg_add_key_codegen]]）；新表的 .cs.meta / .proto.meta 要自己生成新 GUID。
- 11-17 收尾：取景表最终 21 行（14 款构图问题 + 艾琳娜 104702 + leader 从「脸偏下」里挑的 6 款）。默认取景缓存用 ConditionalWeakTable（AI 审查指出按 InstanceID 存的静态字典会只增不减）。
- ☠ `x3_client_offline_compile.py` 默认 rsp 原放 D:\CodexEvidence（11-17 清盘被删）⇒ 已改默认为 `C:\ADHD_agent\KB\方法论\tools\x3_client_offline_compile.template.rsp`（固定位置，清盘别删）；Unity Library 的 GameMainLogic.rsp 结构不同，直接喂会 AssertionError。

- ☠**至尊皮信息页的大立绘播的是 DK_Video 入场 SBS 视频，不是 PNG**：ApplyHeroRoleDisplay 的取图顺序是 Spine→视频→静态图。用户说「立绘糊」，先比视频码率：现役至尊约 2.4Mbps（1216×1080，Unity 不转码），不用先查贴图导入设置。要调取景（上移/缩放），从原版**只编码一次**，CRF16~18。11-18 艾琳娜 104703 原版 1.40Mbps，上移重编码后降到 1.17Mbps，被说糊了；证据在 KB\产出-本地化与美术\X3\黑五至尊皮_标签配色与入场视频糊_20261118\。
- ☠「至尊」标签字色是全局写死的橙红渐变（UIHelper.SetHeroSkinTierTextStyle），没有按底板区分。新出至尊底板如果是蓝/暗/橙色，要先核对比度（阿迪娜 1.01、艾琳娜 2.40）。
- ☠「至尊」标签框不住字：英雄卡 SkinMark、列表 Mark 的底板都写死 160×64（照传说 title5 定），字框固定居中 (85,32)、上限 28 号；至尊底板 198×72 被压进去，面板偏右或偏矮时就压饰物、溢出（艾琳娜偏左 13px、星璃偏左 11px）。**新出至尊底板要按凌霜、柳柳的规格**：面板居中，198×72 里面板高约 30px 以上。测量图见同目录图 6、7（11-18）。
- 至尊底板 AI 重出配方（11-18 星璃、艾琳娜验收通过）：gpt 编辑第一轮会偏扁 ⇒ 把结果拉成 2.75:1 当布局草图再重画一轮；厚珠饰边框会吃掉面板高度 ⇒ 要求「边框变细」。抠图用绿差法，判据是 160×64 口径下字框四边都在面板内。完整步骤见 KB\产出-本地化与美术\X3\黑五至尊皮_标签配色与入场视频糊_20261118\_目录说明.md 接手节。
