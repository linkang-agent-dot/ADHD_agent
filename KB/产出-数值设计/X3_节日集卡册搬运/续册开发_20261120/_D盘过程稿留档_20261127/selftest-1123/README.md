# 11-23 续册实机自测（用户授权「直接做unity自测，最终做一个MR到master」）

## 结论
- 三轮功能数据正确（QA32847 修前一遍、QA32858 修后一遍）：R1→R2 首卡 5→4、其余各扣 1；首获 54 条/BP 0 不重置；R2/R3 页奖 GID 826182~826187；R3 后无 R4 入口。
- 11-20 补丁（已领取居中 + 标题保留）实机通过：R3 封顶时「全收集奖励」标题在、「礼物已领取」居中原生字体。
- 新发现并已修 2 个界面问题 → master !5957 commit f977d7d2a4c（只改 UICardBookFestival.cs）：
  1. 领奖按钮「领取奖励/开启续册」缩到 18 号小字：原生字框 72×20 靠溢出显示「收取」40 号，续册代码用 FitTextSingleLine 按字框宽缩到最小。改为按按钮宽(420-80)缩、上限原生字号 → 中文 40 号；最长俄语 36 号 339px 不超框。
  2. 续轮只有资源格时按钮停在原生 x=-150 压住 ×64/×26（已领取字压图标底边）。改为 spotlight 为空时按钮/已领取字放 (0,-128)；R1 有家具保持原生布局。
- 对比图：shots/cmp-r2.png（修前）、shots/cmp-btn-pos.png（三种摆法）、shots/fixed-all-states.png（修后五状态）、shots/cmp-r3-cap.png（11-20 补丁前后）。

## MR 状态（12:37）
- master !5957 sha `f977d7d2a4c`，can_be_merged；AI（close+reopen 触发）12:34 对新 sha「✅ 无问题」。
- 合并提交 8165d2d02d1 的导表/审计/编译日志：D:\X3PrestigeMerge_Handbook_20261120\master-refresh-1123\（导表 exit0×2；丢行/值级/串列/撞号 0；客户端 0 错×2、Hotfix 0 错、Tests 30/30）。
- df !5948 未跟进（用户只要 master MR）。

## 现场（未还原）
- 共享主仓 = user-selftest 23 文件快照 + 本目录 2 文件：UICardBookFestival.prefab（=ddfd0b9 版）、UICardBookFestival.cs（=f977d7d 修复版）。原件在 backup/（与 eeda3e7 一致）。
- 还原顺序：backup/ 两文件拷回 → user-selftest/restore_prestige_overlay_20261120.py → 按 user-selftest 流程恢复 DLL/本地服/偏好 → owner 交 leader。
- 新增测试号 32847、32858（3080 本地服，已 R3），GameBoot 临时 UUID 未保存场景。

## 工具
- tools/run.py：在共享 Editor 执行 .cs（自动替换测试号，QA_UID 环境变量）；tools/shot.py：游戏内截图写 D 盘（不进项目目录）；tools/inspect-*.cs：读按钮/大奖区节点。驱动片段复用 ready-runtime-2010/*.cs。

## 13:55 按钮缩放版（用户要求「挪了之后再缩小点、字大点」）
- 资源行时 ClaimLayout localScale 0.8、字号上限 56（视觉≈45）；非续册册同状态字号按 1/0.8 补偿。文件=UICardBookFestival.scale08.cs，已叠共享主仓、**未提交未推**。
- 实机 QA32862：shots/g3-r2-claimable.png、g3-zoom.png（四个数量全露）；g2-r1-offer.png（R1 原生不变）。
- 现场交用户亲测（owner 已改），通过后再拷进 master WT 提交推 !5957。

- 14:3x 用户令重布：新号 QA32866（uuid ...scale_20261123b）停 R2 可领，造状态后跑 tools/clear-pending-popups.cs 清队列（pending=0），交回用户。
- 14:5x 32866 清队列后仍不弹：根因=新号未过开场检疫，CompletedPlayerCreated=false 扣住所有 push。重造 QA32867：等检疫 HUD→gmquarantineskipall→completed=true→造 R2 可领→清队列，交回用户。
- 15:2x 用户要求直接在 Unity 看新文案：共享主仓 ProtoGen\AllTableDataMd5.txt + i18n\*.bytes(16) 已覆盖为 master WT 新导表版（精简文案），原件备份=backup\ProtoGen\。运行中反射调 LocalizationMgr.Load(cn, updateLanguage=true) 热载。还原时一并拷回。服务端仍是旧逻辑(扣1)。
- 15:1x 换本地服新服务端：叠 CardBookPrestigeState.cs + ShopCardGalleryMeta.Prestige.cs 进主仓（原件 backup\pre-fullclear\），dotnet build 后必须把 server\Resource\Hotfix\Debug\GameServer.Hotfix.* 拷进 GameServer\bin\Debug\net8.0\Hotfix\Debug\（否则旧Hotfix调新主程序集=MissingMethodException），原 bin Hotfix 备份 backup\pre-fullclear\GameServer-bin-Hotfix\。硬杀进程会丢未落库存档、etcd 租约约1分钟后才能重起。实机 QA32875：refund surplus [11232601,4] → 230015×4，EndowRewardNtf 弹窗，R2 卡全0。
